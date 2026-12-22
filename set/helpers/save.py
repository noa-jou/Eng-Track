from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from getpass import getpass

from .env import (
    API_KEY_SETTING,
    APP_UI_LANG,
    LANGUAGE_FOLDERS,
    LIMIT,
    SETTINGS_FILE,
    USED_PREFIX,
    read_setting,
    DEFAULT_LANGUAGE,
    SOURCE,
    TARGET,
    DEFAULT_SOURCE,
    DEFAULT_TARGET,
    DEFAULT_MONTHLY_WORD_LIMIT
)

from .check import (
    check_limit_input,
    validate_api_key,
)

def save_setting(name, value):
    """Update one setting, or remove it if value is None."""

    path = Path(SETTINGS_FILE)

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


def ensure_settings_file():
    """Create missing settings without replacing existing values."""

    defaults = {
        APP_UI_LANG: DEFAULT_LANGUAGE,
        SOURCE: DEFAULT_SOURCE,
        TARGET: DEFAULT_TARGET,
        LIMIT: str(DEFAULT_MONTHLY_WORD_LIMIT),
    }

    for name, value in defaults.items():
        if read_setting(name) in (None, ""):
            save_setting(name, value)


def save_language(language):
    """Save the selected interface language."""

    if language not in LANGUAGE_FOLDERS:
        raise ValueError(
            f"Unsupported interface language: {language}"
        )

    save_setting(APP_UI_LANG, language)


def enter_api_key(messages):
    """Validate a new API key before saving it."""

    key = getpass(messages["settings_enter_key"]).strip()

    if key in ("", "0"):
        return

    print()
    print(messages["settings_key_checking"])

    result = validate_api_key(key)

    print(messages[result])

    if result != "settings_key_valid":
        print(messages["settings_key_unsaved"])
        return

    try:
        save_setting(API_KEY_SETTING, key)

    except (OSError, UnicodeError):
        print(messages["settings_key_save_error"])
        print(messages["settings_key_unsaved"])
        return

    print(messages["settings_key_saved"])


def remove_api_key(messages):
    """Remove the saved API key after confirmation."""

    print()

    while True:
        answer = input(
            messages["settings_remove_key_confirm"]
        ).strip().casefold()

        if answer in ("", "0", "n", "no"):
            return

        if answer in ("y", "yes"):
            save_setting(API_KEY_SETTING, None)

            print(messages["settings_key_removed"])
            return

        print(messages["common_invalid_option"])


def current_usage():
    """Return the current month's setting name and usage."""

    month = datetime.now().strftime("%Y%m")
    var_name = f"{USED_PREFIX}{month}"

    value = read_setting(var_name)

    if value is None:
        return var_name, 0

    if (
        not value.isascii()
        or not value.isdecimal()
        or len(value) > 18
    ):
        raise ValueError("Invalid monthly translation usage.")

    return var_name, int(value)


def remaining_words():
    """Return the remaining local translation allowance."""

    try:
        limit = check_limit_input(
            read_setting(LIMIT)
        )

        if limit is None:
            return 0

        _, used = current_usage()

    except ValueError:
        return 0

    return max(0, limit - used)


def count_success():
    """Count one successful word translation."""

    key, used = current_usage()

    save_setting(key, used + 1)