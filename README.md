# DateMachine

Иммутабельный value-object над `datetime` для типовых задач: парсинг дат
из строк и имён файлов, форматирование, арифметика. Только stdlib,
ноль зависимостей.


## Install datetimemachine

```bash
uv add datetimemachine
# or
pip install datetimemachine
```

Проверить установку: команда `datetimemachine` печатает имя и версию пакета.

```python
from datetime import timedelta

from datetimemachine import DateMachine

dp = DateMachine.load_str("2026-11-29T14:35:02")
print(dp)  # 29-11-2026 14:35:02
print(dp + timedelta(hours=3))  # 29-11-2026 17:35:02
print(f"{dp:%Y-%m-%d}")  # 2026-11-29
```

---

## Возможности

- **Иммутабельный** — `frozen=True`, `slots=True`. Нельзя случайно поменять поле.
- **Хешируемый** — годится для `set` и как ключ `dict`.
- **Сортируемый** — `sorted()`, `min()`, `max()`, `<`, `<=`, `>`, `>=`.
- **Валидируемый** — `DateMachine(2026, 2, 31)` падает **сразу** с `ValueError`.
- **Парсит строки** — ISO 8601 и DMY из произвольных строк и имён файлов.
- **Арифметика** — `dp + timedelta`, `dp - timedelta`, `dp - dp → timedelta`.
- **Форматирование** — набор готовых `pretty_*` + `strftime` + f-строки.
- **Интероп со stdlib** — `to_dt()`, `to_date()`, `to_time()`, `isoformat()`, `timestamp()`.
- **TZ-агностичен** — сдвиги передаются явно (`hours=3`). Политика TZ живёт
  в приложении, не в парсере.
- **Переносим в любой проект** — только stdlib, ноль зависимостей.

---

## Быстрый старт

```python
from datetime import datetime, timedelta
from datetimemachine import DateMachine

# --- создание (способы; последняя строка «побеждает») ---
dp = DateMachine(2026, 11, 29, 14, 35, 2)
dp = DateMachine.load_str("2026-11-29T14:35:02")
dp = DateMachine.load_str("29-11-2026 14:35:02")
dp = DateMachine.load_name("report_29-11-2026_14-35-02.csv")
dp = DateMachine.load_dt(datetime.now())
dp = DateMachine.load_now()
dp = DateMachine.load_timestamp(1795962902)  # 2026-11-29 14:35:02 UTC

# дальше — рабочая дата для примеров ниже
dp = DateMachine(2026, 11, 29, 14, 35, 2)

# --- вывод ---
str(dp)  # '29-11-2026 14:35:02'
dp.pretty()  # '29-11-2026 14:35:02'
dp.pretty_db()  # '2026-11-29 14:35:02'
dp.pretty_short()  # '2026-11-29'
dp.pretty_shortX()  # '14:35:02'
dp.pretty_month()  # '2026-11'
dp.pretty_F()  # '29-11-2026_14-35-02'
dp.strftime("%A %d %B")  # 'Sunday 29 November' (зависит от локали!)
f"{dp:%Y/%m/%d}"  # '2026/11/29'

# --- арифметика ---
dp + timedelta(days=1)  # DateMachine(2026, 11, 30, 14, 35, 2)
dp - timedelta(hours=2)  # DateMachine(2026, 11, 29, 12, 35, 2)
dp - DateMachine(2026, 11, 29)  # timedelta(seconds=52502)

# --- производные ---
dp.replace(day=1)  # DateMachine(2026, 11, 1, 14, 35, 2)
dp.start_of_day()  # DateMachine(2026, 11, 29, 0, 0, 0)
dp.end_of_day()  # DateMachine(2026, 11, 29, 23, 59, 59)
dp.weekday()  # 6
dp.is_weekend()  # True

# --- в stdlib ---
dp.to_dt()  # datetime(2026, 11, 29, 14, 35, 2)
dp.to_date()  # date(2026, 11, 29)
dp.to_time()  # time(14, 35, 2)
dp.isoformat()  # '2026-11-29T14:35:02'
dp.timestamp()  # POSIX-время (UTC)
```

Полная демонстрация всех возможностей с выводом: `uv run main.py`.

---

## Справочник API

### Создание

| Метод | Описание |
|---|---|
| `DateMachine(year, month, day, hour=0, minute=0, second=0)` | из компонентов, с валидацией |
| `DateMachine.load_str(s)` | ISO 8601 или DMY **внутри** строки (regex) |
| `DateMachine.load_name(s)` | дата из имени файла (`_` и `-` как разделители) |
| `DateMachine.load_dt(dt)` | из `datetime`, компоненты (naive) |
| `DateMachine.load_now()` | текущие компоненты (`datetime.now()`) |
| `DateMachine.load_timestamp(ts, tz=UTC)` | из POSIX timestamp |

`load_str`, `load_name` и `load_dt` возвращают `DateMachine | None` — `None`
при провале парсинга, пустой строке или `None` на входе. `load_now` и
`load_timestamp` всегда возвращают `DateMachine`.

### Преобразование

| Метод | Возвращает |
|---|---|
| `to_dt(days=0, hours=0, minutes=0, seconds=0, *, reverse=False)` | `datetime` (naive, со сдвигом) |
| `to_now()` | `datetime` без сдвига |
| `to_dt_rev(days=0, hours=0, minutes=0, seconds=0)` | `datetime` с обратным сдвигом |
| `to_date()` / `to_time()` | `date` / `time` |
| `timestamp(tz=UTC)` | `float` POSIX, компоненты интерпретируются в `tz` |
| `isoformat(sep="T", timespec=None)` | `str`, ISO 8601 без зоны |

### Форматирование

| Метод | Формат |
|---|---|
| `pretty()` | `%d-%m-%Y %H:%M:%S` |
| `pretty_db()` | `%Y-%m-%d %H:%M:%S` |
| `pretty_short()` | `%Y-%m-%d` |
| `pretty_short_rev(...)` | `%Y-%m-%d` с обратным сдвигом |
| `pretty_shortX()` | `%H:%M:%S` |
| `pretty_month()` | `%Y-%m` |
| `pretty_F(days=0, *, hours=0, ...)` | `%d-%m-%Y_%H-%M-%S` (hours — keyword-only) |
| `strftime(fmt, ...)` | произвольный `strftime` |
| `__format__` | `f"{dp:%Y-%m-%d}"` |

### Арифметика

| Выражение | Результат |
|---|---|
| `dp + timedelta` | `DateMachine` |
| `timedelta + dp` | `DateMachine` |
| `dp - timedelta` | `DateMachine` |
| `dp - dp` | `timedelta` |

### Производные

| Метод | Результат |
|---|---|
| `replace(year=, month=, day=, hour=, minute=, second=)` | новый `DateMachine` |
| `start_of_day()` / `end_of_day()` | `00:00:00` / `23:59:59` |
| `weekday()` | `0` (Пн) … `6` (Вс) |
| `is_weekend()` | `bool` |

---

## Валидация

Проверка — **одна** и настоящая: конструктор `datetime(...)` в `__post_init__`.
Ловит всё, что не ловит `dataclass`:

```python
DateMachine(2026, 2, 31)  # ValueError: day 31 must be in range 1..28 for month 2
DateMachine(2023, 2, 29)  # ValueError: day 29 must be in range 1..28 for month 2
DateMachine(2024, 2, 29)  # OK — високосный
DateMachine(2026, 13, 1)  # ValueError: month must be in 1..12, not 13
DateMachine(2026, 1, 1, hour=25)  # ValueError: hour must be in 0..23, not 25
```

Ошибка возникает **в момент создания**, а не через три строки в `to_dt()`.

---

## Часовые пояса: политика приложения

`DateMachine` сознательно **не знает** про TZ. Он хранит компоненты
«настенного» времени (`year, month, day, hour, minute, second`) без `tzinfo`.

Сдвиг передаётся явно:

```python
dp = DateMachine(2026, 11, 29, 14, 35, 2)
dp.to_dt(hours=3)  # naive +3 часа
dp.pretty_F(hours=3)  # имя файла со сдвигом
dp.pretty_F()  # без сдвига
```

Политику TZ держите **в приложении** — через конфиг и helper-функции:

```python
# config.py
from dataclasses import dataclass, field
import os


def _env_int(name: str, default: int) -> int:
    v = os.environ.get(name)
    return int(v) if v is not None else default


@dataclass(frozen=True)
class Config:
    tz_offset_hours: int = field(default_factory=lambda: _env_int("TZ_OFFSET_HOURS", 3))


config = Config()
```

```python
# date_helpers.py
from datetime import datetime
from datetimemachine import DateMachine, DateFmt
from datetimemachine.config import config


def _tz(tz_hours: int | None) -> int:
    return tz_hours if tz_hours is not None else config.tz_offset_hours


def local_filename_now(tz_hours: int | None = None) -> str:
    return DateMachine.load_now().pretty_F(hours=_tz(tz_hours))


def local_dt_now(tz_hours: int | None = None) -> datetime:
    return DateMachine.load_now().to_dt(hours=_tz(tz_hours))
```

```python
# использование
local_filename_now()  # с TZ из конфига
local_filename_now(tz_hours=0)  # явно UTC
```

```bash
TZ_OFFSET_HOURS=0 python app.py    # переопределение без правки кода
```

### Правила работы с TZ

- `DateMachine` — **naive** компоненты, не момент времени.
- Момент времени (сравнение между зонами, запись в БД, сериализация) —
  работайте с **aware** `datetime`: `datetime.now(timezone.utc)`.
- Нужно передать aware-дату в `DateMachine` — `.replace(tzinfo=None)` осознанно.
- Микросекунды **не хранятся** (секунды — целые). Нужна точность — `to_dt()`.

---

## Примеры

### Имя файла по локальному времени

```python
from datetimemachine import local_filename_now

name = f"report_{local_filename_now()}.csv"
# 'report_29-11-2026_21-42-17.csv'
```

### Разбор даты из имени файла, пришедшего в UTC

```python
from datetimemachine import DateMachine, config

dp = DateMachine.load_name("data_2026-11-29_11-35-02.json")
print(dp)  # 29-11-2026 11:35:02 (UTC)
print(dp.to_dt(hours=config.tz_offset_hours))  # локальное +3
```

### Сортировка и дедупликация

```python
dates = [
    DateMachine(2026, 11, 29),
    DateMachine(2026, 1, 15),
    DateMachine(2026, 11, 29),  # дубликат
]
sorted(dates)  # по возрастанию
set(dates)  # дубликаты схлопнуты
```

### Кэш по значению

```python
cache: dict[DateMachine, str] = {}
key = DateMachine(2026, 1, 1)
cache[key] = "новый год"
assert cache[DateMachine(2026, 1, 1)] == "новый год"
```

### Фильтрация выходных

```python
days = [DateMachine(2026, 11, d) for d in range(23, 31)]
workdays = [d for d in days if not d.is_weekend()]
```

### Тесты без моков

```python
from datetimemachine import DateMachine, local_filename


def test_local_filename_respects_tz():
    dp = DateMachine(2026, 1, 1, 12, 0, 0)
    assert local_filename(dp, tz_hours=0) == "01-01-2026_12-00-00"
    assert local_filename(dp, tz_hours=3) == "01-01-2026_15-00-00"


def test_invalid_date_raises():
    import pytest

    with pytest.raises(ValueError):
        DateMachine(2026, 2, 31)
```

---

## Философия дизайна

**1. Один источник истины — `datetime`.**
Валидация дат — через `datetime(...)`, а не через поля-за-полем. Это ловит
31 февраля, високосные годы и всё остальное сразу.

**2. Value-object, а не «умный datetime».**
`DateMachine` хранит компоненты. Никаких `is_today()`, `is_past()` — они
требуют «сейчас» и TZ, а это уже политика, а не значение.

**3. TZ — снаружи.**
Класс не знает про зоны. Сдвиги — явные аргументы. Политика — в config
и helper-функциях приложения. Это делает `DateMachine` переносимым.

**4. stdlib-only.**
Ноль зависимостей. Один файл. Копируется в любой проект как есть.

**5. Иммутабельность по умолчанию.**
`frozen=True, slots=True`. Изменения — через `replace()` или арифметику,
всегда новый объект.

**6. Секунды, не микросекунды.**
`DateMachine` — про компоненты до секунды. Нужны микросекунды —
`to_dt()` и `datetime`.

---

## Чего библиотека **не делает**

| Не делает | Почему |
|---|---|
| Не хранит `tzinfo` | TZ — политика приложения; для aware-дат — `datetime` |
| Не хранит микросекунды | строгая value-семантика (сравнение, хеш) |
| Не знает «сейчас» | `is_today()`, `is_past()` — не про значение |
| Не парсит произвольные форматы | только ISO 8601 и DMY (строки) / DMY+YMD (имена файлов) |
| Не работает с диапазонами | `dateutil.rrule`, `pendulum.Interval` — если нужно |
| Не заменяет `datetime` | это обёртка для типового слоя приложения |

Нужен aware-парсер или произвольные форматы — берите `pendulum`,
`arrow`, `dateutil`. `DateMachine` — для простого 90%-случая.

---

## Лицензия

MIT — см. [LICENSE.md](LICENSE.md).
```