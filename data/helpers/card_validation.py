import unicodedata

from set.helpers.app_limits import MAX_WORD_LENGTH
from .open_db import normalize_spelling


# Unicode 17 Emoji (except ASCII digits, # and *) and default ignorables.
# Include keycaps without a selector and the blank Braille character.
_BLOCKED = """
A9 AE 203C 2049 2122 2139 2194-2199 21A9-21AA 231A-231B 2328 23CF 23E9-23F3
23F8-23FA 24C2 25AA-25AB 25B6 25C0 25FB-25FE 2600-2604 260E 2611 2614-2615
2618 261D 2620 2622-2623 2626 262A 262E-262F 2638-263A 2640 2642 2648-2653
265F-2660 2663 2665-2666 2668 267B 267E-267F 2692-2697 2699 269B-269C
26A0-26A1 26A7 26AA-26AB 26B0-26B1 26BD-26BE 26C4-26C5 26C8 26CE-26CF 26D1
26D3-26D4 26E9-26EA 26F0-26F5 26F7-26FA 26FD 2702 2705 2708-270D 270F 2712
2714 2716 271D 2721 2728 2733-2734 2744 2747 274C 274E 2753-2755 2757
2763-2764 2795-2797 27A1 27B0 27BF 2934-2935 2B05-2B07 2B1B-2B1C 2B50 2B55
3030 303D 3297 3299 1F004 1F0CF 1F170-1F171 1F17E-1F17F 1F18E 1F191-1F19A
1F1E6-1F1FF 1F201-1F202 1F21A 1F22F 1F232-1F23A 1F250-1F251 1F300-1F321
1F324-1F393 1F396-1F397 1F399-1F39B 1F39E-1F3F0 1F3F3-1F3F5 1F3F7-1F4FD
1F4FF-1F53D 1F549-1F54E 1F550-1F567 1F56F-1F570 1F573-1F57A 1F587 1F58A-1F58D
1F590 1F595-1F596 1F5A4-1F5A5 1F5A8 1F5B1-1F5B2 1F5BC 1F5C2-1F5C4 1F5D1-1F5D3
1F5DC-1F5DE 1F5E1 1F5E3 1F5E8 1F5EF 1F5F3 1F5FA-1F64F 1F680-1F6C5 1F6CB-1F6D2
1F6D5-1F6D8 1F6DC-1F6E5 1F6E9 1F6EB-1F6EC 1F6F0 1F6F3-1F6FC 1F7E0-1F7EB 1F7F0
1F90C-1F93A 1F93C-1F945 1F947-1F9FF 1FA70-1FA7C 1FA80-1FA8A 1FA8E-1FAC6 1FAC8
1FACD-1FADC 1FADF-1FAEA 1FAEF-1FAF8 AD 34F 61C 115F-1160 17B4-17B5 180B-180F
200B-200F 202A-202E 2060-206F 3164 FE00-FE0F FEFF FFA0 FFF0-FFF8 1BCA0-1BCA3
1D173-1D17A E0000-E0FFF 20E3 2800
"""


def _blocked_characters():
    """Build a small lookup table once, without a runtime dependency."""
    for token in _BLOCKED.split():
        bounds = token.split("-")
        yield from range(int(bounds[0], 16), int(bounds[-1], 16) + 1)


BLOCKED = frozenset(_blocked_characters())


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

    if word:
        if any(ord(c) in BLOCKED or not c.isprintable() for c in text):
            return "common_word_symbols"
        if not any(c.isalpha() for c in text):
            return "common_no_letters"
        if len(normalize_spelling(text.strip())) > MAX_WORD_LENGTH:
            return "common_too_long"

    return None


def checked_word(text):
    """Validate stored spellings and related words before trimming."""
    error = card_error(text, word=True)
    if error:
        raise ValueError(error)
    return normalize_spelling(text.strip())


def card_fields_error(clue, note, level):
    """Return the first invalid field and its message key."""
    if not isinstance(clue, str) or not clue.strip():
        return ("pre_quiz_hint", "transfer_card_clue")

    if note is not None and (not isinstance(note, str) or not note.strip()):
        return ("post_answer_hint", "transfer_card_note")

    if type(level) is not int or level not in (1, 2, 3):
        return ("level", "transfer_card_level")

    return None


def hint_error(parts):
    """Check the actual text, excluding the quotes used to store a plus sign."""
    for part in parts:
        error = card_error(part)

        if error or not part.strip():
            return error or "transfer_bad_hint"

    return None
