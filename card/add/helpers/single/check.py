from contextlib import closing
from sqlite3 import Error
from set.helpers.monthly_usage import remaining_words

from data.helpers.open_db import normalize_spelling, open_database
from set.helpers.api_key import load_api_key
from set.helpers.translation_settings import load_translation_settings
from set.helpers.google_guides import show_limit_notice, show_remaining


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
            messages["common_card_check_error"].format(
                word=spelling
            )
        )
        return None

    if exists:
        print(
            messages["common_duplicate"].format(
                word=spelling
            )
        )

    return exists


def check_translation_settings(messages) -> bool:
    """Check whether the translation settings are ready."""

    try:
        source, target, limit = load_translation_settings()

        if not load_api_key():
            notice = messages["settings_key_missing"]

        elif not source:
            notice = messages["settings_source_missing"]

        elif not target:
            notice = messages["settings_target_missing"]

        elif not limit:
            notice = messages["settings_limit_missing"]

        elif remaining_words() < 1:
            print("\n---")

            show_limit_notice(
                messages["settings_limit_reached"].format(
                    limit=limit
                )
            )

            return False

        else:
            return True

    except (OSError, ValueError):
        notice = messages["settings_file_error"]

    print("\n---")
    print(notice)

    return False


def single_limit_reached(messages):
    """Stop single-card translation when the monthly allowance runs out."""

    if remaining_words() > 0:
        return False

    show_remaining(0, messages)
    show_limit_notice(messages["common_limit_warning"])
    return True
