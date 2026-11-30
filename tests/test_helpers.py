"""Helper-функции: сдвиг TZ (явный аргумент и через config), now-функции."""

from datetime import datetime, timedelta

import pytest

from datetimemachine import DateFmt, DateMachine, date_helpers
from datetimemachine.config import Config

DP = DateMachine(2026, 1, 1, 12, 0, 0)


class TestExplicitTz:
    """Явный tz_hours переопределяет config — не зависит от окружения."""

    def test_local_filename_utc(self) -> None:
        assert date_helpers.local_filename(DP, tz_hours=0) == "01-01-2026_12-00-00"

    def test_local_filename_plus3(self) -> None:
        assert date_helpers.local_filename(DP, tz_hours=3) == "01-01-2026_15-00-00"

    def test_local_filename_negative(self) -> None:
        assert date_helpers.local_filename(DP, tz_hours=-5) == "01-01-2026_07-00-00"

    def test_local_dt(self) -> None:
        assert date_helpers.local_dt(DP, tz_hours=2) == datetime(2026, 1, 1, 14, 0, 0)


class TestConfigDriven:
    """Без явного аргумента берётся config.tz_offset_hours."""

    @pytest.fixture(autouse=True)
    def fake_config(self, monkeypatch: pytest.MonkeyPatch) -> None:
        # date_helpers читает config из своего пространства имён — подменяем там
        monkeypatch.setattr(date_helpers, "config", Config(tz_offset_hours=5))

    def test_local_filename_uses_config_tz(self) -> None:
        assert date_helpers.local_filename(DP) == "01-01-2026_17-00-00"

    def test_local_dt_uses_config_tz(self) -> None:
        assert date_helpers.local_dt(DP) == datetime(2026, 1, 1, 17, 0, 0)

    def test_explicit_tz_still_wins(self) -> None:
        assert date_helpers.local_filename(DP, tz_hours=0) == "01-01-2026_12-00-00"


class TestNowFunctions:
    """Завязаны на системные часы: проверяем формат и согласовость с load_now."""

    TOLERANCE = timedelta(seconds=2)

    def test_local_dt_now_applies_tz(self) -> None:
        got = date_helpers.local_dt_now(tz_hours=1)
        expected = DateMachine.load_now().to_dt(hours=1)
        assert abs(got - expected) < self.TOLERANCE

    def test_local_filename_now_format(self) -> None:
        got = date_helpers.local_filename_now(tz_hours=0)
        dp = DateMachine.load_name(got)
        assert dp is not None  # парсится собственным load_name
        assert abs(dp.to_dt() - DateMachine.load_now().to_dt()) < self.TOLERANCE

    def test_local_str_now_default_format(self) -> None:
        got = date_helpers.local_str_now(tz_hours=0)
        assert len(got) == len("00-00-0000 00:00:00")

    def test_local_str_now_custom_format(self) -> None:
        got = date_helpers.local_str_now(DateFmt.FormatDDP, tz_hours=0)
        parsed = DateMachine.load_str(got)
        assert parsed is not None
        assert abs(parsed.to_dt() - DateMachine.load_now().to_dt()) < self.TOLERANCE
