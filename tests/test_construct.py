"""Создание DateMachine: валидация, иммутабельность, сравнение, хеш."""

from dataclasses import FrozenInstanceError

import pytest

from datetimemachine import DateMachine


class TestConstruct:
    def test_minimal_date_only(self) -> None:
        dp = DateMachine(2026, 11, 29)
        assert (dp.year, dp.month, dp.day) == (2026, 11, 29)
        assert (dp.hour, dp.minute, dp.second) == (0, 0, 0)

    def test_full_components(self) -> None:
        dp = DateMachine(2026, 11, 29, 14, 35, 2)
        assert (dp.year, dp.month, dp.day, dp.hour, dp.minute, dp.second) == (
            2026,
            11,
            29,
            14,
            35,
            2,
        )

    def test_leap_year_february_29_allowed(self) -> None:
        DateMachine(2024, 2, 29)

    @pytest.mark.parametrize(
        ("y", "m", "d"),
        [(2026, 2, 31), (2023, 2, 29), (2026, 13, 1), (2026, 0, 1), (2026, 1, 0)],
    )
    def test_invalid_date_raises_valueerror(self, y, m, d) -> None:
        with pytest.raises(ValueError):
            DateMachine(y, m, d)

    @pytest.mark.parametrize(
        ("h", "mi", "s"),
        [(25, 0, 0), (0, 61, 0), (0, 0, 61), (-1, 0, 0), (0, -1, 0), (0, 0, -1)],
    )
    def test_invalid_time_raises_valueerror(self, h, mi, s) -> None:
        with pytest.raises(ValueError):
            DateMachine(2026, 1, 1, h, mi, s)


class TestImmutability:
    def test_field_mutation_forbidden(self) -> None:
        dp = DateMachine(2026, 11, 29)
        with pytest.raises(FrozenInstanceError):
            dp.year = 2027  # ty: ignore[invalid-assignment]

    def test_no_instance_dict_slots(self) -> None:
        assert not hasattr(DateMachine(2026, 1, 1), "__dict__")

    def test_replace_returns_new_object(self) -> None:
        dp = DateMachine(2026, 11, 29)
        dp2 = dp.replace(year=2027)
        assert dp is not dp2
        assert dp.year == 2026


class TestEqualityAndOrder:
    def test_eq_by_value(self) -> None:
        assert DateMachine(2026, 11, 29) == DateMachine(2026, 11, 29)
        assert DateMachine(2026, 11, 29) != DateMachine(2026, 11, 30)
        assert DateMachine(2026, 11, 29) != "not a date"

    def test_ordering_by_components(self) -> None:
        earlier = DateMachine(2026, 11, 29, 10)
        later = DateMachine(2026, 11, 29, 11)
        assert earlier < later
        assert not earlier > later
        assert not later < earlier

    def test_year_dominates_month_day(self) -> None:
        assert DateMachine(2026, 12, 31) < DateMachine(2027, 1, 1)

    def test_sort_mixed(self) -> None:
        dates = [
            DateMachine(2026, 11, 29),
            DateMachine(2026, 1, 15),
            DateMachine(2026, 11, 29, 10),
        ]
        assert sorted(dates) == [
            DateMachine(2026, 1, 15),
            DateMachine(2026, 11, 29),
            DateMachine(2026, 11, 29, 10),
        ]
        assert max(dates) == DateMachine(2026, 11, 29, 10)
        assert min(dates) == DateMachine(2026, 1, 15)


class TestHashability:
    def test_set_dedup(self) -> None:
        seen = {
            DateMachine(2026, 11, 29),
            DateMachine(2026, 11, 29),  # дубликат
            DateMachine(2026, 11, 30),
        }
        assert len(seen) == 2

    def test_dict_key_by_value(self) -> None:
        cache: dict[DateMachine, str] = {DateMachine(2026, 1, 1): "новый год"}
        assert cache[DateMachine(2026, 1, 1)] == "новый год"

    def test_hash_consistent_with_equality(self) -> None:
        a = DateMachine(2026, 11, 29, 14, 35, 2)
        b = DateMachine(2026, 11, 29, 14, 35, 2)
        assert hash(a) == hash(b)
        assert a is not b
