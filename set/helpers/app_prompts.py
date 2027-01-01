from data.helpers.card_validation import card_error
from .app_limits import MAX_WORD_LENGTH


def read_text(prompt, messages, *, retry_prompt=None, reader=None, strip=True):
    """Retry unreadable text without treating it as Enter."""

    while True:

        try:
            value = (reader or input)(prompt)

            # Reject undecodable bytes kept as surrogates.
            value.encode("utf-8")

            return value.strip() if strip else value

        except (UnicodeDecodeError, UnicodeEncodeError):
            print(messages["common_input_error"])
            print()

            if retry_prompt is not None:
                prompt = retry_prompt


def read_card_text(prompt, messages, *, word=False):
    """Validate the current field before trimming or accepting Enter."""

    while True:
        text = read_text(prompt, messages, strip=False)
        # Empty input and 0 are commands. Never trim hidden characters here.
        if word and text.strip(" ") in ("", "0"):
            return text.strip(" ")
        error = card_error(text, word=word)
        if not error:
            return text.strip()
        print(messages[error].format(limit=MAX_WORD_LENGTH))
        print()


def ask_until(messages, prompt, is_valid, error, *, retry_prompt=None):
    """Repeat a prompt until the answer is valid."""

    while True:

        value = read_text(
            prompt,
            messages,
            retry_prompt=retry_prompt,
        )

        if is_valid(value):
            return value

        print(error)
        print()

        if retry_prompt is not None:
            prompt = retry_prompt


def ask_choice(prompt, choices, messages):
    """Read one of the listed options, ignoring letter case."""

    options = {
        str(choice).upper()
        for choice in choices
    }

    value = ask_until(
        messages,
        prompt,
        lambda text: text.upper() in options,
        messages["common_invalid_option"],
        retry_prompt=messages["common_choose_option"],
    )

    return value.upper()


def ask_menu_choice(choices, messages):
    """Return a menu option, or None for 0 or Enter."""

    choice = ask_choice(
        messages["common_choose_option"],
        (*choices, "0", ""),
        messages,
    )

    return None if choice in ("0", "") else choice


def ask_confirm(prompt, messages):
    """Proceed only when the user explicitly confirms."""

    answer = ask_choice(
        prompt,
        ("Y", "YES", "N", "NO", "0", ""),
        messages,
    )

    return answer in ("Y", "YES")