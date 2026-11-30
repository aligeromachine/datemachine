"""Преобразование в stdlib-типы: datetime, date, time, timestamp, ISO."""

from datetime import UTC, date, datetime, time, timedelta, timezone

from datetimemachine import DateMachine

FULL = DateMachine(2026, 11, 29, 14, 35, 2)


class TestToDt:
    def test_no_shift(self) -> None:
        assert FULL.to_dt() == datetime(2026, 11, 29, 14, 35, 2)

    def test_forward_shift(self) -> None:
        assert FULL.to_dt(days=1, hours=2, minutes=3, seconds=4) == datetime(
            2026, 11, 30, 16, 38, 6
        )

    def test_reverse_shift(self) -> None:
        assert FULL.to_dt_rev(hours=2) == datetime(2026, 11, 29, 12, 35, 2)
        assert FULL.to_dt(hours=2, reverse=True) == FULL.to_dt_rev(hours=2)

    def test_zero_shift_is_identity(self) -> None:
        assert FULL.to_dt() == FULL.to_dt_rev()

    def test_to_now_alias(self) -> None:
        assert FULL.to_now() == FULL.to_dt()

    def test_shift_crosses_year_boundary(self) -> None:
        assert DateMachine(2026, 12, 31).to_dt(days=1) == datetime(2027, 1, 1)


class TestToDateTime:
    def test_to_date(self) -> None:
        assert FULL.to_date() == date(2026, 11, 29)

    def test_to_time(self) -> None:
        assert FULL.to_time() == time(14, 35, 2)


class TestIsoformat:
    def test_default_sep(self) -> None:
        assert FULL.isoformat() == "2026-11-29T14:35:02"

    def test_space_sep(self) -> None:
        assert FULL.isoformat(sep=" ") == "2026-11-29 14:35:02"


class TestTimestamp:
    def test_utc_interpretation(self) -> None:
        assert (
            FULL.timestamp()
            == datetime(2026, 11, 29, 14, 35, 2, tzinfo=UTC).timestamp()
        )

    def test_custom_tz(self) -> None:
        tz3 = timezone(timedelta(hours=3))
        assert (
            FULL.timestamp(tz=tz3)
            == datetime(2026, 11, 29, 14, 35, 2, tzinfo=tz3).timestamp()
        )

    def test_roundtrip_via_load_timestamp(self) -> None:
        assert DateMachine.load_timestamp(FULL.timestamp()) == FULL


class TestIsoformatTimespec:
    def test_timespec_seconds_explicit(self) -> None:
        assert FULL.isoformat(timespec="seconds") == "2026-11-29T14:35:02"

    def test_timespec_minutes(self) -> None:
        assert FULL.isoformat(timespec="minutes") == "2026-11-29T14:35"
