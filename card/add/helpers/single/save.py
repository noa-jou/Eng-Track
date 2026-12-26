from data.helpers.hints import join_hints
from contextlib import closing
from sqlite3 import Error, IntegrityError

from data.helpers.create_card import create_card
from data.helpers.open_db import normalize_spelling, open_database
from set.helpers.app_prompts import read_text, ask_choice
from .check import card_exists


class CardCancelled(Exception):
    """Stop the current card creation flow."""


def ask(prompt, messages):
    """Read user input and handle cancellation."""

    value = read_text(prompt, messages)

    if value == "0":
        raise CardCancelled

    return value


def ask_hint(prompt, messages, suggestion=None):
    """Remove just one outer pair of user-entered double quotes."""

    while True:

        text = ask(prompt, messages)

        # A leading + adds another meaning to a translation.
        append = (
            suggestion is not None
            and text.startswith("+")
        )

        if append:
            text = text[1:].strip()

        # Remove only the outer quotation marks.
        if len(text) >= 2 and text[0] == text[-1] == '"':

            text = text[1:-1]

            if not text.strip():
                print(messages["common_hint_empty"])
                continue

            print(messages["common_hint_unquoted"])

        if append:
            return join_hints(suggestion, text)

        return join_hints(text or suggestion)


def ask_level(prompt, messages, allow_empty=False):
    """Choose a difficulty level. Only batches allow Enter to cancel."""

    choices = ["1", "2", "3", "0"]

    if allow_empty:
        choices.append("")

    value = ask_choice(prompt, choices, messages)

    if value in ("0", ""):
        raise CardCancelled

    return int(value)


def finish_card(spelling, clue, messages, dash=3):
    """Collect the remaining details and save one flashcard."""

    spelling = normalize_spelling(spelling)

    # Collect an optional post-answer note.
    print()
    print("-" * (dash + 1))

    note = ask_hint(messages["common_note"], messages)

    # Select the spelling difficulty.
    print()
    print("-" * (dash + 2))

    level = ask_level(
        messages["common_level"],
        messages,
    )

    # Collect related words.
    print()
    print("-" * (dash + 3))

    print(
        messages["common_related_help"].format(
            word=spelling
        )
    )

    print()

    related_words = []

    while True:
        word = ask(messages["common_related_word"], messages)

        if not word:
            break

        if normalize_spelling(word) == spelling:
            print(messages["common_self_link"])
            continue

        related_words.append(word)

    # Save the completed flashcard.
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
            messages["common_unsaved"].format(
                word=spelling
            )
        )

        raise CardCancelled from None

    message_key = (
        "common_duplicate"
        if card_id is None
        else "common_saved"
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
    ):
    """Save one flashcard using a short database connection."""

    with closing(open_database()) as db:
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