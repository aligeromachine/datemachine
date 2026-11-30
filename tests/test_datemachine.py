"""Публичное API пакета: реэкспорты, версия, CLI-точка входа."""

import tomllib
from pathlib import Path

import pytest

import datemachine

PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


def test_version_matches_pyproject() -> None:
    # __version__ (из метаданных или fallback) == version в pyproject.toml
    with PYPROJECT.open("rb") as f:
        pyproject_version = tomllib.load(f)["project"]["version"]
    assert datemachine.__version__ == pyproject_version


@pytest.mark.parametrize(
    "name",
    [
        "DateMachine",
        "DateFmt",
        "Config",
        "config",
        "local_dt",
        "local_dt_now",
        "local_filename",
        "local_filename_now",
        "local_str_now",
    ],
)
def test_public_api_importable_from_root(name: str) -> None:
    assert name in datemachine.__all__
    assert getattr(datemachine, name) is not None


def test_datemachine_reexport_is_canonical() -> None:
    # импорт из корня и из модуля дают один и тот же класс
    from datemachine.dtmachine import DateMachine

    assert datemachine.DateMachine is DateMachine


def test_cli_main_prints_name_and_version(capsys: pytest.CaptureFixture) -> None:
    from datemachine.__main__ import main

    main()
    out = capsys.readouterr().out
    assert "name: datemachine" in out
    assert f"version: {datemachine.__version__}" in out
