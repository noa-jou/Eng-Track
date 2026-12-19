from dataclasses import dataclass, field


@dataclass(frozen=True)
class Entry:
    """One entry from a TXT word list."""

    line: int
    text: str


@dataclass
class WordListReport:
    """Store the results of a TXT word list inspection."""

    # Blocking errors.
    repeated: list[list[Entry]] = field(default_factory=list)
    too_long: list[Entry] = field(default_factory=list)
    controls: list[Entry] = field(default_factory=list)

    # Warnings.
    punctuation: list[Entry] = field(default_factory=list)
    no_letters: list[Entry] = field(default_factory=list)
    spaces: list[Entry] = field(default_factory=list)

    # Other inspection results.
    existing: list[Entry] = field(default_factory=list)
    candidates: list[Entry] = field(default_factory=list)
    blank_lines: list[int] = field(default_factory=list)

    @property
    def has_errors(self):
        """Check whether the TXT file contains blocking errors."""

        return bool(
            self.repeated
            or self.too_long
            or self.controls
        )

    @property
    def has_warnings(self):
        """Check whether any entries require confirmation."""

        return bool(
            self.punctuation
            or self.no_letters
            or self.spaces
        )

    @property
    def flagged_lines(self):
        """Return the line numbers of all flagged entries."""

        return {
            entry.line
            for group in (
                self.punctuation,
                self.no_letters,
                self.spaces,
            )
            for entry in group
        }
        
    @property
    def clean_entries(self):
        """Return new entries without warnings."""

        flagged = self.flagged_lines

        return [
            entry
            for entry in self.candidates
            if entry.line not in flagged
        ]


@dataclass
class BatchReport:
    """Store the results of a batch translation."""

    created: int = 0

    failed: list[Entry] = field(default_factory=list)
    skipped: list[Entry] = field(default_factory=list)
    unsaved: list[Entry] = field(default_factory=list)
    unsent: list[Entry] = field(default_factory=list)

    reason: str | None = None
    http_code: int | None = None

    def stop(self, reason, entries, start):
        """Record the reason for stopping and the unsent entries."""

        self.reason = reason
        self.unsent = entries[start:]