"""DateMachine — иммутабельный value-object над datetime, только stdlib."""

import importlib.metadata

from .config import Config, config
from .date_helpers import (
    local_dt,
    local_dt_now,
    local_filename,
    local_filename_now,
    local_str_now,
)
from .dtmachine import DateFmt, DateMachine

try:
    __version__ = importlib.metadata.version("datetimemachine")
except importlib.metadata.PackageNotFoundError:  # запуск из исходников без установки
    # держать равным version в pyproject.toml — тест test_version_matches_pyproject сверяет
    __version__ = "0.0.1"

__all__ = [
    "Config",
    "DateFmt",
    "DateMachine",
    "__version__",
    "config",
    "local_dt",
    "local_dt_now",
    "local_filename",
    "local_filename_now",
    "local_str_now",
]
