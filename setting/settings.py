from getpass import getpass

from .helpers.check import (
    validate_api_key,
    validate_language_code,
)

from .helpers.dict import URLS

from .helpers.env import (
    API_KEY_SETTING,
    LIMIT,
    SETTINGS_FILE,
    SOURCE,
    TARGET,
    parse_word_limit,
    read_setting,
)

from .helpers.load import (
    ensure_settings_file,
    load_api_key,
    load_language,
    load_messages,
    load_monthly_word_limit,
    load_translation_settings,
)

from .helpers.save import (
    count_success,
    current_usage,
    remaining_words,
    save_language,
    save_setting,
)


def configure_language(messages, path=SETTINGS_FILE):
    """Change the interface language."""

    print("\n---")
    print(messages["language_option"])
    print()
    print("1. English")
    print("2. 繁體中文")
    print(f"0. {messages['back']}")
    print()

    while True:
        choice = input(messages["choose_option"]).strip()

        if choice in ("", "0"):
            return

        if choice == "1":
            save_language("en", path)
            return

        if choice == "2":
            save_language("zh-TW", path)
            return

        print(messages["menu_invalid"])


def configure_translation(messages, path=SETTINGS_FILE):
    """Configure translation languages and the monthly word limit."""

    while True:
        source, target, limit = load_translation_settings(path)

        remaining = remaining_words(path)

        print("\n---")
        print(messages["translation_option"])
        print()

        print(f"1. {messages['source']} ({source})")
        print(f"2. {messages['target']} ({target})")
        print(f"3. {messages['limit']} ({limit or messages['unset']})")
        print(f"0. {messages['back']}")

        print()

        print(
            messages["remaining_words"].format(
                count=remaining
            )
        )

        print()

        choice = input(messages["choose_option"]).strip()

        if choice in ("", "0"):
            return

        if choice not in ("1", "2", "3"):
            print(messages["menu_invalid"])
            continue

        print("\n---")

        is_limit = choice == "3"

        if is_limit:
            print(messages["billing_note"])
            print(URLS["billing_url"])
            print(URLS["price_url"])
            print(URLS["quotas_url"])
        else:
            print(URLS["lang_url"])

        print()

        prompt = messages[
            "limit_prompt" if is_limit else "code_prompt"
        ]

        while True:
            value = input(prompt).strip()

            if value in ("", "0"):
                break

            if is_limit:
                new_limit = parse_word_limit(value)

                if new_limit is None:
                    print(messages["invalid_limit"])
                    continue

                save_setting(LIMIT, new_limit, path)

            else:
                if not validate_language_code(value):
                    print(messages["invalid_code"])
                    continue

                setting_name = (
                    SOURCE if choice == "1" else TARGET
                )

                save_setting(setting_name, value, path)

            print(messages["setting_saved"])
            break


def show_api_guide(messages):
    """Display the Google Cloud Translation setup guide."""

    print("\n---")
    print(messages["api_guide_option"])
    print()

    print(
        "\n".join(
            messages["api_guide_lines"]
        ).format(**URLS)
    )

    print()


def enter_api_key(messages, path=SETTINGS_FILE):
    """Validate a new API key before saving it."""

    while True:
        print()

        key = getpass(messages["enter_key"]).strip()

        if key in ("", "0"):
            return

        print()
        print(messages["key_checking"])

        result = validate_api_key(key)

        print(messages[result])

        if result == "key_valid":
            save_setting(API_KEY_SETTING, key, path)

            print(messages["key_saved"])
            return

        if result in ("key_invalid_format", "key_invalid"):
            continue

        return


def remove_api_key(messages, path=SETTINGS_FILE):
    """Remove the saved API key after confirmation."""

    print()

    while True:
        answer = input(
            messages["remove_key_confirm"]
        ).strip().casefold()

        if answer in ("", "0", "n", "no"):
            return

        if answer in ("y", "yes"):
            save_setting(API_KEY_SETTING, None, path)

            print(messages["key_removed"])
            return

        print(messages["menu_invalid"])


def configure_api_key(messages, path=SETTINGS_FILE):
    """Manage the Google Cloud Translation API key."""

    has_key = bool(load_api_key(path))

    print("\n---")
    print(messages["api_key_option"])
    print()

    print(messages["api_key_explanation"])

    status = (
        "api_key_saved_status"
        if has_key
        else "api_key_missing_status"
    )

    print()
    print(messages[status])
    print()

    if not has_key:
        print("----")

        print(
            "\n".join(
                messages["key_guide_lines"]
            ).format(**URLS)
        )

        print("----")
        print()

    action = (
        messages["replace_key"]
        if has_key
        else messages["add_key"]
    )

    print(f"1. {action}")

    if has_key:
        print(f"2. {messages['remove_key']}")

    print(f"0. {messages['back']}")
    print()

    while True:
        choice = input(messages["choose_option"]).strip()

        if choice in ("", "0"):
            return

        if choice == "1":
            enter_api_key(messages, path)
            return

        if choice == "2" and has_key:
            remove_api_key(messages, path)
            return

        print(messages["menu_invalid"])


def open_settings(path=SETTINGS_FILE):
    """Open the main settings menu."""

    language = load_language(path)
    messages = load_messages(language)

    while True:
        print("\n---")
        print(messages["settings_title"])
        print()

        print(f"1. {messages['language_option']}")
        print(f"2. {messages['api_key_option']}")
        print(f"3. {messages['translation_option']}")
        print(f"4. {messages['api_guide_option']}")
        print(f"0. {messages['back']}")

        print()

        choice = input(messages["settings_prompt"]).strip()

        if choice in ("", "0"):
            return

        try:
            if choice == "1":
                configure_language(messages, path)

                selected = load_language(path)

                if selected != language:
                    messages = load_messages(selected)
                    language = selected

            elif choice == "2":
                configure_api_key(messages, path)

            elif choice == "3":
                configure_translation(messages, path)

            elif choice == "4":
                show_api_guide(messages)

                input(messages["press_enter_to_return"])

            else:
                print(messages["menu_invalid"])

        except OSError:
            print(messages["settings_file_error"])


if __name__ == "__main__":
    open_settings()