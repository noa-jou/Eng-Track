import json

from .env import (
    API_KEY_SETTING,
    APP_UI_LANG,
    DEFAULT_LANGUAGE,
    LANG_DIR,
    LANGUAGE_FOLDERS,
    LIMIT,
    SOURCE,
    TARGET,
    read_setting,
)

from .check import (
    validate_api_key
)
    

from .dict import URLS 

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

def load_limit(notice):
    """Display a translation allowance notice and related URLs."""

    print(notice)
    print()
    print(URLS["quotas_url"])
    print(URLS["price_url"])
    print(URLS["billing_url"])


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


def load_ui_language():
    """Load the current interface language."""

    language = read_setting(APP_UI_LANG)

    if language in LANGUAGE_FOLDERS:
        return language

    return DEFAULT_LANGUAGE


def load_api_key():
    """Load the saved Google Cloud Translation API key."""

    key = read_setting(API_KEY_SETTING)

    if "key_valid" == validate_api_key(key):
        return key
    else:
        return False


def load_translation_settings():
    """Return the source language, target language and limit."""

    source = read_setting(SOURCE)
    target = read_setting(TARGET)
    limit =  read_setting(LIMIT)

    return source, target, limit


def load_api_guide(messages):
    """Display the Google Cloud Translation setup guide."""

    print("\n---")
    print(messages["api_guide_option"])
    print()

    print(
        "\n".join(
            messages["api_guide_lines"]
        ).format(**URLS)
    )

    print()