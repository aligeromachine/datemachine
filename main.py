"""Наглядная демонстрация возможностей библиотеки DateMachine.

Запуск:
    uv run main.py
    TZ_OFFSET_HOURS=0 uv run main.py    # UTC вместо дефолтного +3 из config
"""

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta, timezone

from datetimemachine import (
    DateFmt,
    DateMachine,
    config,
    local_dt_now,
    local_filename,
    local_filename_now,
    local_str_now,
)


def section(title: str) -> None:
    print(f"\n━━ {title} " + "━" * max(0, 56 - len(title)))


def show(label: str, value: object) -> None:
    print(f"   {label:<38} → {value}")


# ── 1. СОЗДАНИЕ ────────────────────────────────────────────────
section("1. Создание")

show("DateMachine(2026, 11, 29, 14, 35, 2)", DateMachine(2026, 11, 29, 14, 35, 2))
show("DateMachine(2026, 11, 29)  (время = 00:00)", DateMachine(2026, 11, 29))
show("load_dt(datetime(...))", DateMachine.load_dt(datetime(2026, 11, 29, 14, 35, 2)))
show("load_now()", DateMachine.load_now())
show("load_timestamp(1795962902)  (UTC)", DateMachine.load_timestamp(1795962902))

# ── 2. ВАЛИДАЦИЯ ───────────────────────────────────────────────
section("2. Валидация — ошибка сразу в конструкторе")

for args in [(2026, 2, 31), (2023, 2, 29), (2026, 13, 1)]:
    try:
        DateMachine(*args)
    except ValueError as e:
        show(f"DateMachine{args}", f"ValueError: {e}")
show("DateMachine(2024, 2, 29)  (високосный)", DateMachine(2024, 2, 29))

# ── 3. ПАРСИНГ ─────────────────────────────────────────────────
section("3. Парсинг строк и имён файлов")

for raw in [
    "2026-11-29T14:35:02",  # ISO
    "2026-11-29 14:35:02",  # ISO с пробелом
    "29-11-2026 14:35:02",  # DMY
    "prefix_2026-11-29T14:35:02.log",  # дата внутри текста
    "мусор без даты",
    "2026-02-30 10:00:00",  # дата не существует → None, не ValueError
]:
    show(f"load_str({raw!r})", DateMachine.load_str(raw))

for raw in ["29-11-2026_14-35-02", "report_29-11-2026_14-35-02.csv"]:
    show(f"load_name({raw!r})", DateMachine.load_name(raw))

# ── 4. ИММУТАБЕЛЬНОСТЬ, ХЕШ, СРАВНЕНИЕ ─────────────────────────
section("4. Иммутабельность, хеш, сравнение")

dp = DateMachine(2026, 11, 29, 14, 35, 2)
try:
    dp.year = 2027  # ty: ignore[invalid-assignment]
except FrozenInstanceError as e:
    show("dp.year = 2027", f"запрещено: {type(e).__name__}")

seen = {DateMachine(2026, 11, 29), DateMachine(2026, 11, 29), DateMachine(2026, 11, 30)}
show("set из 3 (дубликат схлопнулся)", f"{len(seen)} элемента")

dates = [
    DateMachine(2026, 11, 29),
    DateMachine(2026, 1, 15),
    DateMachine(2026, 11, 29, 10),
]
show("sorted(dates)", " | ".join(str(x) for x in sorted(dates)))
show("max(dates)", max(dates))
show(
    "dp == DateMachine(2026, 11, 29, 14, 35, 2)",
    dp == DateMachine(2026, 11, 29, 14, 35, 2),
)

# ── 5. АРИФМЕТИКА ──────────────────────────────────────────────
section("5. Арифметика с timedelta")

dp = DateMachine(2026, 11, 29, 14)
show("dp + timedelta(hours=3)", dp + timedelta(hours=3))
show("dp - timedelta(days=1)", dp - timedelta(days=1))
show("timedelta(days=1) + dp", timedelta(days=1) + dp)
show("dp - DateMachine(2026, 11, 29)", dp - DateMachine(2026, 11, 29))
show(
    "dp + timedelta(seconds=1.5)  (µs отбрасываются)",
    dp + timedelta(microseconds=1_500_000),
)

# ── 6. ПРОИЗВОДНЫЕ ─────────────────────────────────────────────
section("6. replace, границы дня, дни недели")

dp = DateMachine(2026, 11, 29, 14, 35, 2)
show("replace(day=1)", dp.replace(day=1))
show("start_of_day()", dp.start_of_day())
show("end_of_day()", dp.end_of_day())
show("weekday()  (2026-11-29 — вс)", dp.weekday())
show("is_weekend()", dp.is_weekend())

# ── 7. ФОРМАТИРОВАНИЕ ──────────────────────────────────────────
section("7. Форматирование")

show("str(dp)  =  pretty()", dp.pretty())
show("pretty_db()  (для БД)", dp.pretty_db())
show("pretty_short()", dp.pretty_short())
show("pretty_shortX()  (только время)", dp.pretty_shortX())
show("pretty_month()", dp.pretty_month())
show("pretty_F()  (имя файла)", dp.pretty_F())
show("pretty_F(hours=3)  (сдвиг)", dp.pretty_F(hours=3))
show('strftime("%d.%m.%y %H:%M")', dp.strftime("%d.%m.%y %H:%M"))
show('f"{dp:%Y/%m/%d}"', f"{dp:%Y/%m/%d}")

# ── 8. СТАНДАРТНЫЕ ТИПЫ ────────────────────────────────────────
section("8. Интероп со stdlib")

show("to_dt()", dp.to_dt())
show("to_date()", dp.to_date())
show("to_time()", dp.to_time())
show("isoformat()", dp.isoformat())
show("isoformat(timespec='minutes')", dp.isoformat(timespec="minutes"))
show("timestamp()  (как UTC)", dp.timestamp())
show(
    "load_timestamp(timestamp())  (обратно)", DateMachine.load_timestamp(dp.timestamp())
)

# ── 9. ЧАСОВЫЕ ПОЯСА ───────────────────────────────────────────
section(f"9. Часовые пояса (config: UTC+{config.tz_offset_hours})")

stamp_utc = DateMachine(2026, 11, 29, 11, 35, 2)
show("метка из файла (UTC)", stamp_utc)
show("to_dt(hours=3)  — сдвиг передаётся явно", stamp_utc.to_dt(hours=3))
show("local_filename(stamp, tz=0)  — UTC", local_filename(stamp_utc, tz_hours=0))
show("local_filename(stamp)  — сдвиг из config", local_filename(stamp_utc))
show("local_dt_now()", local_dt_now())
show("local_filename_now()", local_filename_now())
show("local_str_now(DateFmt.FormatDDP)", local_str_now(DateFmt.FormatDDP))

# если момент времени важен (БД, сериализация) — используйте aware datetime:
utc_aware = datetime.now(UTC)
local_aware = utc_aware.astimezone(timezone(timedelta(hours=config.tz_offset_hours)))
show("datetime.now(UTC)  (aware-момент)", utc_aware.isoformat(timespec="seconds"))
show("... в локальной зоне", local_aware.isoformat(timespec="seconds"))

# ── ИТОГ ───────────────────────────────────────────────────────
section("Что запомнить")
print("""   • DateMachine — иммутабельные «настенные» компоненты без зоны.
     Момент времени (БД, сериализация) — aware datetime, не DateMachine.
   • Неверная дата — ValueError в конструкторе; неудачный парсинг — None.
   • Изменение — только replace() или арифметика: объект никогда не мутирует.
   • TZ-сдвиг всегда явный: hours=3 или через helpers + config.""")
