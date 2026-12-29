from set.helpers.api_key import load_api_key
from set.helpers.google_display import (
    show_limit_notice,
    show_remaining,
    show_translation_header,
)
from set.helpers.monthly_usage import remaining_words

from .google_api import Translator


def prepare_translation(messages, title):
    """Prepare the translator and display the settings once."""

    try:
        translator = Translator()

        if not load_api_key():
            notice = messages["settings_key_missing"]

        elif not translator.source:
            notice = messages["settings_source_missing"]

        elif not translator.target:
            notice = messages["settings_target_missing"]

        elif not translator.limit:
            notice = messages["settings_limit_missing"]

        else:
            remain = remaining_words()

            if remain > 0:
                show_translation_header(
                    title, translator, remain, messages
                )
                return translator

            print("\n---")

            show_limit_notice(
                messages["settings_limit_reached"].format(
                    limit=translator.limit
                )
            )

            return None

    except (OSError, ValueError):
        notice = messages["settings_file_error"]

    print("\n---")
    print(notice)

    return None


def check_allowance(messages, count=1):
    """Check the current balance. Pass None for a silent check."""

    remain = remaining_words()

    if messages is not None:
        show_remaining(remain, messages)

    return 0 < count <= remain