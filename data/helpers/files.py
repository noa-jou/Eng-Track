from pathlib import Path

from .open_db import DATA_DIR

IMPORT_DIR = DATA_DIR / "import"


def find_files(suffix):
    """Find files with the requested extension."""

    IMPORT_DIR.mkdir(parents=True, exist_ok=True)

    return sorted(
        (
            path
            for path in IMPORT_DIR.iterdir()
            if path.is_file()
            and path.suffix.lower() == suffix.lower()
        ),
        key=lambda path: path.name.casefold(),
    )


def show_files(files, suffix, messages):
    """Display available files and selection options."""

    file_type = suffix.lstrip(".").upper()

    print("\n----")

    print(
        messages["common_file_directory"].format(
            file_type=file_type,
            directory=IMPORT_DIR,
        )
    )

    print()

    if not files:
        print(
            messages["common_file_empty"].format(
                file_type=file_type
            )
        )

    else:
        for number, path in enumerate(files, start=1):
            print(f"{number:>2}. {path.name}")

    print()
    print(messages["common_file_options"])


def enter_path(suffix, messages):
    """Enter a file path manually."""

    file_type = suffix.lstrip(".").upper()

    while True:

        path_text = input(
            messages["common_file_path_prompt"].format(
                file_type=file_type
            )
        ).strip()

        if path_text in ("", "0"):
            return None

        path = Path(path_text).expanduser()

        if path.suffix.lower() != suffix.lower():
            print(
                messages["common_file_wrong_type"].format(
                    file_type=file_type
                )
            )
            continue

        if not path.is_file():
            print(messages["common_file_not_found"])
            continue

        return path


def select_file(suffix, messages):
    """Select an available file or enter a path manually."""

    while True:

        files = find_files(suffix)

        show_files(files, suffix, messages)

        choice = input(
            messages["common_file_choice"]
        ).strip().lower()

        if choice in ("", "0"):
            return None

        # Refresh the file list.
        if choice == "r":
            continue

        # Enter a file path manually.
        if choice == "m":
            return enter_path(suffix, messages)

        # Select a file by number.
        if choice.isdecimal() and len(choice) <= len(str(len(files))):

            number = int(choice)

            if 1 <= number <= len(files):
                return files[number - 1]

        print(messages["common_invalid_option"])