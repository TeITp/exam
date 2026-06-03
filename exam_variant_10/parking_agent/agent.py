"""Варіант 10 — Агент паркінгу (Google ADK).

Автор: Кушнір Андрій Назарович, група КН-31.

Модуль містить:
  * ООП-ієрархію класів системи управління паркінгом, що демонструє
    всі 4 парадигми ООП (абстракція, інкапсуляція, наслідування, поліморфізм);
  * інструмент (tool) ``calculate_parking_cost`` для AI-агента;
  * визначення ``root_agent`` — агента-оператора паркінгу.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from google.adk.agents import Agent


# ---------------------------------------------------------------------------
# ООП-частина: система управління паркінгом
# ---------------------------------------------------------------------------
class Vehicle(ABC):
    """Абстрактний транспортний засіб (АБСТРАКЦІЯ).

    Визначає спільний інтерфейс для всіх типів авто, але не може бути
    інстанційований напряму — конкретну тарифікацію реалізують нащадки.
    """

    def __init__(self, plate: str, owner: str) -> None:
        self.plate = plate
        self.owner = owner

    @abstractmethod
    def parking_rate(self) -> float:
        """Вартість стоянки за одну годину, грн."""
        raise NotImplementedError

    def __str__(self) -> str:  # поліморфна текстова репрезентація
        return f"{self.__class__.__name__}(plate={self.plate!r}, owner={self.owner!r})"


class Car(Vehicle):
    """Легковий автомобіль — фіксована ставка 30 грн/год (НАСЛІДУВАННЯ)."""

    FIXED_RATE: float = 30.0

    def parking_rate(self) -> float:  # ПОЛІМОРФІЗМ: перевизначення методу
        return self.FIXED_RATE


class Truck(Vehicle):
    """Вантажівка — ставка залежить від маси (НАСЛІДУВАННЯ + ІНКАПСУЛЯЦІЯ)."""

    BASE_RATE: float = 50.0
    RATE_PER_TON: float = 5.0

    def __init__(self, plate: str, owner: str, weight_tons: float) -> None:
        super().__init__(plate, owner)
        # приватний атрибут — доступ лише через властивість (ІНКАПСУЛЯЦІЯ)
        self.__weight_tons = float(weight_tons)

    @property
    def weight_tons(self) -> float:
        return self.__weight_tons

    @weight_tons.setter
    def weight_tons(self, value: float) -> None:
        if value < 0:
            raise ValueError("Маса вантажівки не може бути від'ємною")
        self.__weight_tons = float(value)

    def parking_rate(self) -> float:  # ПОЛІМОРФІЗМ: інша реалізація того ж методу
        return self.BASE_RATE + self.__weight_tons * self.RATE_PER_TON


class ParkingLot:
    """Паркінг, що зберігає припарковані авто (ІНКАПСУЛЯЦІЯ)."""

    def __init__(self, name: str = "Паркінг") -> None:
        self.name = name
        # приватний словник: plate -> (vehicle, entry_hour)
        self.__parked: dict[str, tuple[Vehicle, float]] = {}

    def park(self, vehicle: Vehicle, entry_hour: float) -> None:
        if vehicle.plate in self.__parked:
            raise ValueError(f"Авто {vehicle.plate} вже на паркінгу")
        self.__parked[vehicle.plate] = (vehicle, float(entry_hour))

    def leave(self, plate: str, exit_hour: float) -> dict:
        if plate not in self.__parked:
            raise KeyError(f"Авто {plate} не знайдено на паркінгу")
        vehicle, entry_hour = self.__parked.pop(plate)
        hours = max(0.0, float(exit_hour) - entry_hour)
        # ПОЛІМОРФІЗМ: parking_rate() викликається незалежно від типу авто
        rate = vehicle.parking_rate()
        total = round(rate * hours, 2)
        return {
            "plate": plate,
            "owner": vehicle.owner,
            "vehicle_type": vehicle.__class__.__name__,
            "hours": round(hours, 2),
            "rate_per_hour": rate,
            "total_cost": total,
        }

    def list_parked(self) -> list[str]:
        return [str(vehicle) for vehicle, _ in self.__parked.values()]

    def count(self) -> int:
        return len(self.__parked)


# ---------------------------------------------------------------------------
# Інструмент (tool) для AI-агента
# ---------------------------------------------------------------------------
def calculate_parking_cost(
    vehicle_type: str, hours: float, weight_tons: float = 0.0
) -> dict:
    """Розраховує вартість стоянки для заданого типу авто.

    Args:
        vehicle_type: тип транспортного засобу: "car" (легкове) або "truck" (вантажівка).
        hours: тривалість стоянки у годинах.
        weight_tons: маса вантажівки у тоннах (потрібна лише для "truck").

    Returns:
        Словник з типом авто, кількістю годин, ставкою за годину та повною вартістю.
    """
    kind = vehicle_type.strip().lower()
    if kind in ("car", "легкове", "легковий", "авто", "машина"):
        vehicle: Vehicle = Car(plate="TEMP-CAR", owner="—")
    elif kind in ("truck", "вантажівка", "вантажне", "фура"):
        vehicle = Truck(plate="TEMP-TRUCK", owner="—", weight_tons=weight_tons)
    else:
        return {
            "error": (
                f"Невідомий тип авто: {vehicle_type!r}. "
                "Використовуйте 'car' (легкове) або 'truck' (вантажівка)."
            )
        }

    rate = vehicle.parking_rate()
    cost = round(rate * float(hours), 2)
    return {
        "vehicle_type": vehicle.__class__.__name__,
        "hours": float(hours),
        "rate_per_hour": rate,
        "total_cost": cost,
    }


# ---------------------------------------------------------------------------
# Визначення AI-агента
# ---------------------------------------------------------------------------
root_agent = Agent(
    name="parking_operator_agent",
    model="gemini-2.5-flash",
    description="Оператор паркінгу, що розраховує вартість стоянки транспортних засобів.",
    instruction=(
        "Ти — ввічливий оператор паркінгу. Твоє завдання — розраховувати вартість "
        "стоянки для різних типів транспортних засобів та пояснювати, з чого "
        "складається ціна. Відповідай ВИКЛЮЧНО українською мовою.\n\n"
        "Тарифи:\n"
        "- легкове авто (car): фіксовано 30 грн/год;\n"
        "- вантажівка (truck): 50 грн/год + 5 грн за кожну тонну маси.\n\n"
        "Для розрахунку завжди використовуй інструмент calculate_parking_cost. "
        "Якщо клієнт називає вантажівку, але не вказав масу — обов'язково перепитай "
        "масу в тоннах. Наприкінці відповіді коротко поясни, як утворилася сума."
    ),
    tools=[calculate_parking_cost],
)
