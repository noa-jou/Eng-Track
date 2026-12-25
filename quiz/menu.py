from set.helpers.limits import MAX_QUIZ_SIZE
from contextlib import closing

from data.helpers.open_db import open_database
from data.helpers.quiz_selection import quiz_candidates

from .manual import run_manual
from .priority import run_priority
from set.helpers.prompts import ask_choice
from .review import run_review


def open_quiz_menu(messages):
    """Choose a quiz mode and return home after a quiz."""

    modes = {
        "1": run_manual,
        "2": run_review,
        "3": run_priority,
    }

    with closing(open_database()) as db:
        cards = quiz_candidates(db)

        if not cards:
            print(messages["quiz_empty"])
            return

        while True:
            print(f"\n--\n{messages['menus_home_quiz']}\n")

            print(
                messages["quiz_word_count_info"].format(
                    total=len(cards), limit=MAX_QUIZ_SIZE
                )
            )

            print()
            print(f"1. {messages['menus_quiz_manual']}")
            print(f"2. {messages['menus_quiz_review']}")
            print(f"3. {messages['menus_quiz_priority']}")
            print(messages["common_back"])
            print()

            choice = ask_choice(
                messages["common_choose_option"],
                (*modes, "", "0"),
                messages,
            )

            if choice in ("", "0"):
                return

            if modes[choice](db, cards, messages) is not None:
                return