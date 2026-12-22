import random

from data.helpers.quiz_selection import search_quiz_cards
from set.helpers.prompts import ask_choice

from .session import run_quiz


PAGE_SIZE = 9


def run_manual(db, cards, messages):
    """Start a quiz with only the selected cards."""

    print(messages["quiz_manual_title"])

    limit = min(50, len(cards))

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

        query = input(messages["quiz_pick_search"]).strip()

        if query == "0":
            return None

        # Exclude cards already selected.
        rows = [
            row for row in search_quiz_cards(db, query)
            if row[0] not in chosen
        ]

        if not rows:
            print("----\n")
            print(messages["quiz_pick_no_match"])
            continue

        pages = (len(rows) + PAGE_SIZE - 1) // PAGE_SIZE
        page = 1

        while True:
            start = (page - 1) * PAGE_SIZE
            visible = rows[start:start + PAGE_SIZE]

            choice = ask_card(
                visible,
                page,
                pages,
                len(chosen),
                messages,
            )

            if choice == "0":
                break

            if choice == "Y":
                return list(chosen)

            if choice == "N":
                page += 1
                continue

            if choice == "U":
                page -= 1
                continue

            # Add the selected card.
            card_id, word, _ = visible[int(choice) - 1]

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

            break


def ask_card(visible, page, pages, count, messages):
    """Show one page and accept only the available options."""

    print("----\n")

    print(
        messages["quiz_pick_page"].format(
            page=page,
            pages=pages,
        )
    )

    print()

    choices = {"0"}

    # Display up to nine cards.
    for number, (_, word, level) in enumerate(visible, 1):

        print(f"{number}. {word} — {messages[f'quiz_level_{level}']}")

        choices.add(str(number))

    print()

    # Display available navigation options.
    if page < pages:
        print(messages["quiz_pick_next"])
        choices.add("N")

    if page > 1:
        print(messages["quiz_pick_previous"])
        choices.add("U")

    # Allow finishing without selecting another card.
    if count:
        print(
            messages["quiz_pick_finish"].format(
                count=count
            )
        )

        choices.add("Y")

    return ask_choice(
        messages["quiz_pick_number"],
        choices,
        messages,
    )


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