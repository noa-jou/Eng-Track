from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

from .env import (
    APP_UI_LANG,
    LANGUAGE_FOLDERS,
    LIMIT,
    SETTINGS_FILE,
    USED_PREFIX,
    parse_word_limit,
    read_setting,
)


def save_setting(name, value, path=SETTINGS_FILE):
    """Update one setting, or remove it if value is None."""

    path = Path(path)

    if value is not None:
        value = str(value)

        if "\n" in value or "\r" in value:
            raise ValueError("A setting must fit on one line.")

    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
    else:
        lines = []

    updated = []

    for line in lines:
        key, separator, _ = line.partition("=")

        if separator and key.strip() == name:
            continue

        updated.append(line)

    if value is not None:
        updated.append(f"{name}={value}")

    temp_path = None

    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            delete=False,
        ) as temp:
            temp_path = Path(temp.name)

            for line in updated:
                temp.write(line + "\n")

        temp_path.replace(path)

    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def save_language(language, path=SETTINGS_FILE):
    """Save the selected interface language."""

    if language not in LANGUAGE_FOLDERS:
        raise ValueError(
            f"Unsupported interface language: {language}"
        )

    save_setting(APP_UI_LANG, language, path)


def current_usage(path=SETTINGS_FILE):
    """Return the current month's setting name and usage."""

    month = datetime.now().strftime("%Y%m")
    key = f"{USED_PREFIX}{month}"

    value = read_setting(key, path)

    if value is None:
        return key, 0

    if (
        not value.isascii()
        or not value.isdecimal()
        or len(value) > 18
    ):
        raise ValueError("Invalid monthly translation usage.")

    return key, int(value)


def remaining_words(path=SETTINGS_FILE):
    """Return the remaining local translation allowance."""

    try:
        limit = parse_word_limit(
            read_setting(LIMIT, path)
        )

        if limit is None:
            return 0

        _, used = current_usage(path)

    except ValueError:
        return 0

    return max(0, limit - used)


def count_success(path=SETTINGS_FILE):
    """Count one successful word translation."""

    key, used = current_usage(path)

    save_setting(key, used + 1, path)