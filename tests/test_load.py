"""Загрузка DateMachine из строк, имён файлов, datetime и timestamp."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from datetimemachine import DateMachine

FULL = DateMachine(2026, 11, 29, 14, 35, 2)


class TestLoadStr:
    @pytest.mark.parametrize(
        "raw",
        [
            "2026-11-29T14:35:02",  # ISO с T
            "2026-11-29 14:35:02",  # ISO с пробелом
            "29-11-2026 14:35:02",  # DMY
            "prefix_2026-11-29T14:35:02.log",  # внутри строки
        ],
    )
    def test_parses_to_full(self, raw: str) -> None:
        assert DateMachine.load_str(raw) == FULL

    @pytest.mark.parametrize(
        "raw",
        [
            None,
            "",
            "   ",
            "мусор без даты",
            "2026-11-29",  # без времени — не матчится
            "29-11-2026",  # без времени — не матчится
            "29-11-26 14:35:02",  # двузначный год не матчится
        ],
    )
    def test_unparseable_returns_none(self, raw) -> None:
        assert DateMachine.load_str(raw) is None

    def test_iso_takes_precedence_over_dmy(self) -> None:
        # 02-03-2026 по ISO-паттерну не матчится (год в конце), поэтому DMY
        dp = DateMachine.load_str("02-03-2026 10:00:00")
        assert dp == DateMachine(2026, 3, 2, 10)

    def test_microseconds_ignored(self) -> None:
        dp = DateMachine.load_str("2026-11-29T14:35:02.123456")
        assert dp == FULL


class TestLoadName:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("29-11-2026_14-35-02", FULL),
            ("2026-11-29_14-35-02", FULL),
            ("report_29-11-2026_14-35-02.csv", FULL),
            ("data_2026-11-29_11-35-02.json", DateMachine(2026, 11, 29, 11, 35, 2)),
        ],
    )
    def test_parses_filename(self, raw: str, expected: DateMachine) -> None:
        assert DateMachine.load_name(raw) == expected

    @pytest.mark.parametrize("raw", [None, "", "no_date_here.log"])
    def test_unparseable_returns_none(self, raw) -> None:
        assert DateMachine.load_name(raw) is None


class TestLoadDt:
    def test_from_naive_datetime(self) -> None:
        assert DateMachine.load_dt(datetime(2026, 11, 29, 14, 35, 2)) == FULL

    def test_from_aware_keeps_wall_components(self) -> None:
        aware = datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC)
        dp = DateMachine.load_dt(aware)
        assert dp is not None  # вход не None → результат не None
        assert (dp.hour, dp.minute) == (12, 0)  # компоненты, не пересчёт зоны

    def test_none_returns_none(self) -> None:
        assert DateMachine.load_dt(None) is None

    def test_microseconds_dropped(self) -> None:
        dp = DateMachine.load_dt(datetime(2026, 1, 1, 0, 0, 0, 999_999))
        assert dp is not None  # вход не None → результат не None
        assert dp.second == 0
        assert dp == DateMachine(2026, 1, 1)


class TestLoadNow:
    def test_close_to_system_now(self) -> None:
        dp = DateMachine.load_now()
        assert abs(dp.to_dt() - datetime.now()) < timedelta(seconds=2)


class TestLoadTimestamp:
    TS = 1795962902.0  # 2026-11-29 14:35:02 UTC

    def test_utc_by_default(self) -> None:
        assert DateMachine.load_timestamp(self.TS) == FULL

    def test_custom_tz_shifts_components(self) -> None:
        tz3 = timezone(timedelta(hours=3))
        dp = DateMachine.load_timestamp(self.TS, tz=tz3)
        assert dp == DateMachine(2026, 11, 29, 17, 35, 2)

    def test_roundtrip(self) -> None:
        ts = FULL.timestamp()
        assert DateMachine.load_timestamp(ts) == FULL

    def test_epoch(self) -> None:
        assert DateMachine.load_timestamp(0) == DateMachine(1970, 1, 1)


class TestInvalidCalendarDates:
    """Regex-валидные, но календарно неверные строки — контракт: None."""

    @pytest.mark.parametrize(
        "raw",
        [
            "2026-02-30 10:00:00",  # 30 февраля
            "2026-11-29T24:00:00",  # hour=24
            "0000-01-01 00:00:00",  # year=0
            "2026-13-40 10:00:00",  # месяц 13, день 40
            "31-02-2026 10:00:00",  # DMY: 31 февраля
        ],
    )
    def test_load_str_invalid_calendar_returns_none(self, raw: str) -> None:
        assert DateMachine.load_str(raw) is None

    def test_load_name_invalid_calendar_returns_none(self) -> None:
        assert DateMachine.load_name("rep_31-02-2026_10-00-00.csv") is None
