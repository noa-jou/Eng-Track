import argparse
import ast
import json
import sys

from pathlib import Path
from string import Formatter
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
LANG = ROOT / "set" / "lang"
sys.path.insert(0, str(ROOT))
from set.helpers.ui_language import MESSAGE_FILES, load_messages

# Application directories containing Python source files.
APP_DIRS = ("card", "data/helpers", "quiz", "set", "stats")

# Allowed suffixes for keys built with f-strings.
DYNAMIC = {
    "quiz_level_": (1, 2, 3),
}


def unique(pairs):
    """Reject duplicate JSON keys."""

    data = {}

    for key, value in pairs:
        if key in data:
            raise ValueError(f"Duplicate key: {key}")

        data[key] = value

    return data


def fields(value):
    """Get the message type and formatting placeholders."""

    lines = value if isinstance(value, list) else [value]

    text = "\n".join(lines)

    return type(value), sorted(
        (name, spec, conversion or "")
        for _, name, spec, conversion in Formatter().parse(text)
        if name is not None
    )


def read(path, pending=None):
    """Validate one language file."""

    data = json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=unique,
    )

    if not isinstance(data, dict) or not data:
        raise ValueError("Expected a non-empty JSON object")

    # Check alphabetical order.
    if list(data) != sorted(data):
        if pending is None:
            raise ValueError("Keys are not sorted")
        pending[path] = data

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


def references(tree, prefixes):
    """Find message keys in Python code without running it."""

    for node in ast.walk(tree):

        match node:

            # Direct access, including misspelled prefixes.
            case ast.Subscript(
                ast.Name("messages"),
                ast.Constant(str(key)),
            ):
                yield key, node.lineno

            # Dynamic keys such as f"quiz_level_{level}".
            case ast.JoinedStr([
                ast.Constant(str(prefix)),
                ast.FormattedValue(),
            ]):
                for suffix in DYNAMIC.get(prefix, ()):
                    yield f"{prefix}{suffix}", node.lineno

            # Keys passed through variables, tables or return values.
            case ast.Constant(str(key)):
                if (
                    key.startswith(prefixes)
                    and key.isidentifier()
                    and not key.endswith("_")
                ):
                    yield key, node.lineno


def scan(prefixes, formats, errors):
    """Record one location of each key in the application."""

    paths = [ROOT / "eng-start.py"]

    # Collect application source files.
    for folder in APP_DIRS:
        paths.extend(
            sorted((ROOT / folder).rglob("*.py"))
        )

    found = {}

    for path in paths:
        name = path.relative_to(ROOT)

        # Parse Python source without executing it.
        try:
            text = path.read_text(encoding="utf-8-sig")

            tree = ast.parse(
                text,
                filename=str(name),
            )

        except (OSError, SyntaxError, ValueError) as error:
            raise SystemExit(f"{name}: {error}") from error

        # Check direct messages["key"].format(...) calls.
        for call in ast.walk(tree):
            match call:
                case ast.Call(ast.Attribute(
                    ast.Subscript(ast.Name("messages"), ast.Constant(str(key))),
                    "format",
                )) if key in formats:
                    names = {kw.arg for kw in call.keywords}
                    if call.args or None in names:
                        continue
                    required = {f for f, _, _ in formats[key][1] if f.isidentifier()}
                    if missing := sorted(required - names):
                        errors.append(
                            f"{name}:{call.lineno}: {key} missing arguments {missing}"
                        )

        # Keep one source location for each key.
        for key, line in references(tree, prefixes):
            found.setdefault(key, f"{name}:{line}")

    return found


def audit(files, formats):
    """Audit both languages after expanding shared messages."""
    import unicodedata

    names = MESSAGE_FILES
    listed = {f"{name}.json" for name in names}

    if len(listed) != len(names):
        raise SystemExit("Duplicate name in MESSAGE_FILES")

    if listed != set(files):
        raise SystemExit(
            f"Unregistered: {sorted(set(files) - listed)}\n"
            f"Not found: {sorted(listed - set(files))}"
        )

    pairs = {}

    try:
        en = load_messages("en")
        zh = load_messages("zh-TW")
    except ValueError as error:
        raise SystemExit(error) from error

    for name in files:
        prefix = Path(name).stem + "_"

        for key in en:
            if not key.startswith(prefix):
                continue

            formats[key] = fields(en[key])
            pair = (en[key], zh[key])

            if isinstance(pair[0], str):
                if pair in pairs:
                    print(f"WARNING: {key} = {pairs[pair]}")

                pairs[pair] = key

            for lang, value in zip(("en", "zh"), pair):
                text = value if isinstance(value, str) else "\n".join(value)
                label = f"WARNING: {lang}/{name} {key}"

                if not text.strip():
                    print(label, "empty message")

                for line in text.splitlines():
                    if line.endswith((" ", "\t")) and not line.endswith(": "):
                        print(label, "trailing spaces")

                    sample = "".join(
                        a + ("12" if b else "")
                        for a, b, _, _ in Formatter().parse(line)
                    )

                    width = sum(
                        2 if unicodedata.east_asian_width(c) in "WF" else 1
                        for c in sample
                        if not unicodedata.combining(c)
                    )

                    if width > 80:
                        print(label, f"about {width} columns")


def main():
    """Compare language files and check application references."""

    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument(
        "--sort",
        action="store_true",
        help="Sort language keys if all other checks pass.",
    )
    pending = {} if parser.parse_args().sort else None

    files = sorted({
        path.name
        for path in LANG.glob("*/*.json")
    })

    if not files:
        raise SystemExit("No language files found")

    errors = []
    keys = {}
    formats = {}

    # Compare English and Chinese language files.
    for name in files:

        try:
            path = LANG / "en" / name
            en = read(path, pending)

            path = LANG / "zh" / name
            zh = read(path, pending)

        except (OSError, ValueError) as error:
            errors.append(
                f"{path.relative_to(ROOT)}: {error}"
            )
            continue

        formats.update(en)

        for key in sorted(en.keys() | zh.keys()):

            if key not in en:
                errors.append(f"en/{name} missing {key}")

            elif key not in zh:
                errors.append(f"zh/{name} missing {key}")

            elif en[key] != zh[key]:
                errors.append(
                    f"{name}: type or placeholder mismatch in {key}"
                )

            keys[key] = name

    # Fix language file errors before scanning Python.
    if errors:
        raise SystemExit("\n".join(errors))

    shared = {
        field for _, params in formats.values()
        for field, _, _ in params if field.startswith("common_")
    }
    audit(files, formats)

    # Build prefixes from language filenames.
    prefixes = tuple(
        Path(name).stem + "_"
        for name in files
    )

    used = scan(prefixes, formats, errors)

    # Find keys missing from both languages.
    for key in sorted(used.keys() - keys.keys()):
        errors.append(
            f"{used[key]}: missing key {key}"
        )

    # Report potentially unused keys.
    for key in sorted(keys.keys() - used.keys() - shared):
        print(
            f"WARNING: {keys[key]}: possibly unused key {key}"
        )

    # Report the inspection results.
    if errors:
        raise SystemExit("\n".join(errors))

    if pending:
        for path, data in pending.items():
            text = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)
            with TemporaryDirectory(dir=path.parent) as folder:
                temp = Path(folder) / path.name
                temp.write_text(text + "\n", encoding="utf-8")
                temp.chmod(path.stat().st_mode)
                temp.replace(path)
            print(f"Sorted: {path.relative_to(ROOT)}")

    print(
        f"OK: {len(files)} files, "
        f"{len(keys)} keys per language."
    )


if __name__ == "__main__":
    main()