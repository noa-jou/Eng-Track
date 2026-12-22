import json
import re

from pathlib import Path


LANG_DIR = Path("set/lang")

SHARED_KEYS = {
    "back",
    "choose_option",
    "press_enter_to_return",
    "card_check_error",
    "manual_cancel_help",
    "manual_duplicate",
    "manual_note",
    "manual_level",
    "manual_level_retry",
    "manual_related_help",
    "manual_related_word",
    "manual_self_link",
    "manual_saved",
    "manual_unsaved",
    "single_direction",
    "single_http_error",
    "single_connection_error",
}

SOURCE_FOLDERS = (
    "card",
    "data",
    "quiz",
    "set",
    "stats",
)


def rename_key(file, key):
    """Return the new message key."""

    # Shared input validation.
    if key == "menu_invalid":
        return "common_invalid_option"

    # Shared messages.
    if key in SHARED_KEYS or key.startswith("file_"):

        name = (
            key.removeprefix("manual_")
            .removeprefix("single_")
        )

        return "common_" + name

    # Keep keys that already follow the naming rule.
    if key.startswith(file + "_"):
        return key

    # Simplify settings-related names.
    if key == "setting_saved":
        return "settings_saved"

    key = key.replace("_settings_missing", "_missing")

    # Replace older prefixes.
    key = (
        key.removeprefix("txt_")
        .removeprefix("stats_")
    )

    return file + "_" + key


def read_language(folder):
    """Read and reorganise one language folder."""

    groups = {"common": {}}
    mapping = {}

    if (folder / "common.json").exists():
        raise SystemExit(
            f"{folder}/common.json already exists."
        )

    for path in sorted(folder.glob("*.json")):

        data = json.loads(
            path.read_text(encoding="utf-8")
        )

        for key, value in data.items():

            new_key = rename_key(path.stem, key)

            group_name = new_key.split("_")[0]

            group = groups.setdefault(group_name, {})

            # Prevent key collisions.
            if key in mapping or new_key in group:
                raise ValueError(
                    f"Duplicate key: {key} -> {new_key}"
                )

            group[new_key] = value
            mapping[key] = new_key

    return groups, mapping


def prepare_languages(changes):
    """Prepare sorted JSON files for both languages."""

    names = {}

    for language in ("en", "zh"):

        folder = LANG_DIR / language

        groups, mapping = read_language(folder)

        # Both languages must use identical keys.
        if names and names != mapping:
            raise ValueError(
                "English and Chinese keys differ."
            )

        names = mapping

        for file, data in groups.items():

            path = folder / f"{file}.json"

            changes[path] = json.dumps(
                data,
                ensure_ascii=False,
                sort_keys=True,
                indent=2,
            ) + "\n"

    return names


def prepare_python(changes, names):
    """Update message references in Python files."""

    files = [Path("eng-start.py")]

    for folder in SOURCE_FOLDERS:
        files.extend(
            Path(folder).rglob("*.py")
        )

    pattern = re.compile(r"""(['"])(\w+)\1""")

    def replace_key(match):
        """Replace an exact quoted message key."""

        quote, key = match.groups()

        return quote + names.get(key, key) + quote

    for path in files:

        # Preserve Google API request fields.
        if path == Path("card/add/helpers/api.py"):
            continue

        old = path.read_text(encoding="utf-8")

        new = pattern.sub(replace_key, old)

        # Register the new shared language file.
        if path == Path("set/helpers/load.py"):

            new = new.replace(
                "MESSAGE_FILES = (",
                'MESSAGE_FILES = (\n    "common",',
                1,
            )

        if new != old:

            # Check Python syntax before writing.
            compile(new, str(path), "exec")

            changes[path] = new


def main():
    """Migrate language files and Python references."""

    if not Path("eng-start.py").is_file():
        raise SystemExit(
            "Run this script from the Eng-Track root folder."
        )

    changes = {}

    names = prepare_languages(changes)

    prepare_python(changes, names)

    renamed = sum(
        old != new
        for old, new in names.items()
    )

    print("\nLanguage migration\n")

    print(f"Total keys = {len(names)}")
    print(f"Renamed keys = {renamed}")
    print(f"Files to update = {len(changes)}")

    print()

    for path in sorted(changes):
        print(path)

    answer = input(
        "\nApply these changes? (Y/N): "
    ).strip().lower()

    if answer not in ("y", "yes"):
        print("Migration cancelled.")
        return

    for path, content in changes.items():

        path.write_text(
            content,
            encoding="utf-8",
        )

    print("\nMigration completed.")


if __name__ == "__main__":
    main()