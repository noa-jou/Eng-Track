from datetime import datetime

from . import app_env
from .translation_settings import check_limit_input


def current_usage():
    """Return the current month's setting name and usage."""

    month = datetime.now().strftime("%Y%m")

    var_name = f"{app_env.USED_PREFIX}{month}"

    value = app_env.read_setting(var_name)

    if value is None:
        return var_name, 0

    if not value.isascii() or not value.isdecimal():
        raise ValueError("Invalid monthly translation usage.")

    return var_name, int(value)


def monthly_balance():
    """Return (used, remaining), or (None, None) for an invalid limit."""

    limit = check_limit_input(app_env.read_setting(app_env.LIMIT))
    if limit is None:
        return None, None

    _, used = current_usage()
    return used, max(0, limit - used)


def remaining_words():
    """Block translation until the local limit is valid."""

    _, remain = monthly_balance()
    return 0 if remain is None else remain


def count_success():
    """Count one successful word translation."""

    key, used = current_usage()

    app_env.save_setting(key, used + 1)
