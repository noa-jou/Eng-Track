import re
from pathlib import Path


# Project paths
SETTING_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = SETTING_DIR.parent

SETTINGS_FILE = PROJECT_DIR / ".env"
LANG_DIR = SETTING_DIR / "lang"


# Environment variable names
APP_UI_LANG = "ENG_TRACK_LANGUAGE"

SOURCE = "ENG_TRACK_TRANSLATION_SOURCE"
TARGET = "ENG_TRACK_TRANSLATION_TARGET"

LIMIT = "ENG_TRACK_MONTHLY_API_TRANS_WORD_LIMIT"
USED_PREFIX = "ENG_TRACK_MONTHLY_API_USED_WORD_"

API_KEY_SETTING = "GOOGLE_CLOUD_TRANSLATION_API_KEY"


# Default settings
DEFAULT_LANGUAGE = "en"
DEFAULT_SOURCE = "en"
DEFAULT_TARGET = "zh-TW"
DEFAULT_MONTHLY_WORD_LIMIT = 2000


# Supported interface languages
LANGUAGE_FOLDERS = {
    "en": "en",
    "zh-TW": "zh",
}


def read_setting(name, path=SETTINGS_FILE):
    """Read a single setting from the environment file."""

    path = Path(path)

    if not path.exists():
        return None

    for line in path.read_text(encoding="utf-8").splitlines():
        key, separator, value = line.partition("=")

        if separator and key.strip() == name:
            return value.strip()

    return None


def parse_word_limit(value):
    """Return a valid monthly word limit or None."""

    if not isinstance(value, str):
        return None

    if not re.fullmatch(r"[0-9]{1,18}", value):
        return None

    limit = int(value)

    return limit if limit > 0 else None