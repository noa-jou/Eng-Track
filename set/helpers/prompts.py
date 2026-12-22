def ask_until(prompt, is_valid, error, *, retry_prompt=None):
    """Keep asking until the input passes validation."""

    while True:
        value = input(prompt).strip()

        if is_valid(value):
            return value

        print(error)

        if retry_prompt is not None:
            prompt = retry_prompt


def ask_choice(prompt, choices, messages):
    """Read one of the listed options, ignoring letter case."""

    options = {
        str(choice).upper()
        for choice in choices
    }

    value = ask_until(
        prompt,
        lambda text: text.upper() in options,
        messages["common_invalid_option"],
        retry_prompt=messages["common_choose_option"],
    )

    return value.upper()