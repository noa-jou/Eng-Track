from pathlib import Path
from set.helpers.app_prompts import read_text, ask_until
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
    """Ask for a file path and explain any path errors."""

    file_type = suffix.lstrip(".").upper()

    prompt = messages["common_file_path_prompt"].format(
        file_type=file_type
    )

    while True:
        text = read_text(prompt, messages)

        if text in ("", "0"):
            return None

        try:
            path = Path(text).expanduser()

        except RuntimeError:
            print(messages["common_file_not_found"])
            continue

        # Check the file extension.
        if path.suffix.lower() != suffix.lower():
            print(
                messages["common_file_wrong_type"].format(
                    file_type=file_type
                )
            )
            continue

        # Check whether the file exists.
        if path.is_file():
            return path

        print(messages["common_file_not_found"])


def valid_file_choice(text, count):
    """Accept a command or a number from the displayed list."""

    if text.upper() in ("R", "M", "0", ""):
        return True

    return (
        text.isdecimal()
        and len(text) <= len(str(count))
        and 1 <= int(text) <= count
    )


def select_file(suffix, messages):
    """Keep the file list until the user requests a refresh."""

    while True:
        files = find_files(suffix)

        show_files(files, suffix, messages)

        choice = ask_until(
            messages,
            messages["common_file_choice"],
            lambda text: valid_file_choice(text, len(files)),
            messages["common_invalid_option"],
            retry_prompt=messages["common_choose_option"],
        ).upper()

        if choice in ("", "0"):
            return None

        # Refresh the file list.
        if choice == "R":
            continue

        # Enter a file path manually.
        if choice == "M":
            return enter_path(suffix, messages)

        # Select a file by number.
        return files[int(choice) - 1]