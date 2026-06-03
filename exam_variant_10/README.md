# Екзамен ООП — Варіант 10: Агент паркінгу

**Автор:** Кушнір Андрій Назарович, група КН-31

AI-агент оператора паркінгу на основі **Google ADK**, що розраховує вартість
стоянки для різних типів транспортних засобів. Агент відповідає українською мовою.

## Завдання

### ООП-частина — система управління паркінгом
1. Абстрактний клас `Vehicle` з атрибутами `plate: str`, `owner: str` та абстрактним
   методом `parking_rate() -> float` (вартість за годину, грн).
2. Класи `Car` та `Truck`, що успадковують `Vehicle` і реалізують `parking_rate()`:
   - `Car` — фіксована ставка **30 грн/год**;
   - `Truck` має атрибут `weight_tons: float`, ставка: **`50 + weight_tons * 5`** грн/год.
3. Клас `ParkingLot`, що:
   - зберігає припарковані авто у приватному словнику
     `__parked: dict[str, tuple[Vehicle, float]]` (значення — `(vehicle, entry_hour)`);
   - має методи `park(vehicle, entry_hour)`, `leave(plate, exit_hour) -> dict`
     (розрахунок суми через `parking_rate()` + час стоянки) та `list_parked()`.

### AI-агент
- **Інструмент (tool):** `calculate_parking_cost(vehicle_type, hours, weight_tons=0) -> dict`
  — всередині створює об'єкт `Car` або `Truck`, викликає `parking_rate()`,
  розраховує `cost = parking_rate() * hours` і повертає
  `{"vehicle_type", "hours", "rate_per_hour", "total_cost"}`.
- **Промпт:** агент-оператор паркінгу, рахує вартість стоянки, відповідає українською.

## Демонстрація 4 парадигм ООП (`parking_agent/agent.py`)

| Парадигма      | Де реалізовано |
|----------------|----------------|
| **Абстракція** | `Vehicle(ABC)` з `@abstractmethod parking_rate()` |
| **Наслідування** | `Car(Vehicle)`, `Truck(Vehicle)` |
| **Поліморфізм** | різні реалізації `parking_rate()`; виклик у `ParkingLot.leave()` без перевірки типу |
| **Інкапсуляція** | приватні `Truck.__weight_tons` (через `@property`) та `ParkingLot.__parked` |

## Структура проєкту

```
exam_variant_10/
├── parking_agent/
│   ├── __init__.py        # from . import agent
│   └── agent.py           # OOP-класи, tool, root_agent
├── pyproject.toml         # залежності (poetry)
├── .gitignore             # ігнорує .env, середовища
├── .env.example           # шаблон для GOOGLE_API_KEY
└── README.md
```

## Встановлення та запуск

```bash
# 1. Встановити залежності
poetry install

# 2. Налаштувати ключ API
cp .env.example .env
# відредагувати .env та вставити свій GOOGLE_API_KEY
# (ключ: https://aistudio.google.com/apikey)
# .env слід покласти у папку parking_agent/ (ADK читає .env агента)

# 3. Запустити агента у терміналі
poetry run adk run parking_agent

# або веб-інтерфейс
poetry run adk web
```

## Приклади діалогів (демонстрація)

1. «Скільки коштує паркування легкового авто на 3 години?»
   → 30 грн/год × 3 = **90 грн**.
2. «А вантажівка вагою 8 тонн на 5 годин?»
   → (50 + 8×5) = 90 грн/год × 5 = **450 грн**.
3. «Порахуй стоянку легковика на 1.5 години.»
   → 30 грн/год × 1.5 = **45 грн**.

> Лог реального діалогу з агентом наведено у файлі [`DEMO.md`](DEMO.md).
