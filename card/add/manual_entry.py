from .helpers.check import card_duplicate
from .helpers.save import CardCancelled, ask, finish_card

from setting.helpers.load import load_language, load_messages


def enter_card(messages=None):
    """Create flashcards manually, one at a time."""

    if messages is None:
        messages = load_messages(load_language())

    try:
        while True:
            print("\n---")
            print(messages["manual_title"])
            print(messages["manual_cancel_help"])
            print()

            spelling = ask(messages["manual_word"])

            if not spelling:
                return

            duplicate = card_duplicate(spelling, messages)

            if duplicate is None: # DB Error
                return

            if duplicate:
                continue

            print()

            clue = ask(messages["manual_clue"])

            while not clue:
                clue = ask(messages["manual_clue_required"])

            finish_card(
                spelling,
                clue,
                messages,
            )

    except CardCancelled:
        return