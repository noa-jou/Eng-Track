from ..helpers.batch.txt import (
    read_txt,
    review_word_list,
)

from ..helpers.batch.show import (
    show_inspection,
    show_preview,
    show_summary,
)

from ..helpers.batch.run import (
    prepare_batch,
    confirm_batch,
    run_batch,
)


def enter_batch(messages):
    """Create multiple flashcards from a TXT file."""

    # Prepare the translation settings.
    translator = prepare_batch(messages)

    if translator is None:
        return

    # Read and inspect the TXT file.
    report = read_txt(messages)

    if report is None:
        return

    # Display the inspection results.
    show_inspection(report, messages)

    if report.has_errors:
        return

    # Review the entries with warnings.
    entries = review_word_list(report, messages)

    if not entries:
        return

    # Preview the selected entries.
    show_preview(entries, translator, messages)

    # Check the allowance and select a difficulty level.
    level = confirm_batch(entries, messages)

    if level is None:
        return

    # Translate and save the flashcards.
    result = run_batch(entries, level, translator)

    # Display the final results.
    show_summary(result, level, messages)