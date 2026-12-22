import unicodedata

from contextlib import closing
from pathlib import Path
from sqlite3 import DatabaseError, Error

from data.helpers.files import select_file

from data.helpers.open_db import (
    normalize_spelling,
    open_database,
)

from ..single.check import card_exists

from ..single.save import (
    CardCancelled,
    ask,
)

from .report import (
    Entry,
    WordListReport,
)


def read_txt(messages):
    """Select a TXT file and return its inspection report."""

    try:
        path = select_file(".txt", messages)

        if path is None:
            return None

        return inspect_word_list(path)

    except Error:
        print(messages["batch_database_error"])
        return None

    except (OSError, ValueError, RuntimeError) as error:
        print(
            messages["batch_file_error"].format(
                error=error
            )
        )
        return None


def inspect_word_list(path):
    """Read and inspect every line of a TXT file."""

    report = WordListReport()

    # Read and normalize each entry.
    with Path(path).open(encoding="utf-8-sig") as file:
        for number, line in enumerate(file, start=1):

            report.total = number

            text = normalize_spelling(line.strip())

            # Record blank lines.
            if not text:
                report.blank_lines.append(number)

            # Keep only the first occurrence of each spelling.
            elif text in report.first_lines:
                report.repeated.append(
                    Entry(number, text)
                )

            else:
                report.first_lines[text] = number

    # Check existing flashcards and classify new entries.
    if report.first_lines:

        try:
            with closing(open_database()) as db:

                for text, number in report.first_lines.items():

                    entry = Entry(number, text)

                    if card_exists(db, text):
                        report.existing.append(entry)

                    else:
                        classify(entry, report)

        except (OSError, ValueError) as error:
            raise DatabaseError(
                "Cannot check existing cards."
            ) from error

    return report


def classify(entry, report):
    """Classify a new entry and record its reasons."""

    text = entry.text

    reasons = []

    # Check the maximum entry length.
    if len(text) > 50:
        reasons.append("batch_too_long")

    # Detect tabs and other control characters.
    if any(
        unicodedata.category(char) == "Cc"
        for char in text
    ):
        reasons.append("batch_controls")

    # Check whether the entry contains any letters.
    if not any(char.isalpha() for char in text):
        reasons.append("batch_no_letters")

    # Invalid entries are always skipped.
    if reasons:
        report.invalid.append(entry)

    else:

        # Check for punctuation and symbols.
        if any(
            unicodedata.category(char)[0] in ("P", "S")
            for char in text
        ):
            reasons.append("batch_punctuation")

        # Check for internal spaces.
        if any(char.isspace() for char in text):
            reasons.append("batch_spaces")

        if reasons:
            report.warnings.append(entry)

        else:
            report.clean.append(entry)

    # Store the reasons using the original line number.
    if reasons:
        report.reasons[entry.line] = reasons


def review_word_list(report, messages):
    """Choose which eligible entries to translate."""

    clean = report.clean
    candidates = report.candidates

    if not candidates:
        print(messages["batch_no_new"])
        return []

    # Calculate the number of entries and characters.
    prompt = messages["batch_choose"].format(
        clean=len(clean),
        clean_chars=sum(len(entry.text) for entry in clean),
        total=len(candidates),
        total_chars=sum(len(entry.text) for entry in candidates),
    )

    while True:

        try:
            answer = ask(prompt).lower()

        except CardCancelled:
            answer = ""

        # Use a shorter prompt for subsequent attempts.
        prompt = messages["common_choose_option"]

        # Cancel the entire batch.
        if not answer:
            print(messages["batch_cancelled"])
            return []

        # Translate only entries without warnings.
        if answer in ("y", "yes"):

            if not clean:
                print(messages["batch_no_clean"])
                print()
                continue

            return clean

        # Include entries with warnings.
        if answer in ("n", "no"):
            return candidates

        print()
        print(messages["common_invalid_option"])
        print()