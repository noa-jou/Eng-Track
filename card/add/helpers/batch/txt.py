from data.helpers.card_validation import card_error, has_controls
import unicodedata

from contextlib import closing
from pathlib import Path
from sqlite3 import DatabaseError, Error

from data.helpers.local_files import select_file

from data.helpers.open_db import (
    normalize_spelling,
    open_database,
)

from data.helpers.manage_cards import card_exists

from set.helpers.app_prompts import ask_choice
from set.helpers.monthly_usage import remaining_words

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

    except UnicodeDecodeError:
        print(messages["batch_encoding_error"])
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
    """Read and inspect every line of a TXT file."""

    report = WordListReport()

    # Read and normalize each entry.
    with Path(path).open(encoding="utf-8-sig") as file:
        for number, line in enumerate(file, start=1):

            report.total = number

            text = line.rstrip("\r\n")

            # Keep tabs and other control characters for inspection.
            if not has_controls(text):
                text = text.strip(" ")

            text = normalize_spelling(text)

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

    error = card_error(text, word=True)
    if error:
        reasons.append(error)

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

    try:
        remain = remaining_words()
    except (OSError, ValueError):
        print(messages["common_settings_error"])
        return []

    print(messages["batch_remaining"].format(count=remain))
    print()

    def option(key, entries):
        print(messages[key].format(
            count=len(entries),
            chars=sum(len(entry.text) for entry in entries),
        ))

    choices = ["Y", "YES", "0", ""]

    if clean:
        print(messages["batch_choose"])
        option("batch_only_clean", clean)

        if report.warnings:
            option("batch_include", candidates)
            choices.extend(("N", "NO"))

    else:
        option("batch_only_warnings", candidates)

    print(messages["batch_cancel_option"])

    answer = ask_choice(
        messages["common_choose_option"],
        choices,
        messages,
    )

    if answer in ("0", ""):
        print(messages["batch_cancelled"])
        return []

    if answer in ("N", "NO"):
        return candidates

    return clean or report.warnings
