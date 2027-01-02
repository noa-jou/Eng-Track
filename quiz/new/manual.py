from set.helpers.app_limits import MAX_QUIZ_SIZE
from set.helpers.search_pagination import pick_item, render_card
from set.helpers.app_prompts import read_text, ask_choice

from data.helpers.manage_cards import find_cards

import random
from ..helpers.session import run_quiz, show_selected


def run_manual(db, cards, messages):
    """Start a quiz with only the selected cards."""

    print(f"\n---\n{messages['menus_quiz_manual']}")
    print(messages["quiz_manual_help"].format(limit=MAX_QUIZ_SIZE))

    limit = min(MAX_QUIZ_SIZE, len(cards))

    chosen = pick_cards(db, limit, messages)

    if not chosen:
        return None

    ids = list(chosen)
    random.shuffle(ids)

    return run_quiz(
        messages,
        db,
        ids,
        mode="manual",
        full_selection=chosen if len(chosen) == limit else None,
    )


def pick_cards(db, limit, messages):
    """Keep the selection until the user finishes or cancels."""

    chosen = {}

    while True:
        print("\n---")

        print(messages["common_card_search"])
        print()
        query = read_text(messages["common_search_prompt"], messages)

        if query == "0":
            return None

        # Exclude cards already selected.
        rows = [
            row for row in find_cards(db, query)
            if row[0] not in chosen
        ]

        if not rows:
            print("----\n")
            print(messages["common_no_matching_cards"])
            continue

        # Browse matching cards.
        page = 1

        while rows:
            page, card = pick_item(
                rows, messages, render_card,
                title=messages["quiz_pick_number"],
                page=page,
                line="----",
                finish=messages["quiz_pick_finish"].format(
                    count=len(chosen)
                ) if chosen else None,
            )

            if card is None:
                break

            if card == "Y":
                return chosen

            # Add the card and remove it from these results.
            card_id, word, _ = card
            chosen[card_id] = word
            rows.remove(card)

            print("----\n")
            print(
                messages["quiz_pick_added"].format(
                    word=word,
                    n=len(chosen),
                )
            )

            # A full selection goes directly to confirmation.
            if len(chosen) == limit:
                return chosen

            prompt = messages["common_choose_option"]
            done = messages["quiz_pick_done"]

            back = (
                messages["common_back_results"]
                if rows
                else messages["common_last_page_back"]
            )

            print()
            print(
                done,
                messages["quiz_pick_list"],
                back,
                "",
                sep="\n",
            )

            action = ask_choice(
                prompt,
                ("Y", "L", "0", ""),
                messages,
            )

            # Show the selected words once.
            if action == "L":
                show_selected(messages, chosen)

                print(done, back, "", sep="\n")

                action = ask_choice(
                    prompt,
                    ("Y", "0", ""),
                    messages,
                )

            if action == "Y":
                return chosen

            if action == "":
                break