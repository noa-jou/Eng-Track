
from .helpers.check import (
    validate_language_code,
    check_limit_input
)

from .helpers.link import URLS

from .helpers.env import (
    LIMIT,
    SOURCE,
    TARGET,
)

from .helpers.load import (
    load_api_key,
    load_messages,
    load_translation_settings,
    load_api_guide,
    load_limit,
)

from .helpers.save import (
    remaining_words,
    save_language,
    save_setting,
    enter_api_key, 
    remove_api_key
)

from .transfer import open_transfer_menu


def choose_ui_language(messages):
    """Change the interface language."""

    print("\n---")
    print(messages["settings_language_option"])
    print()
    print("1. English")
    print("2. 繁體中文")
    print(f"0. {messages['common_back']}")
    print()

    languages = {
        "1": "en",
        "2": "zh-TW",
    }

    while True:
        choice = input(messages["common_choose_option"]).strip()

        if choice in ("", "0"):
            return

        if choice not in languages:
            print(messages["common_invalid_option"])
            continue

        language = languages[choice]

        updated = load_messages(language)

        save_language(language)

        messages.clear()
        messages.update(updated)

        return
    

def google_translate_direction(messages):
    """Configure translation languages and the monthly word limit."""

    while True:
        source, target, limit = load_translation_settings()

        remaining = remaining_words()

        print("\n---")
        print(messages["settings_translation_option"])
        print()

        print(f"1. {messages['settings_source']} ({source})")
        print(f"2. {messages['settings_target']} ({target})")
        print(f"3. {messages['settings_limit']} ({limit or messages['settings_unset']})")
        print(f"0. {messages['common_back']}")

        print()

        print(
            messages["settings_remaining_words"].format(
                count=remaining
            )
        )

        print()

        choice = input(messages["common_choose_option"]).strip()

        if choice in ("", "0"):
            return

        if choice not in ("1", "2", "3"):
            print(messages["common_invalid_option"])
            continue

        print("\n---")

        is_limit = choice == "3"

        if is_limit:
            load_limit(messages["settings_billing_note"])
        else:
            print(URLS["lang_url"])

        print()

        prompt = messages[
            "settings_limit_prompt" if is_limit else "settings_code_prompt"
        ]

        while True:
            value = input(prompt).strip()

            if value in ("", "0"):
                break

            if is_limit:
                new_limit = check_limit_input(value)

                if new_limit is None:
                    print(messages["settings_invalid_limit"])
                    continue

                save_setting(LIMIT, new_limit)

            else:
                if not validate_language_code(value):
                    print(messages["settings_invalid_code"])
                    continue

                setting_name = (
                    SOURCE if choice == "1" else TARGET
                )

                save_setting(setting_name, value)

            print(messages["settings_saved"])
            break


def google_api_key(messages):
    """Manage the Google Cloud Translation API key."""

    has_key = bool(load_api_key())

    print("\n---")
    print(messages["settings_api_key_option"])
    print()

    print(messages["settings_api_key_explanation"])

    status = (
        "settings_api_key_saved_status"
        if has_key
        else "settings_api_key_missing_status"
    )

    print()
    print(messages[status])
    print()

    if not has_key:
        print("----")

        print(
            "\n".join(
                messages["settings_key_guide_lines"]
            ).format(**URLS)
        )

        print("----")
        print()

    action = (
        messages["settings_replace_key"]
        if has_key
        else messages["settings_add_key"]
    )

    print(f"1. {action}")

    if has_key:
        print(f"2. {messages['settings_remove_key']}")

    print(f"0. {messages['common_back']}")
    print()

    while True:
        choice = input(messages["common_choose_option"]).strip()

        if choice in ("", "0"):
            return

        if choice == "1":
            enter_api_key(messages)
            return

        if choice == "2" and has_key:
            remove_api_key(messages)
            return

        print(messages["common_invalid_option"])


def open_setting_menu(messages):
    """Open the main settings menu."""

    while True:

        print("\n--")
        print(messages["settings_title"])
        print()

        print(f"1. {messages['settings_language_option']}")
        print(f"2. {messages['settings_api_key_option']}")
        print(f"3. {messages['settings_translation_option']}")
        print(f"4. {messages['settings_api_guide_option']}")
        print(f"5. {messages['transfer_title']}")
        print(f"0. {messages['common_back']}")

        print()

        choice = input(
            messages["settings_prompt"]
        ).strip()

        if choice in ("", "0"):
            return

        try:
            if choice == "1":
                choose_ui_language(messages)

            elif choice == "2":
                google_api_key(messages)

            elif choice == "3":
                google_translate_direction(messages)

            elif choice == "4":
                load_api_guide(messages)
                input(messages["common_press_enter_to_return"])

            elif choice == "5":
                open_transfer_menu(messages)

            else:
                print(messages["common_invalid_option"])

        except (OSError, UnicodeError):
            print(messages["settings_file_error"])
