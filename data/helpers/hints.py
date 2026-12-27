import json
import re


JOIN = " + "

TOKEN = re.compile(r'(?:"([^"]+)"|([^"+]+?))(?: \+ |\Z)')

# Recognise the previous single-quote format.
QUOTED = r"'(?:[^']|''|(?<=\w)'(?=\w))*'"

PART = re.compile(
    rf"(?:\A|\+ ?)({QUOTED}|[^+]+)(?=\+|\Z)"
)


def join_hints(*values):
    """Keep literal plus signs inside their own quoted segment."""

    parts = dict.fromkeys(v for v in values if v)
    return JOIN.join(
        json.dumps(v, ensure_ascii=False) if "+" in v or '"' in v else v
        for v in parts
    ) or None


def split_hints(text, strict=False):
    """Read both mixed and fully quoted segments."""

    if not text:
        return []
    if '"' not in text and JOIN not in text:
        return [text]

    parts = []
    pos = 0
    while pos < len(text):
        match = TOKEN.match(text, pos)
        if not match or (match.end() == len(text) and match[0].endswith(JOIN)):
            if strict:
                raise ValueError("Invalid hint format")
            return [text]

        parts.append(match[1] or match[2])
        pos = match.end()

    if strict and len(parts) == 1 and "+" not in parts[0]:
        raise ValueError("Unexpected quotes")
    return parts


def legacy_parts(text, sep):
    """Read the earlier single-quoted format."""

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


def merge_hint(old, incoming):
    """Preserve the original order and ignore existing segments."""

    items = split_hints(old)
    if set(incoming).issubset(items):
        return old
    return join_hints(*items, *incoming)
