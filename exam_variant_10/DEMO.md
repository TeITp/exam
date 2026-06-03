# Демонстрація роботи — Варіант 10 (Агент паркінгу)

**Автор:** Кушнір Андрій Назарович, група КН-31

## 1. Перевірка ООП-класів та інструменту (детермінований прогін)

Команда: `poetry run python -c "..."` (див. нижче). Підтверджує всі 4 парадигми ООП
та коректність розрахунків інструменту `calculate_parking_cost`.

```text
abstraction OK (Vehicle abstract)        # Vehicle не можна інстанціювати → АБСТРАКЦІЯ
Car rate: 30.0 | Truck(8t) rate: 90.0    # ПОЛІМОРФІЗМ: різні parking_rate()
parked count: 2 ["Car(plate='AA1234', owner='Іван')", "Truck(plate='BB5678', owner='Петро')"]
Car leave:   {'plate': 'AA1234', 'vehicle_type': 'Car',   'hours': 3.0, 'rate_per_hour': 30.0, 'total_cost': 90.0}
Truck leave: {'plate': 'BB5678', 'vehicle_type': 'Truck', 'hours': 5.0, 'rate_per_hour': 90.0, 'total_cost': 450.0}
tool car 3h:      {'vehicle_type': 'Car',   'hours': 3.0, 'rate_per_hour': 30.0, 'total_cost': 90.0}
tool truck 8t 5h: {'vehicle_type': 'Truck', 'hours': 5.0, 'rate_per_hour': 90.0, 'total_cost': 450.0}
root_agent: parking_operator_agent | tools: ['calculate_parking_cost']
```

## 2. Діалоги з AI-агентом (реальний лог, модель `gemini-2.5-flash`)

Прогін через `InMemoryRunner` (еквівалент `adk run parking_agent`). Видно реальні
виклики інструменту `calculate_parking_cost` та відповіді LLM українською:

```text
=== Діалог 1 ===
Користувач: Скільки коштує паркування легкового авто на 3 години?
  [tool call] calculate_parking_cost({'vehicle_type': 'car', 'hours': 3})
  [tool result] {'vehicle_type': 'Car', 'hours': 3.0, 'rate_per_hour': 30.0, 'total_cost': 90.0}
Агент: Легкове авто на 3 години коштуватиме 90 гривень. Розрахунок такий: 3 години * 30 грн/год = 90 грн.

=== Діалог 2 ===
Користувач: А вантажівка вагою 8 тонн на 5 годин?
  [tool call] calculate_parking_cost({'vehicle_type': 'truck', 'weight_tons': 8, 'hours': 5})
  [tool result] {'vehicle_type': 'Truck', 'hours': 5.0, 'rate_per_hour': 90.0, 'total_cost': 450.0}
Агент: Паркування вантажівки вагою 8 тонн на 5 годин коштуватиме 450 гривень. Розрахунок такий:
       (50 грн/год + 8 тонн * 5 грн/тонну) * 5 годин = (50 + 40) * 5 = 90 * 5 = 450 грн.

=== Діалог 3 ===
Користувач: Порахуй, будь ласка, стоянку легковика на 1.5 години.
  [tool call] calculate_parking_cost({'vehicle_type': 'car', 'hours': 1.5})
  [tool result] {'vehicle_type': 'Car', 'hours': 1.5, 'rate_per_hour': 30.0, 'total_cost': 45.0}
Агент: Паркування легкового авто на 1.5 години коштуватиме 45 гривень.
       Це розраховується як 1.5 години * 30 грн/год = 45 грн.
```

| # | Запит користувача | Виклик інструменту | Результат |
|---|-------------------|--------------------|-----------|
| 1 | Легкове авто на 3 години | `calculate_parking_cost("car", 3)` | 30 × 3 = **90 грн** |
| 2 | Вантажівка 8 т на 5 годин | `calculate_parking_cost("truck", 5, 8)` | (50+8×5) × 5 = **450 грн** |
| 3 | Легковик на 1.5 години | `calculate_parking_cost("car", 1.5)` | 30 × 1.5 = **45 грн** |

## 3. Скріншоти веб-інтерфейсу `adk web`

**Діалог 1 — легкове авто, 3 години → 90 грн**

![Діалог 1](screenshots/dialog1_90uah.png)

**Діалог 2 — вантажівка 8 тонн, 5 годин → 450 грн**

![Діалог 2](screenshots/dialog2_450uah.png)

**Діалог 3 — легковик, 1.5 години → 45 грн**

![Діалог 3](screenshots/dialog3_45uah.png)
