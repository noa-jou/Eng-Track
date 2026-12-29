from set.helpers.api_key import load_api_key
from set.helpers.google_display import show_limit_notice, show_remaining
from set.helpers.monthly_usage import remaining_words
from set.helpers.translation_settings import load_translation_settings


def check_translation_settings(messages) -> bool:
    """Check whether the translation settings are ready."""

    try:
        source, target, limit = load_translation_settings()

        if not load_api_key():
            notice = messages["settings_key_missing"]

        elif not source:
            notice = messages["settings_source_missing"]

        elif not target:
            notice = messages["settings_target_missing"]

        elif not limit:
            notice = messages["settings_limit_missing"]

        elif remaining_words() < 1:
            print("\n---")

            show_limit_notice(
                messages["settings_limit_reached"].format(
                    limit=limit
                )
            )

            return False

        else:
            return True

    except (OSError, ValueError):
        notice = messages["settings_file_error"]

    print("\n---")
    print(notice)

    return False


def single_limit_reached(messages):
    """Stop single-card translation when the monthly allowance runs out."""

    if remaining_words() > 0:
        return False

    show_remaining(0, messages)
    show_limit_notice(messages["common_limit_warning"])
    return True
