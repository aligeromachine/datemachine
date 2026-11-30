"""Конфиг библиотеки. Всё, что тюнится под среду, — здесь.

Читается из env-переменных при импорте. Дефолты — для dev.
"""

import os
from dataclasses import dataclass, field


def _env_int(name: str, default: int) -> int:
    v = os.environ.get(name)
    return int(v) if v is not None else default


@dataclass(frozen=True, slots=True)
class Config:
    # бизнес-правило: локальное время = UTC + N часов
    tz_offset_hours: int = field(default_factory=lambda: _env_int("TZ_OFFSET_HOURS", 3))


# singleton — читается один раз при импорте
config = Config()
