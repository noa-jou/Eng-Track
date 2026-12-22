import json

from pathlib import Path
from string import Formatter


LANG = Path(__file__).resolve().parents[1] / "set" / "lang"


def unique(pairs):
    """Reject duplicate JSON keys."""

    data = {}

    for key, value in pairs:

        if key in data:
            raise ValueError(f"Duplicate key: {key}")

        data[key] = value

    return data


def fields(value):
    """Extract message types and formatting placeholders."""

    lines = value if isinstance(value, list) else [value]

    text = "\n".join(lines)

    return type(value), sorted(
        (name, spec, conversion or "")
        for _, name, spec, conversion in Formatter().parse(text)
        if name is not None
    )


def read(path):
    """Check one language file and return its message details."""

    data = json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=unique,
    )

    if not isinstance(data, dict) or not data:
        raise ValueError("Expected a non-empty JSON object")

    # Check alphabetical order.
    if list(data) != sorted(data):
        raise ValueError("Keys are not sorted")

    result = {}

    for key, value in data.items():

        # Check the filename prefix.
        if not key.startswith(path.stem + "_"):
            raise ValueError(f"Wrong prefix: {key}")

        # Check formatting placeholders.
        try:
            result[key] = fields(value)

        except (ValueError, TypeError) as error:
            raise ValueError(f"{key}: {error}") from error

    return result


def main():
    """Compare English and Chinese language files."""

    files = sorted({
        path.name
        for path in LANG.glob("*/*.json")
    })

    if not files:
        raise SystemExit("No language files found")

    errors = []
    total = 0

    for name in files:

        try:
            path = LANG / "en" / name
            en = read(path)

            path = LANG / "zh" / name
            zh = read(path)

        except (OSError, ValueError) as error:
            errors.append(f"{path}: {error}")
            continue

        total += len(en)

        # Compare keys and placeholders.
        for key in sorted(en.keys() | zh.keys()):

            if key not in en:
                errors.append(f"en/{name} missing {key}")

            elif key not in zh:
                errors.append(f"zh/{name} missing {key}")

            elif en[key] != zh[key]:
                errors.append(
                    f"{name}: type or placeholder mismatch in {key}"
                )

    # Report the inspection results.
    if errors:
        raise SystemExit("\n".join(errors))

    print(
        f"OK: {len(files)} files, "
        f"{total} keys per language."
    )


if __name__ == "__main__":
    main()