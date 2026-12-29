from dataclasses import dataclass, field


@dataclass(frozen=True)
class Entry:
    """One entry from a TXT word list."""

    line: int
    text: str


@dataclass
class WordListReport:
    """Store the results of a TXT word list inspection."""

    total: int = 0

    blank_lines: list[int] = field(default_factory=list)
    existing: list[Entry] = field(default_factory=list)

    clean: list[Entry] = field(default_factory=list)
    warnings: list[Entry] = field(default_factory=list)
    invalid: list[Entry] = field(default_factory=list)

    repeated: list[Entry] = field(default_factory=list)

    reasons: dict[int, list[str]] = field(default_factory=dict)
    first_lines: dict[str, int] = field(default_factory=dict)

    @property
    def candidates(self):
        """Return all eligible entries in their original order."""

        return sorted(
            self.clean + self.warnings,
            key=lambda entry: entry.line,
        )


@dataclass
class BatchReport:
    """Store the results of a batch translation."""

    created: int = 0

    failed: list[tuple[Entry, str, int | None]] = field(default_factory=list)
    skipped: list[Entry] = field(default_factory=list)
    rejected: list[tuple[Entry, str]] = field(default_factory=list)
    unsaved: list[Entry] = field(default_factory=list)
    unsent: list[Entry] = field(default_factory=list)

    reason: str | None = None

    def fail(self, entry, reason, code=None):
        """Keep the reason and HTTP status with the failed line."""

        self.failed.append((entry, reason, code))

    def stop(self, reason, entries, start):
        """Record the reason for stopping and the unsent entries."""

        self.reason = reason
        self.unsent = entries[start:]