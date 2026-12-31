from .helpers import app_env
from .helpers.api_key import enter_api_key, load_api_key, remove_api_key
from .helpers.google_urls import URLS
from .helpers.google_display import show_api_guide, show_limit_notice
from .helpers.app_limits import MAX_MONTHLY_WORD_LIMIT
from .helpers.monthly_usage import monthly_balance
from .helpers.app_prompts import ask_menu_choice, ask_until
from .helpers.translation_settings import (
    check_limit_input,
    load_translation_settings,
    validate_language_code,
)
from .helpers.ui_language import load_messages, save_language
from .card_transfer_menu import open_transfer_menu


def set_monthly_limit(messages):
    """Change the local limit without resetting this month's usage."""

    try:
        used, remain = monthly_balance()

    except (OSError, ValueError):
        print(messages["common_settings_error"])
        return

    print("\n---")
    print(messages["settings_limit"])
    print()

    if remain is None:
        print(messages["settings_limit_needs_reset"])
    else:
        print(messages["settings_remaining_words"].format(
            used=used, count=remain
        ))

    print()

    # Display billing information.
    show_limit_notice(messages["settings_billing_note"])

    print()
    print(messages["settings_limit_help"].format(limit=MAX_MONTHLY_WORD_LIMIT))
    if remain is None:
        print(messages["common_back"])
    else:
        print(messages["settings_keep_limit"])
    print()

    # Read and validate the new limit.
    value = ask_until(
        messages,
        messages["settings_limit_prompt"],
        lambda text: (
            text in ("", "0")
            or check_limit_input(text) is not None
        ),
        messages["settings_invalid_limit"].format(limit=MAX_MONTHLY_WORD_LIMIT, digits=len(str(MAX_MONTHLY_WORD_LIMIT))),
    )

    if value in ("", "0"):
        return

    if int(value) == check_limit_input(app_env.read_setting(app_env.LIMIT)):
        return

    app_env.save_setting(app_env.LIMIT, int(value))

    print(messages["common_changes_saved"])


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

    choice = ask_menu_choice(languages, messages)

    if choice is None:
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

        choice = ask_menu_choice(("1", "2"), messages)

        if choice is None:
            return

        print("\n----")
        print(URLS["lang_url"])

        print()
        print(messages["settings_code_help"])
        print()

        value = ask_until(
            messages,
            messages["settings_code_prompt"],
            lambda text: (
                text in ("", "0")
                or validate_language_code(text)
            ),
            messages["settings_invalid_code"],
        )

        if value in ("", "0"):
            continue

        setting = app_env.SOURCE if choice == "1" else app_env.TARGET

        if value == app_env.read_setting(setting):
            continue

        app_env.save_setting(setting, value)

        print(messages["common_changes_saved"])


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
        print(messages["settings_key_help"])
        print()

    action = (
        messages["settings_replace_key"]
        if has_key
        else messages["settings_add_key"]
    )

    choices = {"1"}

    print(f"1. {action}")

    if has_key:
        print(f"2. {messages['settings_remove_key']}")
        choices.add("2")

    print(messages["common_back"])
    print()

    choice = ask_menu_choice(choices, messages)

    if choice == "1":
        enter_api_key(messages)

    elif choice == "2":
        remove_api_key(messages)
        

def open_api_guide(messages):
    """Show the guide and wait for 0 or Enter."""

    show_api_guide(messages)
    print(messages["common_back"])
    print()
    ask_menu_choice((), messages)


def open_setting_menu(messages):
    """Show current settings and update them after each action."""

    actions = {
        "1": choose_ui_language,
        "2": open_api_guide,
        "3": google_api_key,
        "4": google_translate_direction,
        "5": set_monthly_limit,
        "6": open_transfer_menu,
    }

    while True:

        # Reload the current settings.
        try:
            source, target, limit = load_translation_settings()

            has_key = bool(load_api_key())

        except (OSError, UnicodeError):
            print(messages["common_settings_error"])
            return

        # Prepare the setting summaries.
        unset = messages["settings_unset"]

        status = (
            messages["settings_key_set"]
            if has_key
            else unset
        )

        direction = f"{source or unset} → {target or unset}"

        # Format the monthly word limit.
        if limit is None:
            limit_text = messages["settings_limit_reset"]

        elif limit == 1:
            limit_text = messages["settings_limit_one"]

        else:
            limit_text = messages["settings_limit_words"].format(
                count=limit
            )

        # Display the settings menu.
        print("\n--")
        print(messages["menus_home_settings"])
        print()

        print(f"1. {messages['settings_language_option']}")
        print(f"2. {messages['settings_api_guide_option']}")

        # Display options with their current values.
        for number, key, value in (
            (3, "settings_api_key_option", status),
            (4, "settings_translation_option", direction),
            (5, "settings_limit", limit_text),
        ):
            summary = messages["settings_summary"].format(
                label=messages[key],
                value=value,
            )

            print(f"{number}. {summary}")

        print(f"6. {messages['transfer_title']}")
        print()
        print(messages["common_back"])
        print()

        choice = ask_menu_choice(actions, messages)

        if choice is None:
            return

        try:
            actions[choice](messages)

        except (OSError, UnicodeError):
            print(messages["common_settings_error"])