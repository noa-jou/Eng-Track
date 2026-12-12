from contextlib import closing
from sqlite3 import Error
from data.open import DB_PATH, open_database

from setting.helpers.dict import URLS
from setting.helpers.load import (
    load_api_key,
    load_translation_settings,
)
from setting.helpers.save import remaining_words
import unicodedata


def comparison_key(text):
    """Normalize text for case-insensitive word comparison."""

    return unicodedata.normalize("NFC", text).casefold()

def card_exists(db, spelling):
    """Check whether a flashcard already exists."""

    return db.execute(
        """
        SELECT 1
        FROM cards
        WHERE spelling = ? COLLATE NOCASE
        """,
        (spelling,),
    ).fetchone() is not None


def card_duplicate(spelling, messages):
    """Check whether a flashcard already exists."""

    try:
        with closing(open_database(DB_PATH)) as db:
            exists = card_exists(db, spelling)

    except (Error, OSError, ValueError):
        print()
        print(
            messages["card_check_error"].format(
                word=spelling
            )
        )
        return None

    if exists:
        print(
            messages["manual_duplicate"].format(
                word=spelling
            )
        )

    return exists


def check_env_setting(messages):
    """Check the settings required for Google translation."""

    try:
        source, target, limit = load_translation_settings()
        key = load_api_key()

        if not key:
            notice = messages["key_settings_missing"]

        elif not source:
            notice = messages["source_settings_missing"]

        elif not target:
            notice = messages["target_settings_missing"]

        elif not limit:
            notice = messages["limit_settings_missing"]

        elif remaining_words() < 1:
            notice = "\n".join((
                messages["limit_reached"].format(
                    limit=limit,
                    **URLS,
                ),
                URLS["quotas_url"],
                URLS["billing_url"],
            ))

        else:
            return source, target, key

    except (OSError, UnicodeError):
        notice = messages["settings_file_error"]

    print("\n---")
    print(notice)

    return None