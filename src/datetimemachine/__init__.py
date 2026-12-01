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
    # "0.0.0" — метка «версия неизвестна»: метаданных нет, а угаданная
    # версия врёт (установленная всегда берётся из метаданных выше)
    __version__ = "0.0.0"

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
