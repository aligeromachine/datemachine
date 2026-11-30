"""Helper-функции: единственная связка Config ↔ DateMachine.

Если меняется политика TZ — правится только этот файл.
DateMachine остаётся TZ-агностичным и переиспользуемым.
"""

from datetime import datetime

from .config import config
from .dtmachine import DateFmt, DateMachine


def _tz(tz_hours: int | None) -> int:
    """Явный аргумент переопределяет config."""
    return tz_hours if tz_hours is not None else config.tz_offset_hours


def local_filename_now(tz_hours: int | None = None) -> str:
    """Имя файла по локальному времени: формат FormatF со сдвигом TZ."""
    return DateMachine.load_now().pretty_F(hours=_tz(tz_hours))


def local_filename(dp: DateMachine, tz_hours: int | None = None) -> str:
    """Имя файла по локальному времени для произвольной даты."""
    return dp.pretty_F(hours=_tz(tz_hours))


def local_dt_now(tz_hours: int | None = None) -> datetime:
    """Текущее локальное время как datetime (для БД/логов/арифметики)."""
    return DateMachine.load_now().to_dt(hours=_tz(tz_hours))


def local_dt(dp: DateMachine, tz_hours: int | None = None) -> datetime:
    """Локальное время для произвольной даты."""
    return dp.to_dt(hours=_tz(tz_hours))


def local_str_now(fmt: str = DateFmt.FormatT, tz_hours: int | None = None) -> str:
    """Текущее локальное время в произвольном формате."""
    return DateMachine.load_now().strftime(fmt, hours=_tz(tz_hours))
