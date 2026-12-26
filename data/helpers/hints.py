import json
import re


JOIN = " + "

ITEM = re.compile(r'"(?:[^"\\]|\\.)*"')

# Recognise the previous single-quote format.
QUOTED = r"'(?:[^']|''|(?<=\w)'(?=\w))*'"

PART = re.compile(
    rf"(?:\A|\+ ?)({QUOTED}|[^+]+)(?=\+|\Z)"
)


def join_hints(*values):
    """Quote each distinct item in a combined clue or note."""

    items = list(
        dict.fromkeys(v for v in values if v)
    )

    if not items:
        return None

    # A single ordinary hint needs no quotation marks.
    if (
        len(items) == 1
        and "+" not in items[0]
        and not items[0].startswith('"')
    ):
        return items[0]

    return JOIN.join(
        json.dumps(v, ensure_ascii=False)
        for v in items
    )


def _read(text, sep=None):
    """Recognise the new format and the previous single-quote format."""

    if not text:
        return []

    # Read double-quoted hints.
    if text.startswith('"'):

        items = ITEM.findall(text)

        if JOIN.join(items) == text:

            try:
                values = [
                    json.loads(item)
                    for item in items
                ]

                if all(
                    v.strip() and v.encode("utf-8")
                    for v in values
                ) and join_hints(*values) == text:
                    return values

            except ValueError:
                pass

        return [text]

    # Only a marked legacy export uses a bare plus as a separator.
    if sep is None:
        return [text]

    items = [text]

    if "+" in text:

        parts = PART.findall(text)

        if (
            sep.join(parts) == text
            and len(set(parts)) == len(parts)
            and all(p == p.strip() for p in parts)
        ):
            items = parts

    return [
        v[1:-1].replace("''", "'")
        if re.fullmatch(QUOTED, v) and "+" in v
        else v
        for v in items
    ]


def merge_hint(old, new, sep="+", *, hint_format=None):
    """Append distinct hints while preserving their original order."""

    if not new or new == old:
        return old

    if not old and hint_format == "double-quoted-plus":
        return new

    items = _read(old)

    if hint_format == "quoted-plus":
        incoming = _read(new, sep)
    elif hint_format == "double-quoted-plus":
        incoming = _read(new)
    else:
        incoming = [new]

    if set(incoming).issubset(items):
        return old

    return join_hints(*items, *incoming)
