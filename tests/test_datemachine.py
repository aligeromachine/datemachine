"""Публичное API пакета: реэкспорты, версия, CLI-точка входа."""

import importlib.metadata
import tomllib
from pathlib import Path

import pytest

import datetimemachine

PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


def test_version_matches_pyproject() -> None:
    # версия из метаданных установленного пакета == version в pyproject.toml.
    # Без установки __version__ = "0.0.0" («неизвестно») — сверять нечего.
    with PYPROJECT.open("rb") as f:
        pyproject_version = tomllib.load(f)["project"]["version"]
    try:
        installed = importlib.metadata.version("datetimemachine")
    except importlib.metadata.PackageNotFoundError:
        pytest.skip("пакет не установлен — работает fallback 0.0.0")
    assert datetimemachine.__version__ == installed == pyproject_version


def test_console_script_points_to_existing_module() -> None:
    # entry point должен указывать на живой модуль: после переименования
    # пакета `datemachine.__main__` молча перестал существовать
    with PYPROJECT.open("rb") as f:
        scripts = tomllib.load(f)["project"]["scripts"]
    assert scripts  # хотя бы одна команда объявлена
    for value in scripts.values():
        module = value.partition(":")[0]
        importlib.import_module(module)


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
    assert name in datetimemachine.__all__
    assert getattr(datetimemachine, name) is not None


def test_datemachine_reexport_is_canonical() -> None:
    # импорт из корня и из модуля дают один и тот же класс
    from datetimemachine.dtmachine import DateMachine

    assert datetimemachine.DateMachine is DateMachine


def test_cli_main_prints_name_and_version(capsys: pytest.CaptureFixture) -> None:
    from datetimemachine.__main__ import main

    main()
    out = capsys.readouterr().out
    assert "name: datetimemachine" in out
    assert f"version: {datetimemachine.__version__}" in out
