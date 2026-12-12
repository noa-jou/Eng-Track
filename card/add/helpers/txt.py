from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
import unicodedata
from .check import comparison_key


@dataclass(frozen=True)
class Entry:
    line: int
    text: str


@dataclass
class WordListReport:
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
        return bool(self.repeated or self.too_long or self.controls)


def inspect_word_list(path, db):
    report = WordListReport()
    occurrences = defaultdict(list)

    existing_words = {
        comparison_key(spelling)
        for (spelling,) in db.execute("SELECT spelling FROM cards")
    }

    with Path(path).open(encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            raw = line.removesuffix("\n")
            if not raw.strip():
                report.blank_lines.append(line_number)
                continue

            # Count the original line, including leading and trailing spaces.
            # Only the trimmed text will be sent to Google.
            text = raw.strip()
            entry = Entry(line_number, text)
            key = comparison_key(text)
            occurrences[key].append(entry)

            too_long = len(raw) > 20
            has_control = any(
                unicodedata.category(char) == "Cc" for char in raw
            )

            if too_long:
                report.too_long.append(Entry(line_number, raw))
            if has_control:
                report.controls.append(Entry(line_number, raw))
            if key in existing_words:
                report.existing.append(entry)
                continue
            if too_long or has_control:
                continue

            if not any(char.isalpha() for char in text):
                report.no_letters.append(entry)
            elif any(unicodedata.category(char)[0] in ("P", "S") for char in text):
                report.punctuation.append(entry)
                
            if any(char.isspace() for char in raw):
                report.spaces.append(Entry(line_number, raw))

            report.candidates.append(entry)

    report.repeated = [
        group for group in occurrences.values() if len(group) > 1
    ]
    return report


def show_entries(title, entries):
    if entries:
        print(f"\n{title}")
        for entry in entries:
            # repr makes tabs and spaces at the ends of a line visible.
            print(f"  {entry.line:>4}  {entry.text!r}")


def review_word_list(report, messages):
    if report.blank_lines:
        lines = ", ".join(str(number) for number in report.blank_lines)
        print(messages["txt_blank_lines"].format(
            count=len(report.blank_lines),
            lines=lines,
        ))
    if report.repeated:
        print(f"\n{messages['txt_repeated']}")
        for group in report.repeated:
            for entry in group:
                print(f"  {entry.line:>4}  {entry.text!r}")
            print()

    show_entries(messages["txt_too_long"], report.too_long)
    show_entries(messages["txt_controls"], report.controls)
    show_entries(messages["txt_punctuation"], report.punctuation)
    if report.no_letters:
        show_entries(messages["txt_no_letters"], report.no_letters)
    show_entries(messages["txt_spaces"], report.spaces)
    show_entries(messages["txt_existing"], report.existing)

    if report.has_errors:
        print(messages["txt_fix_errors"])
        return []

    if not report.candidates:
        print(messages["txt_no_new"])
        return []

    if report.punctuation or report.spaces or report.no_letters:
        while True:
            answer = input(
                messages["txt_keep_warnings"]
            ).strip().casefold()

            if answer in ("y", "yes"):
                break

            if answer == "0":
                return []

            if answer in ("", "n", "no"):
                flagged = set(
                    report.punctuation
                    + report.spaces
                    + report.no_letters
                )

                return [
                    entry
                    for entry in report.candidates
                    if entry not in flagged
                ]

    return report.candidates