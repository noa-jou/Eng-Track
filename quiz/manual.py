import random

from data.helpers.quiz_selection import search_quiz_cards

from set.helpers.prompts import ask_choice
from .session import run_quiz


PAGE_SIZE = 9


def run_manual(db, cards, messages):
    """Start a quiz with only the selected words."""

    print(messages["quiz_manual_title"])

    while True:
        chosen = []

        if not pick_cards(
            db,
            min(50, len(cards)),
            messages,
            chosen,
        ):
            return None

        random.shuffle(chosen)

        quiz_id = run_quiz(messages, db, chosen)

        if quiz_id is not None:
            return quiz_id
        
        
def pick_cards(db, count, messages, chosen):
    while len(chosen) < count:
        print()
        query = input(messages["quiz_pick_search"]).strip()
        if query == "0":
            return False

        page = 0
        while True:
            selected_ids = set(chosen)
            rows = [
                row for row in search_quiz_cards(db, query)
                if row[0] not in selected_ids
            ]
            if not rows:
                print(messages["quiz_pick_no_match"])
                break

            pages = (len(rows) + PAGE_SIZE - 1) // PAGE_SIZE
            page = min(page, pages - 1)
            start = page * PAGE_SIZE
            visible = rows[start:start + PAGE_SIZE]

            print()
            print(messages["quiz_pick_page"].format(page=page + 1, pages=pages))
            for number, (_, word, level) in enumerate(visible, start=1):
                print(f"{number}. {word} — {messages[f'quiz_level_{level}']}")

            choices = {"0"}

            choices.update(
                str(n)
                for n in range(1, len(visible) + 1)
            )

            if page + 1 < pages:
                print(messages["quiz_pick_next"])
                choices.add("N")

            if page > 0:
                print(messages["quiz_pick_previous"])
                choices.add("U")

            if chosen:
                print(
                    messages["quiz_pick_finish"].format(
                        count=len(chosen)
                    )
                )
                choices.add("")

            choice = ask_choice(
                messages["quiz_pick_number"],
                choices,
                messages,
            )

            if choice == "":
                return True

            if choice == "0":
                break

            if choice == "N":
                page += 1
                continue

            if choice == "U":
                page -= 1
                continue

            card_id, word, _ = visible[int(choice) - 1]
            chosen.append(card_id)
            print(messages["quiz_pick_added"].format(
                word=word, n=len(chosen), total=count,
            ))
            if len(chosen) == count:
                return True

            action = ask_choice(
                messages["quiz_pick_again"], ("Y", "", "0"), messages,
            )
            if action == "":
                return True
            if action == "Y":
                break
            # 0 returns to these results. The card just picked stays selected.

    return True
