from set.helpers.search_pagination import pick_item
from contextlib import closing
from data.helpers.open_db import open_database
from .helpers.session import run_quiz, show_answer_groups
from set.helpers.app_prompts import read_text, ask_choice
from data.helpers.find_quizzes import (
    find_quizzes,
    get_quiz_items,
    has_quizzes,
)


def open_retry_menu(messages):
    """Open the retry screen from the home menu."""

    with closing(open_database()) as db:

        # Return home if there are no quizzes to retry.
        if not has_quizzes(db):
            print(messages["retry_no_history"])
            return

        while True:
            print("\n--")
            print(messages["retry_search_title"])
            print()
            print(messages["retry_search_help"])
            print()

            search = read_text(
                messages["common_search_prompt"], messages
            )

            if search == "0":
                return

            try:
                quizzes = find_quizzes(db, search)

            except ValueError:
                print("\n" + messages["retry_invalid_search"])
                continue

            if not quizzes:
                print("\n" + messages["retry_no_matches"])
                continue

            if browse_results(db, quizzes, messages):
                return
            

def browse_results(db, quizzes, messages):
    """Keep the current page when returning from quiz review."""
    def render(number, quiz):
        return messages["retry_result_item"].format(
            number=number, code=quiz.quiz_code, answered=quiz.answered,
            total=quiz.total, correct=quiz.correct,
        )

    page = 1
    while True:
        page, quiz = pick_item(
            quizzes, messages, render,
            title=messages["retry_results_title"], page=page,
        )
        if quiz is None:
            return False
        action = review_quiz(db, quiz, messages)

        if action == "results":
            continue

        return action == "started"


def review_quiz(db, quiz, messages):
    """Review a quiz and choose where to go next."""

    while True:
        items = get_quiz_items(db, quiz.quiz_id)

        print("\n----")
        print(messages["retry_review_title"].format(
            code=quiz.quiz_code
        ))
        print()

        show_answer_groups(
            items,
            messages,
            empty=messages["common_none"],
        )

        print()

        choice = ask_choice(
            messages["retry_confirm_prompt"],
            ("Y", "0", ""),
            messages,
        )

        if choice == "0":
            return "results"

        if choice == "":
            return "search"

        action = choose_retry_scope(db, quiz, items, messages)

        if action != "review":
            return action


def choose_retry_scope(db, quiz, items, messages):
    """Choose a retry scope or return to the record, results or search."""
    outcomes = {result for _, result, _ in items}
    if len(outcomes) == 1:
        ids = [card_id for _, _, card_id in items]
        retry_id = run_quiz(messages, db, ids, mode="retry")
        return "started" if retry_id is not None else "review"

    scopes = (
        ("1", "retry_all", {1, 0, None}),
        ("2", "retry_missed_or_unanswered", {0, None}),
        ("3", "retry_unanswered_only", {None}),
        ("4", "retry_missed_only", {0}),
    )

    while True:
        print("\n-----")
        print(messages["retry_scope_title"].format(code=quiz.quiz_code))
        print()

        available = {}
        for number, key, results in scopes:
            # The combined group is unique only with all three outcomes.
            if number == "2" and len(outcomes) < 3:
                continue
            card_ids = [
                card_id for _, result, card_id in items
                if result in results
            ]
            if card_ids:
                available[number] = card_ids
                print(messages["retry_scope_item"].format(
                    number=number, label=messages[key], count=len(card_ids),
                ))

        print()
        print(messages["common_back_results"])
        print()

        choice = ask_choice(
            messages["common_choose_option"],
            (*available, "0", ""),
            messages,
        )

        if choice == "0":
            return "results"

        if choice == "":
            return "search"

        retry_id = run_quiz(
            messages, db, available[choice], mode="retry"
        )

        if retry_id is not None:
            return "started"