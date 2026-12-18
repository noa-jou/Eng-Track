from settings.helpers.load import load_limit
from settings.helpers.save import remaining_words


def show_settings(translator, remain, messages):
    """Display the current batch translation settings."""

    print("\n---")
    print(messages["batch_file_intro"])
    print()

    print(
        messages["single_direction"].format(
            source=translator.source,
            target=translator.target,
        )
    )

    show_remaining(remain, messages)


def show_remaining(remain, messages):
    """Display the remaining monthly translation allowance."""

    print(
        messages["batch_remaining"].format(
            count=remain
        )
    )


def show_entries(title, entries):
    """Display entries with their original line numbers."""

    if not entries:
        return

    print(f"\n{title}")

    for entry in entries:
        print(f"  {entry.line:>4}  {entry.text!r}")


def show_inspection(report, messages):
    """Display the TXT file inspection results."""

    # Show skipped blank lines.
    if report.blank_lines:

        lines = ", ".join(
            str(number)
            for number in report.blank_lines
        )

        print(
            messages["txt_blank_lines"].format(
                count=len(report.blank_lines),
                lines=lines,
            )
        )

    # Show repeated entries.
    if report.repeated:

        print(f"\n{messages['txt_repeated']}")

        for group in report.repeated:

            for entry in group:
                print(f"  {entry.line:>4}  {entry.text!r}")

            print()

    # Show blocking errors.
    show_entries(
        messages["txt_too_long"],
        report.too_long,
    )

    show_entries(
        messages["txt_controls"],
        report.controls,
    )

    if report.has_errors:
        print(messages["txt_fix_errors"])
        return

    # Show warning entries.
    show_entries(
        messages["txt_punctuation"],
        report.punctuation,
    )

    show_entries(
        messages["txt_no_letters"],
        report.no_letters,
    )

    show_entries(
        messages["txt_spaces"],
        report.spaces,
    )

    # Show existing flashcards.
    show_entries(
        messages["txt_existing"],
        report.existing,
    )

    if not report.candidates:
        print(messages["txt_no_new"])


def show_preview(entries, translator, messages):
    """Display the selected entries before translation."""

    print("\n----")

    print(
        messages["batch_preview"].format(
            count=len(entries),
            source=translator.source,
            target=translator.target,
        )
    )

    print()

    for number, entry in enumerate(entries, start=1):
        print(
            messages["batch_preview_item"].format(
                number=number,
                text=entry.text,
                line=entry.line,
            )
        )


def show_progress(number, total, entry):
    """Display the current batch progress."""

    print(
        f"[{number}/{total}] {entry.text}",
        flush=True,
    )


def show_reason(result, messages):
    """Display the reason for stopping the batch."""

    if result.reason == "batch_limit":
        load_limit(messages["batch_limit"])

    elif result.reason == "single_http_error":
        print(
            messages["single_http_error"].format(
                code=result.http_code
            )
        )

    elif result.reason:
        print(messages[result.reason])


def show_summary(result, level, messages):
    """Display the final batch results."""

    print("\n---")

    show_reason(result, messages)

    print()

    print(
        messages["batch_summary"].format(
            count=result.created,
            level=level,
        )
    )
    
    # Display the remaining translation allowance.
    if result.reason not in (
        "batch_usage_error",
        "settings_file_error",
    ):
        try:
            remain = remaining_words()

        except (OSError, ValueError):
            print(messages["settings_file_error"])

        else:
            show_remaining(remain, messages)

    # Display entries requiring attention.
    show_entries(
        messages["batch_failed"],
        result.failed,
    )

    show_entries(
        messages["batch_skipped"],
        result.skipped,
    )

    show_entries(
        messages["batch_unsaved"],
        result.unsaved,
    )

    show_entries(
        messages["batch_unsent"],
        result.unsent,
    )