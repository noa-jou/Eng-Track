import re

from . import app_env
from .app_limits import MAX_MONTHLY_WORD_LIMIT


def validate_language_code(value: str) -> bool:
    """Check the format of a translation language code."""

    pattern = r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{1,8})*"

    return bool(re.fullmatch(pattern, value))


def check_limit_input(value):
    """Validate the monthly word limit."""
    if not isinstance(value, str) or len(value) > len(str(MAX_MONTHLY_WORD_LIMIT)):
        return None
    if not value.isascii() or not value.isdecimal():
        return None
    n = int(value)
    return n if 1 <= n <= MAX_MONTHLY_WORD_LIMIT else None


def load_translation_settings():
    """Return the source language, target language and limit."""

    source = app_env.read_setting(app_env.SOURCE)
    target = app_env.read_setting(app_env.TARGET)

    limit = check_limit_input(
        app_env.read_setting(app_env.LIMIT)
    )

    return source, target, limit
