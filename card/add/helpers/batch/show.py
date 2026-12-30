from set.helpers.app_limits import MAX_WORD_LENGTH
from set.helpers.google_display import show_limit_notice, show_remaining
from set.helpers.monthly_usage import remaining_words


def show_batch_limit(messages):
    """Explain why the batch exceeds the remaining allowance."""

    print(messages["batch_limit"])
    show_limit_notice(messages["common_limit_warning"])


def show_entries(title, entries):
    """Display entries with their original line numbers."""

    if not entries:
        return

    print(f"\n{title}")

    for entry in entries:
        print(f"  {entry.line:>4}  {entry.text!r}")


def show_inspection(report, messages):
    """Display the complete TXT inspection report."""

    print("\n-----")

    # Display the total number of lines.
    print(
        messages["batch_total"].format(
            count=report.total
        )
    )

    # Display blank lines.
    print(
        messages["batch_blank_lines"].format(
            count=len(report.blank_lines)
        )
    )

    if report.blank_lines:
        print(
            "  " + ", ".join(
                str(number)
                for number in report.blank_lines
            )
        )

    # Display each entry under its category.
    for key, entries in (
        ("batch_invalid", report.invalid),
        ("batch_repeated", report.repeated),
        ("batch_existing", report.existing),
        ("batch_clean", report.clean),
        ("batch_warnings", report.warnings),
    ):

        print(messages[key].format(count=len(entries)))

        for entry in entries:

            reasons = report.reasons.get(
                entry.line,
                [],
            )

            detail = " / ".join(
                messages[reason].format(limit=MAX_WORD_LENGTH)
                for reason in reasons
            )

            # Show the original occurrence of a repeated entry.
            if key == "batch_repeated":
                detail = messages["batch_first"].format(
                    line=report.first_lines[entry.text]
                )

            print(
                f"  {entry.line:>4}  "
                f"{entry.text!r}  {detail}".rstrip()
            )

    # Explain which entries will be skipped.
    print("\n------")
    print(messages["batch_skip"])


def show_progress(number, total, entry):
    """Display the current batch progress."""

    print(
        f"[{number}/{total}] {entry.text}",
        flush=True,
    )


def show_reason(result, messages):
    """Display the reason for stopping the batch."""

    if result.reason == "batch_limit":
        show_batch_limit(messages)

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
        "common_settings_error",
    ):
        try:
            remain = remaining_words()

        except (OSError, ValueError):
            print(messages["common_settings_error"])

        else:
            show_remaining(remain, messages)

    if result.rejected:
        reasons = {
            "common_quotes": "batch_bad_quotes",
            "common_slashes": "batch_bad_slashes",
            "common_controls": "batch_bad_controls",
        }

        print(messages["batch_rejected"].format(count=len(result.rejected)))
        for entry, error in result.rejected:
            reason = messages[reasons.get(error, error)]
            print(f"  {entry.line:>4}  {entry.text!r}  {reason}")

        print(messages["batch_manual"].format(option=messages["menus_add_manual"]))

    if result.failed:
        print(messages["batch_failed"])
        for entry, reason, code in result.failed:
            detail = messages[reason].format(code=code)
            print(f"  {entry.line:>4}  {entry.text!r}  {detail}")

    for key, entries in (
        ("batch_skipped", result.skipped),
        ("batch_unsaved", result.unsaved),
        ("batch_unsent", result.unsent),
    ):
        show_entries(messages[key], entries)
