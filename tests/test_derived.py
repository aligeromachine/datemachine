"""Производные значения: replace, границы дня, дни недели."""

import pytest

from datetimemachine import DateMachine

DP = DateMachine(2026, 11, 29, 14, 35, 2)


class TestReplace:
    def test_partial_replace(self) -> None:
        assert DP.replace(day=1) == DateMachine(2026, 11, 1, 14, 35, 2)
        assert DP.replace(hour=0, minute=0) == DateMachine(2026, 11, 29, 0, 0, 2)

    def test_full_replace(self) -> None:
        assert DP.replace(year=2027, month=1, day=1) == DateMachine(
            2027, 1, 1, 14, 35, 2
        )

    def test_no_args_returns_equal(self) -> None:
        assert DP.replace() == DP
        assert DP.replace() is not DP

    def test_invalid_combination_raises(self) -> None:
        with pytest.raises(ValueError):
            DP.replace(day=31, month=2)
        with pytest.raises(ValueError):
            DP.replace(hour=25)


class TestDayBounds:
    def test_start_of_day(self) -> None:
        assert DP.start_of_day() == DateMachine(2026, 11, 29)

    def test_end_of_day(self) -> None:
        assert DP.end_of_day() == DateMachine(2026, 11, 29, 23, 59, 59)

    def test_bounds_bracket_the_day(self) -> None:
        assert DP.start_of_day() <= DP <= DP.end_of_day()


class TestWeekday:
    # проверено: 2026-11-29 — воскресенье, 2026-01-01 — четверг
    def test_known_weekdays(self) -> None:
        assert DateMachine(2026, 11, 29).weekday() == 6  # вс
        assert DateMachine(2026, 1, 1).weekday() == 3  # чт

    def test_weekend(self) -> None:
        assert DateMachine(2026, 11, 29).is_weekend() is True  # вс
        assert DateMachine(2026, 11, 28).is_weekend() is True  # сб
        assert DateMachine(2026, 11, 27).is_weekend() is False  # пт
        assert DateMachine(2026, 1, 1).is_weekend() is False  # чт
