from pathlib import Path
from tempfile import NamedTemporaryFile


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


def read_setting(name):
    """Read a single setting from the environment file."""

    path = Path(SETTINGS_FILE)

    if not path.exists():
        return None

    for line in path.read_text(encoding="utf-8").splitlines():
        key, separator, value = line.partition("=")

        if separator and key.strip() == name:
            return value.strip()

    return None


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
