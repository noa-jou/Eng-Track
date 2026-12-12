import unicodedata

from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path
from sqlite3 import DatabaseError

from data.open import normalize_spelling, open_database

from .check import card_exists


@dataclass(frozen=True)
class Entry:
    """One entry from a TXT word list."""

    line: int
    text: str


@dataclass
class WordListReport:
    """Store the results of a TXT word list inspection."""

    repeated: list = field(default_factory=list)
    too_long: list = field(default_factory=list)
    controls: list = field(default_factory=list)

    punctuation: list = field(default_factory=list)
    no_letters: list = field(default_factory=list)
    spaces: list = field(default_factory=list)

    existing: list = field(default_factory=list)
    candidates: list = field(default_factory=list)
    blank_lines: list = field(default_factory=list)

    @property
    def has_errors(self):
        """Check whether the TXT file contains blocking errors."""

        return bool(
            self.repeated
            or self.too_long
            or self.controls
        )


def inspect_word_list(path):
    """Inspect a TXT file before requesting translations."""

    report = WordListReport()

    occurrences = defaultdict(list)

    # Read and normalize each entry.
    with Path(path).open(encoding="utf-8-sig") as file:
        for number, line in enumerate(file, start=1):

            text = normalize_spelling(line.strip())

            if not text:
                report.blank_lines.append(number)
                continue

            entry = Entry(number, text)

            occurrences[text].append(entry)

            # Check the normalized entry length.
            if len(text) > 20:
                report.too_long.append(entry)

            # Detect tabs and other control characters.
            if any(
                unicodedata.category(char) == "Cc"
                for char in text
            ):
                report.controls.append(entry)

    # Find repeated spellings within the TXT file.
    report.repeated = [
        group
        for group in occurrences.values()
        if len(group) > 1
    ]

    if report.has_errors or not occurrences:
        return report

    # Check only the spellings found in the TXT file.
    try:
        with closing(open_database()) as db:
            for group in occurrences.values():
                entry = group[0]

                if card_exists(db, entry.text):
                    report.existing.append(entry)
                else:
                    report.candidates.append(entry)

    except (OSError, ValueError) as error:
        raise DatabaseError(
            "Cannot check existing cards."
        ) from error

    # Classify warnings after closing the database.
    for entry in report.candidates:
        text = entry.text

        if not any(char.isalpha() for char in text):
            report.no_letters.append(entry)

        elif any(
            unicodedata.category(char)[0] in ("P", "S")
            for char in text
        ):
            report.punctuation.append(entry)

        if any(char.isspace() for char in text):
            report.spaces.append(entry)

    return report


def show_entries(title, entries):
    """Display entries with their original line numbers."""

    if entries:
        print(f"\n{title}")

        for entry in entries:
            print(f"  {entry.line:>4}  {entry.text!r}")


def review_word_list(report, messages):
    """Display inspection results and confirm warning entries."""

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
                print(
                    f"  {entry.line:>4}  {entry.text!r}"
                )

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
        return []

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
        return []

    # Ask whether to include flagged entries.
    if (
        report.punctuation
        or report.spaces
        or report.no_letters
    ):
        while True:
            answer = input(
                messages["txt_keep_warnings"]
            ).strip().lower()

            if answer in ("y", "yes"):
                return report.candidates

            if answer == "0":
                return []

            if answer in ("", "n", "no"):
                flagged = {
                    entry.line
                    for group in (
                        report.punctuation,
                        report.spaces,
                        report.no_letters,
                    )
                    for entry in group
                }

                return [
                    entry
                    for entry in report.candidates
                    if entry.line not in flagged
                ]

    return report.candidates