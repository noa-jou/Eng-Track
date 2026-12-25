from set.helpers.limits import MAX_MONTHLY_WORD_LIMIT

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

from .transfer import open_transfer_menu

from .helpers.prompts import (
    ask_choice,
    ask_until,
)

from .helpers.save import (
    current_usage,
    remaining_words,
    save_language,
    save_setting,
    enter_api_key,
    remove_api_key,
)


def set_monthly_limit(messages):
    """Change the local limit without resetting this month's usage."""

    try:
        _, used = current_usage()
        remain = remaining_words()

    except (OSError, ValueError):
        print(messages["settings_file_error"])
        return

    print("\n---")
    print(messages["settings_limit"])
    print()

    # Display the current month's usage.
    print(
        messages["settings_remaining_words"].format(
            used=used,
            count=remain,
        )
    )

    print()

    # Display billing information.
    load_limit(messages["settings_billing_note"])

    print()
    print(messages["settings_limit_help"].format(limit=MAX_MONTHLY_WORD_LIMIT))
    print()

    # Read and validate the new limit.
    value = ask_until(
        messages["settings_limit_prompt"],
        lambda text: (
            text in ("", "0")
            or check_limit_input(text) is not None
        ),
        messages["settings_invalid_limit"].format(limit=MAX_MONTHLY_WORD_LIMIT, digits=len(str(MAX_MONTHLY_WORD_LIMIT))),
    )

    if value in ("", "0"):
        return

    save_setting(LIMIT, int(value))

    print(messages["settings_saved"])


def choose_ui_language(messages):
    """Change the interface language."""

    print("\n---")
    print(messages["settings_language_option"])
    print()

    print("1. English")
    print("2. 繁體中文")
    print(messages["common_back"])
    print()

    languages = {
        "1": "en",
        "2": "zh-TW",
    }

    choice = ask_choice(
        messages["common_choose_option"],
        (*languages, "0", ""),
        messages,
    )

    if choice in ("", "0"):
        return

    # Load and save the selected language.
    language = languages[choice]

    updated = load_messages(language)

    save_language(language)

    # Apply the new language immediately.
    messages.clear()
    messages.update(updated)
   
   
def google_translate_direction(messages):
    """Change the source or target language."""

    while True:
        source, target, _ = load_translation_settings()

        unset = messages["settings_unset"]

        print("\n---")
        print(messages["settings_translation_option"])
        print()

        print(f"1. {messages['settings_source']} ({source or unset})")
        print(f"2. {messages['settings_target']} ({target or unset})")

        print()
        print(messages["common_back"])
        print()

        choice = ask_choice(
            messages["common_choose_option"],
            ("1", "2", "0", ""),
            messages,
        )

        if choice in ("", "0"):
            return

        print("\n----")
        print(URLS["lang_url"])

        print()
        print(messages["settings_code_help"])
        print()

        value = ask_until(
            messages["settings_code_prompt"],
            lambda text: (
                text in ("", "0")
                or validate_language_code(text)
            ),
            messages["settings_invalid_code"],
        )

        if value in ("", "0"):
            continue

        setting = SOURCE if choice == "1" else TARGET

        save_setting(setting, value)

        print(messages["settings_saved"])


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

    choices = {"1", "0", ""}

    print(f"1. {action}")

    if has_key:
        print(f"2. {messages['settings_remove_key']}")
        choices.add("2")

    print(messages["common_back"])
    print()

    choice = ask_choice(
        messages["common_choose_option"],
        choices,
        messages,
    )

    if choice == "1":
        enter_api_key(messages)

    elif choice == "2":
        remove_api_key(messages)
        

def open_setting_menu(messages):
    """Show current settings and update them after each action."""

    while True:

        # Reload the current settings.
        try:
            source, target, limit = load_translation_settings()

            has_key = bool(load_api_key())

        except (OSError, UnicodeError):
            print(messages["settings_file_error"])
            return

        # Prepare the setting summaries.
        unset = messages["settings_unset"]

        status = (
            messages["settings_key_set"]
            if has_key
            else unset
        )

        direction = f"{source or unset} > {target or unset}"

        limit_text = limit or messages["settings_limit_reset"]

        # Display the settings menu.
        print("\n--")
        print(messages["menus_home_settings"])
        print()

        print(f"1. {messages['settings_language_option']}")
        print(f"2. {messages['settings_api_key_option']} ({status})")
        print(f"3. {messages['settings_translation_option']} ({direction})")
        print(f"4. {messages['settings_limit']} ({limit_text})")
        print(f"5. {messages['settings_api_guide_option']}")
        print(f"6. {messages['transfer_title']}")

        print()
        print(messages["common_back"])
        print()

        choice = ask_choice(
            messages["common_choose_option"],
            ("1", "2", "3", "4", "5", "6", "0", ""),
            messages,
        )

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
                set_monthly_limit(messages)

            elif choice == "5":
                load_api_guide(messages)

                ask_until(
                    messages["common_press_enter_to_return"],
                    lambda text: text == "",
                    messages["common_invalid_option"],
                )

            elif choice == "6":
                open_transfer_menu(messages)

        except (OSError, UnicodeError):
            print(messages["settings_file_error"])