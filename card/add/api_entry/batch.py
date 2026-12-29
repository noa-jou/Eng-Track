from ..helpers.prepare_web import prepare_translation

from ..helpers.batch.txt import (
    read_txt,
    review_word_list,
)

from ..helpers.batch.show import (
    show_inspection,
    show_summary,
)

from ..helpers.batch.run import (
    confirm_batch,
    run_batch,
)


def enter_batch(messages):
    """Create multiple flashcards from a TXT file."""

    # Prepare the translator.
    translator = prepare_translation(
        messages,
        messages["batch_file_intro"],
    )

    if translator is None:
        return

    # Read and inspect the TXT file.
    report = read_txt(messages)

    if report is None:
        return

    # Display the complete inspection report.
    show_inspection(report, messages)

    # Choose which entries to translate.
    entries = review_word_list(report, messages)

    if not entries:
        return

    # Check the allowance and select a difficulty level.
    level = confirm_batch(entries, messages)

    if level is None:
        return

    # Translate and save the flashcards.
    result = run_batch(entries, level, translator)

    # Display the final results.
    show_summary(result, level, messages)