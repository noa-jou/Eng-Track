import unicodedata

from collections import defaultdict
from contextlib import closing
from pathlib import Path
from sqlite3 import DatabaseError, Error

from data.open import (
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
    """Ask for a TXT file and return its inspection report."""

    print()

    try:
        path_text = ask(messages["batch_path_prompt"])

        if not path_text:
            return None

        path = Path(path_text).expanduser()

        return inspect_word_list(path)

    except CardCancelled:
        return None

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

    # Stop before accessing the database if errors exist.
    if report.has_errors or not occurrences:
        return report

    # Separate existing cards from new candidates.
    check_existing(occurrences, report)

    # Check the remaining candidates for warnings.
    check_warnings(report)

    return report


def check_existing(occurrences, report):
    """Separate existing flashcards from new candidates."""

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


def check_warnings(report):
    """Classify entries that may require user confirmation."""

    for entry in report.candidates:

        text = entry.text

        # Check whether the entry contains any letters.
        if not any(char.isalpha() for char in text):
            report.no_letters.append(entry)

        # Check for punctuation and symbols.
        elif any(
            unicodedata.category(char)[0] in ("P", "S")
            for char in text
        ):
            report.punctuation.append(entry)

        # Check for internal spaces.
        if any(char.isspace() for char in text):
            report.spaces.append(entry)


def review_word_list(report, messages):
    """Confirm whether to include entries with warnings."""

    if report.has_errors:
        return []

    if not report.candidates:
        return []

    if not report.has_warnings:
        return report.candidates

    # Ask whether flagged entries should be included.
    while True:
        try:
            answer = ask(
                messages["txt_keep_warnings"]
            ).lower()

        except CardCancelled:
            return []

        if answer in ("y", "yes"):
            return report.candidates

        if answer in ("", "n", "no"):

            flagged = report.flagged_lines

            return [
                entry
                for entry in report.candidates
                if entry.line not in flagged
            ]