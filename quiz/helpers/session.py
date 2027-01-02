from data.helpers.find_quizzes import get_quiz_items
from data.helpers.manage_cards import get_related_words
from data.helpers.open_db import normalize_spelling
from set.helpers.app_limits import MAX_QUIZ_SIZE
from data.helpers.quiz_history import (
    load_quiz_cards,
    record_answer,
    start_quiz,
    update_card_level,
)
from set.helpers.app_prompts import read_text, ask_choice


def ask_question(db, quiz_id, card, messages, *, last=False):
    """Return False if the user chooses to leave the quiz."""
    card_id, spelling, clue, note, level = card


    if clue:
        print(clue)

    answer = read_text(messages["quiz_spelling_prompt"], messages)
    if answer == "0":
        return False

    correct = normalize_spelling(answer).casefold() == normalize_spelling(spelling).casefold()
    record_answer(db, quiz_id, card_id, correct=correct)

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
    print(messages["quiz_level_last" if last else "quiz_level_back"])

    print()

    choice = ask_choice(
        messages["common_choose_option"],
        ("1", "2", "3", "0", ""),
        messages,
    )

    if choice == "0":
        return last

    if choice:
        update_card_level(db, card_id, int(choice))

    return True
   

def show_answer_groups(rows, messages, *, empty=None):
    """Group words by result. Retry also displays empty groups."""

    for value, key in (
        (1, "common_correct"),
        (0, "common_incorrect"),
        (None, "common_unanswered"),
    ):
        words = [word for word, result, _ in rows if result == value]
        if words or empty is not None:
            print(messages[key].format(words=", ".join(words) or empty))


def show_results(results, messages, code):
    """Display the quiz results and the current quiz ID."""
    complete = all(result is not None for _, result, _ in results)

    print()
    print(messages["quiz_complete" if complete else "quiz_stopped"])

    show_answer_groups(results, messages)

    print()
    print(messages["quiz_record"].format(code=code))
    print(messages["quiz_find_again"])


def show_selected(messages, chosen):
    """List the words in selection order."""

    print("\n-----\n")
    print(messages["quiz_pick_selected"].format(count=len(chosen)))
    print()

    for i, word in enumerate(chosen.values(), 1):
        print(f"{i}. {word}")

    print()


def confirm_start(messages, cards, mode, full_selection):
    """Require Y before recording any quiz."""

    prompt = messages["common_choose_option"]
    cancel = messages["common_cancel_back"]
    start = messages["common_start_quiz"]

    if mode == "manual":
        cancel = messages["quiz_discard"]

    elif mode == "retry":
        cancel = messages["retry_cancel"]

    # No more cards can be added.
    if full_selection is not None:
        print()

        print(
            start,
            messages["quiz_pick_list"],
            cancel,
            "",
            sep="\n",
        )

        action = ask_choice(
            prompt,
            ("Y", "L", "0"),
            messages,
        )

        if action != "L":
            return action == "Y"

        show_selected(messages, full_selection)

        if len(full_selection) == MAX_QUIZ_SIZE:
            print(
                messages["quiz_pick_full"].format(
                    limit=MAX_QUIZ_SIZE
                )
            )
        else:
            print(messages["quiz_pick_all"])

        print()

    else:
        # Automatic review hides the words by default.
        if mode == "review":
            print(
                messages["quiz_ready"].format(
                    count=len(cards)
                )
            )

            print(
                messages["quiz_view"],
                start,
                cancel,
                "",
                sep="\n",
            )

            action = ask_choice(
                prompt,
                ("V", "Y", "0"),
                messages,
            )

            if action != "V":
                return action == "Y"

        # Preview the selected words.
        print(messages["quiz_preview_title"])
        print()

        for i, card in enumerate(cards, 1):
            print(f"{i:>2}. {card[1]}")

        print()

    # Final confirmation never accepts Enter.
    print(start, cancel, "", sep="\n")

    return ask_choice(
        prompt,
        ("Y", "0"),
        messages,
    ) == "Y"


def run_quiz(messages, db, card_ids, *, mode="priority", full_selection=None):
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

    if not confirm_start(messages, cards, mode, full_selection):
        return None

    # Create the quiz only after confirmation.
    quiz_id, code = start_quiz(db, card_ids)

    print("\033[2J\033[3J\033[H", end="", flush=True)

    print(messages["quiz_record"].format(code=code))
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
                db, quiz_id, card, messages, last=(number == len(cards))
            ):
                break

    except (KeyboardInterrupt, EOFError):
        print()

    # Results use case-sensitive order. Retry keeps the database's NOCASE order.
    items = get_quiz_items(db, quiz_id)
    show_results(sorted(items), messages, code)

    return quiz_id