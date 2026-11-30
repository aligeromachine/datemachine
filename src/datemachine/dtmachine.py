"""DateMachine — самодостаточный value-object над datetime.

Только stdlib. Ноль зависимостей от config/CONST.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta, tzinfo
from typing import ClassVar, Self, overload

__all__ = ["DateFmt", "DateMachine"]


class DateFmt:
    """Форматы и константы, относящиеся только к датам/времени."""

    FormatT: ClassVar[str] = "%d-%m-%Y %H:%M:%S"
    FormatDDP: ClassVar[str] = "%Y-%m-%d %H:%M:%S"
    FormatF: ClassVar[str] = "%d-%m-%Y_%H-%M-%S"
    FTime: ClassVar[str] = "%H:%M:%S"
    FDate: ClassVar[str] = "%Y-%m-%d"
    FMonth: ClassVar[str] = "%Y-%m"

    DAY_BEGIN: ClassVar[str] = "00:00:00"
    DAY_END: ClassVar[str] = "23:59:59"


_RE_STR_ISO = re.compile(
    r"(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})[T ]"
    r"(?P<hour>\d{2}):(?P<minute>\d{2}):(?P<second>\d{2})"
)
_RE_STR_DMY = re.compile(
    r"(?P<day>\d{2})-(?P<month>\d{2})-(?P<year>\d{4})[T ]"
    r"(?P<hour>\d{2}):(?P<minute>\d{2}):(?P<second>\d{2})"
)
_RE_NAME_DMY = re.compile(
    r"(?P<day>\d{2})-(?P<month>\d{2})-(?P<year>\d{4})_"
    r"(?P<hour>\d{2})-(?P<minute>\d{2})-(?P<second>\d{2})"
)
_RE_NAME_YMD = re.compile(
    r"(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})_"
    r"(?P<hour>\d{2})-(?P<minute>\d{2})-(?P<second>\d{2})"
)


@dataclass(frozen=True, slots=True, order=True)
class DateMachine:
    """
    Иммутабельный value-object — обёртка над naive datetime.

    - Валидация: datetime(...) в __post_init__ (реальная, а не поле-за-полем).
    - Сортировка: order=True — сравнение по (year, month, day, hour, minute, second).
    - Хешируемость: frozen=True даёт __hash__ по значению.
    - Никакого tzinfo: класс хранит компоненты "настенного" времени.
      Политика TZ — снаружи (config + helpers).
    - Секунды — целые; микросекунды не хранятся.
    """

    year: int
    month: int
    day: int
    hour: int = 0
    minute: int = 0
    second: int = 0

    def __post_init__(self) -> None:
        datetime(self.year, self.month, self.day, self.hour, self.minute, self.second)

    # =========================================================
    # Загрузка
    # =========================================================

    @classmethod
    def _from_dt(cls, dt: datetime) -> Self:
        return cls(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)

    @classmethod
    def _from_match(cls, m: re.Match[str]) -> Self:
        return cls(**{k: int(v) for k, v in m.groupdict().items()})

    @classmethod
    def _match_any(
        cls, raw: str | None, patterns: tuple[re.Pattern[str], ...]
    ) -> Self | None:
        if not raw:
            return None
        for pattern in patterns:
            m = pattern.search(raw)
            if m:
                try:
                    return cls._from_match(m)
                except ValueError:
                    # regex-валидная, но календарно неверная дата
                    # (31.02, 24:00:00, год 0000) — контракт: None, не исключение
                    continue
        return None

    @classmethod
    def load_str(cls, raw: str | None) -> Self | None:
        """ISO или DMY внутри произвольной строки."""
        return cls._match_any(raw, (_RE_STR_ISO, _RE_STR_DMY))

    @classmethod
    def load_name(cls, raw: str | None) -> Self | None:
        """Дата из имени файла: DMY или YMD с '_' и '-'."""
        return cls._match_any(raw, (_RE_NAME_DMY, _RE_NAME_YMD))

    @classmethod
    def load_dt(cls, raw: datetime | None) -> Self | None:
        """Из datetime; компоненты берутся как есть (aware — без пересчёта зоны)."""
        if raw is None:
            return None
        return cls._from_dt(raw)

    @classmethod
    def load_now(cls) -> Self:
        """Текущее время по часам ОС (naive-компоненты)."""
        return cls._from_dt(datetime.now())

    @classmethod
    def load_timestamp(cls, ts: float, tz: tzinfo = UTC) -> Self:
        """Из POSIX timestamp. Компоненты берутся в `tz` (по умолчанию UTC)."""
        return cls._from_dt(datetime.fromtimestamp(ts, tz=tz))

    # =========================================================
    # Преобразование в stdlib-типы
    # =========================================================

    def to_dt(
        self,
        days: int = 0,
        hours: int = 0,
        minutes: int = 0,
        seconds: int = 0,
        *,
        reverse: bool = False,
    ) -> datetime:
        dt = datetime(
            self.year, self.month, self.day, self.hour, self.minute, self.second
        )
        delta = timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
        return dt - delta if reverse else dt + delta

    def to_now(self) -> datetime:
        return self.to_dt()

    def to_dt_rev(
        self, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0
    ) -> datetime:
        return self.to_dt(days, hours, minutes, seconds, reverse=True)

    def to_date(self) -> date:
        return date(self.year, self.month, self.day)

    def to_time(self) -> time:
        return time(self.hour, self.minute, self.second)

    def timestamp(self, tz: tzinfo = UTC) -> float:
        """POSIX timestamp. Naive-компоненты интерпретируются в `tz` (UTC)."""
        return self.to_dt().replace(tzinfo=tz).timestamp()

    def isoformat(self, sep: str = "T", timespec: str | None = None) -> str:
        """ISO 8601 без зоны (naive). Для совместимости с datetime.isoformat."""
        if timespec is None:
            return self.to_dt().isoformat(sep=sep)
        return self.to_dt().isoformat(sep=sep, timespec=timespec)

    # =========================================================
    # Арифметика
    # =========================================================
    # ⚠️ DateMachine хранит целые секунды — микросекунды timedelta
    #    отбрасываются. Нужна точность — используйте to_dt().

    def __add__(self, other: timedelta) -> Self:
        if not isinstance(other, timedelta):
            return NotImplemented
        return type(self)._from_dt(self.to_dt() + other)

    def __radd__(self, other: timedelta) -> Self:
        return self + other

    @overload
    def __sub__(self, other: timedelta) -> Self: ...
    @overload
    def __sub__(self, other: DateMachine) -> timedelta: ...

    def __sub__(self, other: timedelta | DateMachine) -> Self | timedelta:
        if isinstance(other, timedelta):
            return type(self)._from_dt(self.to_dt() - other)
        if isinstance(other, DateMachine):
            return self.to_dt() - other.to_dt()
        return NotImplemented

    # =========================================================
    # Производные значения
    # =========================================================

    def replace(
        self,
        *,
        year: int | None = None,
        month: int | None = None,
        day: int | None = None,
        hour: int | None = None,
        minute: int | None = None,
        second: int | None = None,
    ) -> Self:
        """Новый объект с заменёнными полями (как datetime.replace)."""
        return type(self)(
            year=year if year is not None else self.year,
            month=month if month is not None else self.month,
            day=day if day is not None else self.day,
            hour=hour if hour is not None else self.hour,
            minute=minute if minute is not None else self.minute,
            second=second if second is not None else self.second,
        )

    def start_of_day(self) -> Self:
        return self.replace(hour=0, minute=0, second=0)

    def end_of_day(self) -> Self:
        return self.replace(hour=23, minute=59, second=59)

    def weekday(self) -> int:
        """0 = понедельник, 6 = воскресенье (конвенция stdlib)."""
        return self.to_dt().weekday()

    def is_weekend(self) -> bool:
        return self.weekday() >= 5

    # =========================================================
    # Форматирование
    # =========================================================

    def strftime(
        self,
        fmt: str,
        days: int = 0,
        hours: int = 0,
        minutes: int = 0,
        seconds: int = 0,
        *,
        reverse: bool = False,
    ) -> str:
        """Публичный strftime с необязательным сдвигом."""
        return self.to_dt(days, hours, minutes, seconds, reverse=reverse).strftime(fmt)

    def _fmt(
        self,
        fmt: str,
        days: int = 0,
        hours: int = 0,
        minutes: int = 0,
        seconds: int = 0,
        *,
        reverse: bool = False,
    ) -> str:
        return self.strftime(fmt, days, hours, minutes, seconds, reverse=reverse)

    def pretty(
        self, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0
    ) -> str:
        """Формат по умолчанию: ``%d-%m-%Y %H:%M:%S`` (совпадает с __str__)."""
        return self._fmt(DateFmt.FormatT, days, hours, minutes, seconds)

    def pretty_db(
        self, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0
    ) -> str:
        """Для БД/логов: ``%Y-%m-%d %H:%M:%S`` (сортируется как строка)."""
        return self._fmt(DateFmt.FormatDDP, days, hours, minutes, seconds)

    def pretty_short(
        self, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0
    ) -> str:
        """Только дата: ``%Y-%m-%d``."""
        return self._fmt(DateFmt.FDate, days, hours, minutes, seconds)

    def pretty_short_rev(
        self, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0
    ) -> str:
        """Только дата с обратным сдвигом: ``%Y-%m-%d``."""
        return self._fmt(DateFmt.FDate, days, hours, minutes, seconds, reverse=True)

    def pretty_shortX(
        self, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0
    ) -> str:
        """Только время: ``%H:%M:%S``."""
        return self._fmt(DateFmt.FTime, days, hours, minutes, seconds)

    def pretty_month(
        self, days: int = 0, hours: int = 0, minutes: int = 0, seconds: int = 0
    ) -> str:
        """Год-месяц: ``%Y-%m``."""
        return self._fmt(DateFmt.FMonth, days, hours, minutes, seconds)

    def pretty_F(
        self, days: int = 0, *, hours: int = 0, minutes: int = 0, seconds: int = 0
    ) -> str:
        """Имя файла: ``%d-%m-%Y_%H-%M-%S``.

        hours/minutes/seconds — keyword-only: позиционная передача упадёт
        TypeError, а не сдвинет дату молча.
        """
        return self._fmt(DateFmt.FormatF, days, hours, minutes, seconds)

    def __format__(self, spec: str) -> str:
        """f"{dp:%Y-%m-%d}" → через strftime. Без spec → __str__.

        Как у datetime.__format__: spec передаётся в strftime как есть —
        текст без ``%`` возвращается без изменений (выравнивание вида
        ``f"{dp:>20}"`` не поддерживается).
        """
        if not spec:
            return str(self)
        return self.to_dt().strftime(spec)

    def __str__(self) -> str:
        return self.pretty()

    # =========================================================
    # Шорткаты (legacy — оставлены для совместимости)
    # =========================================================

    def time_Hours(self, hours: int = 0, minutes: int = 0) -> datetime:
        return self.to_dt(hours=hours, minutes=minutes)

    def time_Days(self, days: int = 0) -> datetime:
        return self.to_dt(days=days)

    def time_Days_rev(self, days: int = 0) -> datetime:
        return self.to_dt_rev(days=days)
