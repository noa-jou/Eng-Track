from .helpers.card_form import CardCancelled, ask_hint, ask_spelling, finish_card


def enter_card(messages):
    """Create flashcards manually, one at a time."""

    try:
        while True:
            print("\n---")
            print(messages["menus_add_manual"])
            print(messages["common_cancel_help"])
            print()

            spelling = ask_spelling(messages["manual_word"], messages)

            if spelling is None:
                continue

            print()

            clue = ask_hint(messages["common_clue_prompt"], messages)

            while not clue:
                clue = ask_hint(messages["manual_clue_required"], messages)

            finish_card(
                spelling,
                clue,
                messages,
            )

    except CardCancelled:
        return