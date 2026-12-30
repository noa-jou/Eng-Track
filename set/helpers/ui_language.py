import json
import re

from . import app_env


MESSAGE_FILES = (
    "common",
    "menus",
    "settings",
    "transfer",
    "manual",
    "single",
    "batch",
    "edit",
    "quiz",
    "retry",
    "statistics",
)


def load_messages(language):
    """Load and merge the selected interface language files."""

    if language not in app_env.LANGUAGE_FOLDERS:
        language = app_env.DEFAULT_LANGUAGE

    folder = app_env.LANG_DIR / app_env.LANGUAGE_FOLDERS[language]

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

    # Expand shared labels before inserting user input.
    reference = re.compile(r"\{(common_[^{}]*)\}")

    def insert(match):
        key = match[1]
        text = messages.get(key)

        if not isinstance(text, str) or reference.search(text):
            raise ValueError(f"Missing or nested shared message: {key}")

        return text

    return {
        key: [reference.sub(insert, line) for line in value]
        if isinstance(value, list) else reference.sub(insert, value)
        for key, value in messages.items()
    }


def load_ui_language():
    """Load the current interface language."""

    language = app_env.read_setting(app_env.APP_UI_LANG)

    if language in app_env.LANGUAGE_FOLDERS:
        return language

    return app_env.DEFAULT_LANGUAGE


def save_language(language):
    """Save the selected interface language."""

    if language not in app_env.LANGUAGE_FOLDERS:
        raise ValueError(
            f"Unsupported interface language: {language}"
        )

    app_env.save_setting(app_env.APP_UI_LANG, language)
