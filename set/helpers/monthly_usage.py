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


def remaining_words():
    """Return the remaining local translation allowance."""

    limit = check_limit_input(app_env.read_setting(app_env.LIMIT))

    if limit is None:
        return 0

    _, used = current_usage()

    return max(0, limit - used)


def count_success():
    """Count one successful word translation."""

    key, used = current_usage()

    app_env.save_setting(key, used + 1)
