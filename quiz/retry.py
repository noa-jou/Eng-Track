from set.helpers.search_pagination import pick_item
from contextlib import closing
from data.helpers.find_quizzes import find_quizzes, get_quiz_items
from data.helpers.open_db import open_database
from quiz.session import run_quiz
from set.helpers.app_prompts import read_text, ask_choice


def open_retry_menu(messages):
    """Open the retry screen from the home menu."""

    with closing(open_database()) as db:
        while True:
            print("\n--")
            print(messages["retry_search_title"])
            print()
            search = read_text(messages["retry_search_prompt"], messages)
            if search == "0":
                return

            try:
                quizzes = find_quizzes(db, search)
            except ValueError:
                print("\n" + messages["retry_invalid_search"])
                continue

            if not quizzes:
                if not search:
                    print("\n" + messages["retry_no_history"])
                    return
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
        if review_quiz(db, quiz, messages):
            return True


def review_quiz(db, quiz, messages):
    """Show the original results before offering any retry options."""
    while True:
        items = get_quiz_items(db, quiz.quiz_id)

        print("\n----")
        print(messages["retry_review_title"].format(code=quiz.quiz_code))
        print()

        for result, key in (
            (1, "common_correct"),
            (0, "common_incorrect"),
            (None, "common_unanswered"),
        ):
            words = [word for word, saved_result, _ in items if saved_result == result]
            print(messages[key].format(words=", ".join(words) or messages["retry_none"]))

        if any(card_id is None for _, _, card_id in items):
            print(messages["retry_deleted_note"])

        print()
        choice = ask_choice(
            messages["retry_confirm_prompt"],
            {"", "0"},
            messages,
        )
        if choice == "0":
            return False

        if choose_retry_scope(db, quiz, items, messages):
            return True


def choose_retry_scope(db, quiz, items, messages):
    """Return True after starting a retry, or False to review the original."""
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
            card_ids = [
                card_id for _, result, card_id in items
                if card_id is not None and result in results
            ]
            if card_ids:
                available[number] = card_ids
                print(messages["retry_scope_item"].format(
                    number=number, label=messages[key], count=len(card_ids),
                ))

        if not available:
            print(messages["retry_no_cards"])
        print(messages["retry_back_to_review"])

        print()
        choice = ask_choice(
            messages["common_choose_option"],
            {"0", *available},
            messages,
        )
        if choice == "0":
            return False

        retry_id = run_quiz(
            messages,
            db,
            available[choice],
            source_quiz_id=quiz.quiz_id,
        )
        if retry_id is not None:
            return True