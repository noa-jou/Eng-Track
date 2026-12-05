import json
from pathlib import Path

from data.quiz_history import (
    load_quiz_cards,
    quiz_related_words,
    quiz_results,
    record_answer,
    start_quiz,
    update_card_level,
)
from setting.settings import load_language


def load_session_messages():
    language = load_language()
    folder = {"en": "en", "zh-TW": "zh"}[language]
    project = Path(__file__).resolve().parents[1]
    path = project / "setting" / "lang" / folder / "quiz.json"

    with path.open(encoding="utf-8") as file:
        return json.load(file)


def ask_question(db, quiz_id, card, messages):
    """Return False if the user chooses to leave the quiz."""
    card_id, spelling, clue, note, level = card

    if clue:
        print(clue)

    answer = input(messages["quiz_spelling_prompt"]).strip()
    if answer == "0":
        return False

    correct = answer.casefold() == spelling.casefold()
    record_answer(db, quiz_id, spelling, correct=correct)

    if correct:
        print(messages["quiz_answer_correct"])
    else:
        print(messages["quiz_answer_incorrect"].format(word=spelling))

    if note:
        print(messages["quiz_answer_note"].format(note=note))

    related = quiz_related_words(db, card_id)
    if related:
        print(messages["quiz_related_words"].format(words=", ".join(related)))

    print()
    print(messages["quiz_current_level"].format(
        label=messages[f"quiz_level_{level}"],
    ))
    print(messages["quiz_level_choices"])

    while True:
        choice = input(messages["quiz_change_level_prompt"]).strip()
        if choice == "":
            return True
        if choice == "0":
            return False
        if choice in ("1", "2", "3"):
            update_card_level(db, card_id, int(choice))
            return True
        print(messages["quiz_change_level_invalid"])


def show_results(results, messages):
    complete = all(result is not None for _, result in results)

    print()
    print(messages["quiz_complete" if complete else "quiz_stopped"])

    for value, key in (
        (1, "quiz_results_correct"),
        (0, "quiz_results_incorrect"),
        (None, "quiz_results_unanswered"),
    ):
        words = [word for word, result in results if result == value]
        if words:
            print(messages[key].format(words=", ".join(words)))


def run_quiz(db, card_ids, source_quiz_id=None):
    """Run a new attempt. Return None if the user leaves at the preview."""
    card_ids = list(card_ids)
    if not 1 <= len(card_ids) <= 50 or len(set(card_ids)) != len(card_ids):
        raise ValueError("Select between 1 and 50 different cards.")

    messages = load_session_messages()
    cards = load_quiz_cards(db, card_ids)

    print()
    print(messages["quiz_preview_title"])
    for _, spelling, _, _, _ in cards:
        print(f"  {spelling}")

    print()
    while True:
        choice = input(messages["quiz_start_prompt"]).strip()
        if choice == "0":
            return None
        if choice == "":
            break
        print(messages["quiz_start_invalid"])

    quiz_id = start_quiz(db, card_ids, source_quiz_id=source_quiz_id)
    print("\033[2J\033[3J\033[H", end="", flush=True)
    print(messages["quiz_leave_info"])

    try:
        for number, card in enumerate(cards, start=1):
            print()
            print(messages["quiz_question_number"].format(
                number=number, total=len(cards),
            ))
            if not ask_question(db, quiz_id, card, messages):
                break
    except (KeyboardInterrupt, EOFError):
        print()

    show_results(quiz_results(db, quiz_id), messages)
    return quiz_id