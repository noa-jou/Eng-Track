from set.helpers.app_limits import MAX_QUIZ_SIZE
from set.helpers.search_pagination import pick_item, render_card
from set.helpers.app_prompts import ask_choice

from data.helpers.find_cards import find_cards

import random
from .session import run_quiz


def run_manual(db, cards, messages):
    """Start a quiz with only the selected cards."""

    print(f"\n---\n{messages['menus_quiz_manual']}")
    print(messages["quiz_manual_help"].format(limit=MAX_QUIZ_SIZE))

    limit = min(MAX_QUIZ_SIZE, len(cards))

    while True:
        chosen = pick_cards(db, limit, messages)

        if not chosen:
            return None

        random.shuffle(chosen)

        quiz_id = run_quiz(messages, db, chosen)

        if quiz_id is not None:
            return quiz_id


def pick_cards(db, limit, messages):
    """Keep selected words in order and return their card IDs."""

    chosen = {}

    while True:
        print("\n---")

        print(messages["common_card_search"])
        print()
        query = input(messages["quiz_pick_search"]).strip()

        if query == "0":
            return None

        # Exclude cards already selected.
        rows = [
            row for row in find_cards(db, query)
            if row[0] not in chosen
        ]

        if not rows:
            print("----\n")
            print(messages["quiz_pick_no_match"])
            continue

        # Browse matching cards.
        _, card = pick_item(
            rows, messages, render_card,
            title=messages["quiz_pick_number"],
            line="----",
            finish=messages["quiz_pick_finish"].format(
                count=len(chosen)
            ) if chosen else None,
        )

        # Return to search without losing selected cards.
        if card is None:
            continue

        # Finish with the cards already selected.
        if card == "Y":
            return list(chosen)

        # Add the selected card.
        card_id, word, _ = card
        chosen[card_id] = word

        print("----\n")
        print(
            messages["quiz_pick_added"].format(
                word=word,
                n=len(chosen),
            )
        )

        if finish_selection(chosen, limit, messages):
            return list(chosen)


def finish_selection(chosen, limit, messages):
    """Finish the selection or return to a fresh search."""

    can_add = len(chosen) < limit

    prompt = messages[
        "quiz_pick_again" if can_add else "quiz_pick_last"
    ]

    choices = ("Y", "", "0") if can_add else ("Y", "0")

    while True:
        print()

        action = ask_choice(
            prompt,
            choices,
            messages,
        )

        if action == "Y":
            return True

        # Display all selected words in selection order.
        if action == "0":

            print("-----\n")

            print(
                messages["quiz_pick_selected"].format(
                    count=len(chosen)
                )
            )

            print()

            for number, word in enumerate(chosen.values(), 1):
                print(f"{number}. {word}")

        if can_add:
            return False