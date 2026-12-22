from data.helpers.quiz_history import (
    load_quiz_cards,
    quiz_related_words,
    quiz_results,
    record_answer,
    start_quiz,
    update_card_level,
)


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


def run_quiz(
    messages,
    db,
    card_ids,
    source_quiz_id=None,
    *,
    preview=True,
):
    """Run a quiz and return its ID, or None if cancelled."""

    card_ids = list(card_ids)

    if (
        not 1 <= len(card_ids) <= 50
        or len(set(card_ids)) != len(card_ids)
    ):
        raise ValueError(
            "Select between 1 and 50 different cards."
        )

    cards = load_quiz_cards(db, card_ids)

    # Automatic review hides the answers by default.
    if not preview:
        print(
            messages["quiz_ready"].format(
                count=len(cards)
            )
        )

        while True:
            choice = input(
                messages["quiz_view"]
            ).strip().upper()

            if choice == "0":
                return None

            if choice in ("", "V"):
                preview = choice == "V"
                break

            print(messages["quiz_input_invalid"])

    # Preview the selected words.
    if preview:
        print(messages["quiz_preview_title"])

        for n, card in enumerate(cards, 1):
            print(f"{n:>2}. {card[1]}")

        while True:
            choice = input(
                messages["quiz_start_prompt"]
            ).strip()

            if choice == "0":
                return None

            if choice == "":
                break

            print(messages["quiz_start_invalid"])

    # Create the quiz only after confirmation.
    quiz_id = start_quiz(
        db,
        card_ids,
        source_quiz_id=source_quiz_id,
    )

    print("\033[2J\033[3J\033[H", end="", flush=True)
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
    )

    return quiz_id