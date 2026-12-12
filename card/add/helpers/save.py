from contextlib import closing
from sqlite3 import Error, IntegrityError

from data.create_card import create_card
from data.open import DB_PATH, open_database

from .check import card_exists


class CardCancelled(Exception):
    """The user entered 0 / DB Error > leave the current card flow."""


def ask(prompt):
    """Read user input and handle cancellation."""

    value = input(prompt).strip()

    if value == "0":
        raise CardCancelled

    return value


def ask_level(prompt, retry_prompt):
    """Ask for a valid spelling difficulty level."""

    while True:
        value = ask(prompt)

        if value in ("1", "2", "3"):
            return int(value)

        prompt = retry_prompt


def finish_card(spelling, clue, messages, dash=3):
    """Collect the remaining details and save one flashcard."""

    print()
    print("-" * (dash + 1))

    note = ask(messages["manual_note"]) or None

    print()
    print("-" * (dash + 2))

    level = ask_level(
        messages["manual_level"],
        messages["manual_level_retry"],
    )

    print()
    print("-" * (dash + 3))

    print(
        messages["manual_related_help"].format(
            word=spelling
        )
    )

    print()

    related_words = []
    seen = set()

    while True:
        word = ask(messages["manual_related_word"])

        if not word:
            break

        normalized = word.casefold()

        if normalized == spelling.casefold():
            print(messages["manual_self_link"])
            continue

        if normalized in seen:
            continue

        seen.add(normalized)
        related_words.append(word)

    card_id = save_new_card(
        spelling,
        clue,
        level,
        note,
        related_words,
    )

    message_key = (
        "manual_duplicate"
        if card_id is None
        else "manual_saved"
    )

    print()
    print("-" * (dash + 4))

    try:
        card_id = save_new_card(
            spelling,
            clue,
            level,
            note,
            related_words,
        )

    except (Error, OSError, ValueError):
        print(
            messages["manual_unsaved"].format(
                word=spelling
            )
        )

        raise CardCancelled from None

    message_key = (
        "manual_duplicate"
        if card_id is None
        else "manual_saved"
    )

    print(
        messages[message_key].format(
            word=spelling
        )
    )

    return card_id


def save_new_card(
    spelling,
    clue,
    level,
    note=None,
    related_words=(),
    *,
    db=None,
):
    """Save a flashcard using a new or existing connection."""

    if db is None:
        with closing(open_database(DB_PATH)) as connection:
            return save_new_card(
                spelling,
                clue,
                level,
                note,
                related_words,
                db=connection,
            )

    try:
        return create_card(
            db,
            spelling,
            clue,
            level,
            post_answer_hint=note,
            related_words=related_words,
        )

    except IntegrityError:
        if card_exists(db, spelling):
            return None

        raise