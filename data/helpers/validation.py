import unicodedata

from set.helpers.app_limits import MAX_WORD_LENGTH
from .open_db import normalize_spelling


def has_controls(text):
    """Detect control characters before trimming whitespace."""

    return any(
        unicodedata.category(char) in ("Cc", "Cs", "Zl", "Zp")
        for char in text
    )


def card_error(text, *, word=False):
    """Return a message key for invalid card content."""

    if has_controls(text):
        return "common_controls"

    if '"' in text:
        return "common_quotes"

    if "/" in text or "\\" in text:
        return "common_slashes"

    if word and len(normalize_spelling(text.strip())) > MAX_WORD_LENGTH:
        return "common_too_long"

    return None