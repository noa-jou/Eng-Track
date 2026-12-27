from data.helpers.find_cards import get_related_words
from data.helpers.find_quizzes import quiz_references
from data.helpers.open_db import normalize_spelling
from set.helpers.app_limits import MAX_QUIZ_SIZE
from data.helpers.quiz_history import (
    load_quiz_cards,
    quiz_results,
    record_answer,
    start_quiz,
    update_card_level,
)
from set.helpers.app_prompts import read_text, ask_choice


def ask_question(db, quiz_id, card, messages):
    """Return False if the user chooses to leave the quiz."""
    card_id, spelling, clue, note, level = card


    if clue:
        print(clue)

    answer = read_text(messages["quiz_spelling_prompt"], messages)
    if answer == "0":
        return False

    correct = normalize_spelling(answer).casefold() == normalize_spelling(spelling).casefold()
    record_answer(db, quiz_id, spelling, correct=correct)

    print()
    if correct:
        print(messages["quiz_answer_correct"])
    else:
        print(messages["quiz_answer_incorrect"].format(word=spelling))

    if note:
        print(messages["quiz_answer_note"].format(note=note))

    related = get_related_words(db, card_id)
    if related:
        print(messages["quiz_related_words"].format(words=", ".join(related)))

    print()
    print(messages["quiz_current_level"].format(
        label=messages[f"quiz_level_{level}"],
    ))
    print(messages["quiz_level_choices"])

    choice = ask_choice(
        messages["quiz_change_level_prompt"],
        ("1", "2", "3", "0", ""),
        messages,
    )

    if choice == "0":
        return False

    if choice:
        update_card_level(db, card_id, int(choice))

    return True
   

def show_references(codes, messages):
    """Show the current quiz ID and the original ID for retries."""

    if len(codes) == 1:
        print(messages["quiz_record"].format(code=codes[0]))
        return

    print(messages["quiz_retry_record"].format(code=codes[0]))
    print(messages["quiz_original"].format(code=codes[1]))


def show_answer_groups(rows, messages, *, empty=None):
    """Group words by result. Retry also displays empty groups."""

    for value, key in (
        (1, "common_correct"),
        (0, "common_incorrect"),
        (None, "common_unanswered"),
    ):
        words = [word for word, result, *_ in rows if result == value]
        if words or empty is not None:
            print(messages[key].format(words=", ".join(words) or empty))


def show_results(results, messages, codes):
    """Display the quiz results and searchable quiz IDs."""
    complete = all(result is not None for _, result in results)

    print()
    print(messages["quiz_complete" if complete else "quiz_stopped"])

    show_answer_groups(results, messages)

    print()
    show_references(codes, messages)
    print(messages["quiz_find_again"])


def run_quiz(
    messages,
    db,
    card_ids,
    source_quiz_id=None,
    *,
    preview=True,
    start_prompt=None,
):
    """Run a quiz and return its ID, or None if cancelled."""

    card_ids = list(card_ids)

    if (
        not 1 <= len(card_ids) <= MAX_QUIZ_SIZE
        or len(set(card_ids)) != len(card_ids)
    ):
        raise ValueError(
            f"Select between 1 and {MAX_QUIZ_SIZE} different cards."
        )

    cards = load_quiz_cards(db, card_ids)

    # Automatic review hides the answers by default.
    if not preview:
        print(
            messages["quiz_ready"].format(
                count=len(cards)
            )
        )

        choice = ask_choice(
            messages["quiz_view"],
            ("V", "0", ""),
            messages,
        )

        if choice == "0":
            return None

        preview = choice == "V"

    # Preview the selected words.
    if preview:
        print(messages["quiz_preview_title"])
        print()

        for n, card in enumerate(cards, 1):
            print(f"{n:>2}. {card[1]}")

        print()
        choice = ask_choice(
            start_prompt or messages["quiz_start_prompt"],
            ("0", ""),
            messages,
        )

        if choice == "0":
            return None
       
    # Create the quiz only after confirmation.
    quiz_id = start_quiz(
        db,
        card_ids,
        source_quiz_id=source_quiz_id,
    )

    print("\033[2J\033[3J\033[H", end="", flush=True)
    codes = quiz_references(db, quiz_id)

    show_references(codes, messages)
    print()
    print(messages["quiz_leave_info"])

    try:
        for number, card in enumerate(cards, start=1):
            print()

            print(
                messages["quiz_question_number"].format(
                    number=number,
                    total=len(cards),
                )
            )

            if not ask_question(
                db, quiz_id, card, messages
            ):
                break

    except (KeyboardInterrupt, EOFError):
        print()

    show_results(
        quiz_results(db, quiz_id),
        messages,
        codes,
    )

    return quiz_id