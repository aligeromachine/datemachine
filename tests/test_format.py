"""Форматирование: pretty_*, strftime, __format__, legacy-шорткаты."""

import pytest

from datetimemachine import DateFmt, DateMachine

DP = DateMachine(2026, 11, 29, 14, 35, 2)


class TestPretty:
    def test_pretty(self) -> None:
        assert DP.pretty() == "29-11-2026 14:35:02"

    def test_pretty_db(self) -> None:
        assert DP.pretty_db() == "2026-11-29 14:35:02"

    def test_pretty_short(self) -> None:
        assert DP.pretty_short() == "2026-11-29"

    def test_pretty_short_with_shift(self) -> None:
        assert DP.pretty_short(days=1) == "2026-11-30"
        assert DP.pretty_short_rev(days=1) == "2026-11-28"

    def test_pretty_shortX(self) -> None:
        assert DP.pretty_shortX() == "14:35:02"

    def test_pretty_month(self) -> None:
        assert DP.pretty_month() == "2026-11"

    def test_pretty_F(self) -> None:
        assert DP.pretty_F() == "29-11-2026_14-35-02"

    def test_pretty_F_hours_shift(self) -> None:
        assert DP.pretty_F(hours=3) == "29-11-2026_17-35-02"

    def test_pretty_F_hours_is_keyword_only(self) -> None:
        # hours специально keyword-only: позиционная передача должна падать
        with pytest.raises(TypeError):
            DP.pretty_F(1, 2)  # ty: ignore[too-many-positional-arguments]

    def test_pretty_with_shift(self) -> None:
        assert DP.pretty(hours=1) == "29-11-2026 15:35:02"
        assert DP.pretty(seconds=-2) == "29-11-2026 14:35:00"


class TestStrAndFormat:
    def test_str_equals_pretty(self) -> None:
        assert str(DP) == DP.pretty()

    def test_format_with_strftime_spec(self) -> None:
        assert f"{DP:%Y/%m/%d}" == "2026/11/29"
        assert f"{DP:%H:%M}" == "14:35"

    def test_empty_format_uses_str(self) -> None:
        assert f"{DP}" == str(DP)
        assert format(DP, "") == str(DP)


class TestStrftime:
    def test_locale_independent_formats(self) -> None:
        # %A/%B зависят от локали — проверяем только числовые коды
        assert DP.strftime("%d.%m.%y") == "29.11.26"
        assert DP.strftime("%H%M%S") == "143502"

    def test_strftime_with_shift(self) -> None:
        assert DP.strftime("%H", hours=1) == "15"
        assert DP.strftime("%d", days=1, reverse=True) == "28"


class TestDateFmt:
    def test_format_constants(self) -> None:
        assert DateFmt.FormatT == "%d-%m-%Y %H:%M:%S"
        assert DateFmt.FormatDDP == "%Y-%m-%d %H:%M:%S"
        assert DateFmt.FormatF == "%d-%m-%Y_%H-%M-%S"
        assert DateFmt.FTime == "%H:%M:%S"
        assert DateFmt.FDate == "%Y-%m-%d"
        assert DateFmt.FMonth == "%Y-%m"
        assert DateFmt.DAY_BEGIN == "00:00:00"
        assert DateFmt.DAY_END == "23:59:59"


class TestLegacyShortcuts:
    def test_time_hours(self) -> None:
        assert DP.time_Hours(minutes=30) == DP.to_dt(minutes=30)

    def test_time_days(self) -> None:
        assert DP.time_Days(days=1) == DP.to_dt(days=1)

    def test_time_days_rev(self) -> None:
        assert DP.time_Days_rev(days=1) == DP.to_dt_rev(days=1)


class TestFormatPassthrough:
    def test_spec_without_percent_passes_through(self) -> None:
        # strftime возвращает текст без % как есть (как у datetime)
        assert format(DateMachine(2026, 11, 29), ">20") == ">20"
