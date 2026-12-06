import json
from contextlib import closing
from pathlib import Path

from data.find_quizzes import find_quizzes, get_quiz_items
from data.open import DB_PATH, open_database
from quiz.session import run_quiz
from setting.settings import load_language


PAGE_SIZE = 9


def open_retry_quiz(messages):
    """Open the retry screen from the home menu."""
    if "retry_scope_title" not in messages:
        folder = {"en": "en", "zh-TW": "zh"}[load_language()]
        root = Path(__file__).resolve().parents[1]
        path = root / "setting" / "lang" / folder / "retry.json"
        with path.open(encoding="utf-8") as file:
            messages = {**messages, **json.load(file)}

    with closing(open_database(DB_PATH)) as db:
        while True:
            print("\n--")
            print(messages["retry_search_title"])
            search = input(messages["retry_search_prompt"]).strip()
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


def ask_choice(messages, prompt_key, valid_choices):
    """Keep the user at the same prompt after an invalid choice."""
    while True:
        choice = input(messages[prompt_key]).strip().upper()
        if choice in valid_choices:
            return choice
        print("\n" + messages["retry_invalid_choice"])


def browse_results(db, quizzes, messages):
    """Return True after a retry, or False to search again."""
    page = 0
    page_count = (len(quizzes) + PAGE_SIZE - 1) // PAGE_SIZE

    while True:
        start = page * PAGE_SIZE
        visible = quizzes[start:start + PAGE_SIZE]

        print("\n---")
        print(messages["retry_results_title"])
        print(messages["retry_page"].format(page=page + 1, pages=page_count))

        choices = {"0"}
        for number, quiz in enumerate(visible, start=1):
            choices.add(str(number))
            print(messages["retry_result_item"].format(
                number=number,
                code=quiz.quiz_code,
                answered=quiz.answered,
                total=quiz.total,
                correct=quiz.correct,
            ))

        commands = []
        if page > 0:
            choices.add("U")
            commands.append(messages["retry_previous_page"])
        if page + 1 < page_count:
            choices.add("N")
            commands.append(messages["retry_next_page"])
        commands.append(messages["retry_back_to_search"])
        print(" | ".join(commands))

        choice = ask_choice(messages, "retry_pick_prompt", choices)
        if choice == "0":
            return False
        if choice == "N":
            page += 1
        elif choice == "U":
            page -= 1
        elif review_quiz(db, visible[int(choice) - 1], messages):
            return True


def review_quiz(db, quiz, messages):
    """Show the original results before offering any retry options."""
    while True:
        items = get_quiz_items(db, quiz.quiz_id)

        print("\n----")
        print(messages["retry_review_title"].format(code=quiz.quiz_code))

        for result, key in (
            (1, "retry_correct"),
            (0, "retry_incorrect"),
            (None, "retry_unanswered"),
        ):
            words = [word for word, saved_result, _ in items if saved_result == result]
            print(messages[key].format(words=", ".join(words) or messages["retry_none"]))

        if any(card_id is None for _, _, card_id in items):
            print(messages["retry_deleted_note"])

        print()
        choice = ask_choice(messages, "retry_confirm_prompt", {"", "0"})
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

        choice = ask_choice(messages, "retry_pick_prompt", {"0", *available})
        if choice == "0":
            return False

        retry_id = run_quiz(
            db,
            available[choice],
            source_quiz_id=quiz.quiz_id,
        )
        if retry_id is not None:
            return True