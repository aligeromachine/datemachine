"""Конфиг: чтение env, дефолты, иммутабельность singleton-класса."""

import pytest

from datetimemachine.config import Config, _env_int, config


class TestEnvInt:
    def test_default_when_unset(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("TEST_DTM_INT", raising=False)
        assert _env_int("TEST_DTM_INT", 5) == 5

    def test_reads_value(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("TEST_DTM_INT", "7")
        assert _env_int("TEST_DTM_INT", 5) == 7

    def test_invalid_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("TEST_DTM_INT", "abc")
        with pytest.raises(ValueError):
            _env_int("TEST_DTM_INT", 5)


class TestConfig:
    def test_default_tz_without_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("TZ_OFFSET_HOURS", raising=False)
        assert Config().tz_offset_hours == 3

    def test_env_override_tz(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("TZ_OFFSET_HOURS", "0")
        assert Config().tz_offset_hours == 0

    def test_negative_tz(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("TZ_OFFSET_HOURS", "-5")
        assert Config().tz_offset_hours == -5

    def test_invalid_tz_env_raises_at_construction(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("TZ_OFFSET_HOURS", "not-a-number")
        with pytest.raises(ValueError):
            Config()

    def test_frozen(self) -> None:
        with pytest.raises(Exception):  # noqa: B017 — FrozenInstanceError
            config.tz_offset_hours = 0  # ty: ignore[invalid-assignment]

    def test_singleton_is_config(self) -> None:
        assert isinstance(config, Config)
