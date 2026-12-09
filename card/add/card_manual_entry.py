from card.add.card_helpers import CardCancelled, ask, card_exists, finish_card
from setting.settings import load_language, load_messages


def enter_card(db, messages=None):
    """Return the saved card ID, or None if the user cancels."""
    if messages is None:
        messages = load_messages(load_language())

    print(messages["manual_title"])
    print(messages["manual_cancel_help"])

    try:
        while True:
            print()
            spelling = ask(messages["manual_word"])

            if spelling in ("", "0"):
                return None

            if card_exists(db, spelling):
                print(messages["manual_duplicate"].format(word=spelling))
                continue

            print()
            clue = ask(messages["manual_clue"])
            while not clue:
                clue = ask(messages["manual_clue_required"])

            card_id = finish_card(db, spelling, clue, messages)
            if card_id is not None:
                return card_id

    except CardCancelled:
        return None