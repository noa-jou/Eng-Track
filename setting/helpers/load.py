import json
from pathlib import Path

from .env import (
    API_KEY_SETTING,
    APP_UI_LANG,
    DEFAULT_LANGUAGE,
    DEFAULT_MONTHLY_WORD_LIMIT,
    DEFAULT_SOURCE,
    DEFAULT_TARGET,
    LANG_DIR,
    LANGUAGE_FOLDERS,
    LIMIT,
    SETTINGS_FILE,
    SOURCE,
    TARGET,
    parse_word_limit,
    read_setting,
)

from .save import remaining_words, save_setting


MESSAGE_FILES = (
    "menus",
    "settings",
    "manual",
    "single",
    "batch",
    "edit",
    "quiz",
    "retry",
    "statistics",
)


def ensure_settings_file(path=SETTINGS_FILE):
    """Create missing settings without replacing existing values."""

    path = Path(path)

    defaults = {
        APP_UI_LANG: DEFAULT_LANGUAGE,
        SOURCE: DEFAULT_SOURCE,
        TARGET: DEFAULT_TARGET,
        LIMIT: str(DEFAULT_MONTHLY_WORD_LIMIT),
    }

    for name, value in defaults.items():
        if read_setting(name, path) in (None, ""):
            save_setting(name, value, path)


def load_messages(language):
    """Load and merge the selected interface language files."""

    if language not in LANGUAGE_FOLDERS:
        language = DEFAULT_LANGUAGE

    folder = LANG_DIR / LANGUAGE_FOLDERS[language]

    messages = {}

    for name in MESSAGE_FILES:
        path = folder / f"{name}.json"

        section = json.loads(
            path.read_text(encoding="utf-8")
        )

        if not isinstance(section, dict):
            raise ValueError(
                f"Expected a JSON object in {path}"
            )

        duplicates = messages.keys() & section.keys()

        if duplicates:
            keys = ", ".join(sorted(duplicates))

            raise ValueError(
                f"Duplicate message keys in {path}: {keys}"
            )

        messages.update(section)

    return messages


def load_language(path=SETTINGS_FILE):
    """Load the current interface language."""

    ensure_settings_file(path)

    language = read_setting(APP_UI_LANG, path)

    if language in LANGUAGE_FOLDERS:
        return language

    return DEFAULT_LANGUAGE


def load_api_key(path=SETTINGS_FILE):
    """Load the saved Google Cloud Translation API key."""

    key = read_setting(API_KEY_SETTING, path)

    if key in (None, "", "0"):
        return None

    return key


def load_monthly_word_limit(path=SETTINGS_FILE):
    """Return the monthly limit and remaining allowance."""

    ensure_settings_file(path)

    limit = parse_word_limit(
        read_setting(LIMIT, path)
    )

    return limit, remaining_words(path)


def load_translation_settings(path=SETTINGS_FILE):
    """Return the source language, target language and limit."""

    ensure_settings_file(path)

    source = read_setting(SOURCE, path)
    target = read_setting(TARGET, path)

    limit = parse_word_limit(
        read_setting(LIMIT, path)
    )

    return source, target, limit