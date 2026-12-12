from contextlib import closing
from sqlite3 import Error

from data.open import normalize_spelling, open_database

from setting.helpers.dict import URLS

from setting.helpers.load import (
    load_api_key,
    load_translation_settings,
)

from setting.helpers.save import remaining_words


def card_exists(db, spelling):
    """Check whether a flashcard already exists."""

    return db.execute(
        """
        SELECT 1
        FROM cards
        WHERE spelling = ?
        """,
        (normalize_spelling(spelling),),
    ).fetchone() is not None


def check_card_exists(spelling):
    """Check one spelling using a short database connection."""

    with closing(open_database()) as db:
        return card_exists(db, spelling)


def card_duplicate(spelling, messages):
    """Check for duplicate flashcards and display a warning."""

    try:
        exists = check_card_exists(spelling)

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


def check_env_setting(messages) -> bool:
    """Check whether the translation settings are ready."""

    try:
        source, target, limit = load_translation_settings()

        if not load_api_key():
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
            return True

    except (OSError, UnicodeError):
        notice = messages["settings_file_error"]

    print("\n---")
    print(notice)

    return False