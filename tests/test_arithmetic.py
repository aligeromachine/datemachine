"""Арифметика: timedelta, разность DateMachine, ошибки типов."""

from datetime import timedelta

import pytest

from datetimemachine import DateMachine

DP = DateMachine(2026, 11, 29, 14, 0, 0)


class TestAdd:
    def test_add_timedelta(self) -> None:
        assert DP + timedelta(hours=3) == DateMachine(2026, 11, 29, 17)

    def test_radd_timedelta_left(self) -> None:
        assert timedelta(hours=3) + DP == DateMachine(2026, 11, 29, 17)

    def test_add_crosses_day_and_month(self) -> None:
        assert DP + timedelta(days=1) == DateMachine(2026, 11, 30, 14)
        assert DateMachine(2026, 12, 31, 23, 59, 59) + timedelta(
            seconds=1
        ) == DateMachine(2027, 1, 1)

    def test_add_over_leap_day(self) -> None:
        assert DateMachine(2024, 2, 28) + timedelta(days=1) == DateMachine(2024, 2, 29)

    def test_add_non_timedelta_is_typeerror(self) -> None:
        with pytest.raises(TypeError):
            DP + 5  # ty: ignore[unsupported-operator]
        with pytest.raises(TypeError):
            DP + "1 day"  # ty: ignore[unsupported-operator]


class TestSub:
    def test_sub_timedelta(self) -> None:
        assert DP - timedelta(days=1) == DateMachine(2026, 11, 28, 14)

    def test_sub_datemachine_gives_timedelta(self) -> None:
        delta = DP - DateMachine(2026, 11, 29)
        assert delta == timedelta(hours=14)

    def test_sub_negative_delta(self) -> None:
        assert DP - DateMachine(2026, 11, 30) == timedelta(hours=-10)

    def test_sub_non_supported_is_typeerror(self) -> None:
        with pytest.raises(TypeError):
            DP - 1  # ty: ignore[unsupported-operator]

    def test_rsub_not_supported(self) -> None:
        # 5 - dp — у int нет __rsub__ для DateMachine → TypeError
        with pytest.raises(TypeError):
            5 - DP  # ty: ignore[unsupported-operator]


class TestMicrosecondTruncation:
    def test_partial_seconds_truncated(self) -> None:
        # DateMachine хранит целые секунды: 1.5 c → +1 c, не +2 c
        assert (DP + timedelta(microseconds=1_500_000)) == DateMachine(
            2026, 11, 29, 14, 0, 1
        )
        assert (DP + timedelta(microseconds=500_000)) == DP

    def test_documented_warning(self) -> None:
        # точность выше секунды — только через to_dt()
        precise = DP.to_dt() + timedelta(microseconds=1_500_000)
        assert precise.microsecond == 500_000


class _Sub(DateMachine):  # ty: ignore[subclass-of-dataclass-with-order]
    """Наследник без полей — для проверки отражённых операций."""


class TestRaddGuard:
    """__radd__ обязан возвращать NotImplemented, иначе RecursionError."""

    def test_base_plus_sub_is_typeerror(self) -> None:
        with pytest.raises(TypeError):
            DP + _Sub(2026, 11, 29)  # ty: ignore[unsupported-operator]

    def test_sub_plus_base_is_typeerror(self) -> None:
        with pytest.raises(TypeError):
            _Sub(2026, 11, 29) + DP  # ty: ignore[unsupported-operator]

    def test_timedelta_plus_sub_still_works(self) -> None:
        assert timedelta(hours=3) + _Sub(2026, 11, 29, 14) == _Sub(2026, 11, 29, 17)
