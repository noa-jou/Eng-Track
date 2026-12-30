from set.helpers.app_prompts import ask_until


def ask_number(messages, low, high, default=None):
    """Read a quiz size or a difficulty quota."""

    def valid(text):
        """Check the permitted number range."""

        if not text:
            return True

        if not (
            len(text) <= max(2, len(str(high)))
            and text.isascii()
            and text.isdigit()
        ):
            return False

        number = int(text)

        return number == 0 or low <= number <= high

    answer = ask_until(
        messages,
        messages["common_choose_option"],
        valid,
        messages["quiz_range"].format(
            low=low,
            high=high,
        ),
    )

    if not answer:
        return default

    number = int(answer)

    if number == 0 and low > 0:
        return None

    return number