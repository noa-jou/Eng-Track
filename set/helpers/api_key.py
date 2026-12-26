import json
import re
from getpass import getpass
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from . import app_env
from .google_urls import VALIDATE_KEY_URL
from .app_prompts import ask_confirm, read_text


def load_api_key():
    """Load the saved Google Cloud Translation API key."""

    return app_env.read_setting(app_env.API_KEY_SETTING) or None


def validate_api_key(api_key: str) -> str:
    """Check whether an API key can access Google Cloud Translation."""

    api_key = api_key.strip()

    # Reject empty keys and invalid characters.
    if not re.fullmatch(r"[A-Za-z0-9_-]+", api_key):
        return "settings_key_invalid_format"

    request = Request(
        VALIDATE_KEY_URL,
        method="GET",
    )

    # Do not forward the API key during redirects.
    request.add_unredirected_header(
        "X-Goog-Api-Key",
        api_key,
    )

    try:
        with urlopen(request, timeout=5) as response:
            result = json.load(response)

        languages = result.get("data", {}).get("languages")

        if (
            isinstance(languages, list)
            and languages
            and all(
                isinstance(item, dict)
                and isinstance(item.get("language"), str)
                and item["language"].strip()
                for item in languages
            )
        ):
            return "settings_key_valid"

        return "settings_key_unknown_error"

    except HTTPError as error:
        if error.code in (400, 401):
            return "settings_key_invalid"

        if error.code == 403:
            return "settings_key_access_denied"

        if error.code == 429:
            return "settings_key_quota_exceeded"

        if error.code >= 500:
            return "settings_key_server_error"

        return "settings_key_unknown_error"

    except (OSError, HTTPException):
        return "settings_key_network_error"

    except (ValueError, AttributeError):
        return "settings_key_unknown_error"


def enter_api_key(messages):
    """Validate a new API key before saving it."""

    print("\n----")

    key = read_text(messages["settings_enter_key"], messages, reader=getpass)

    if key in ("", "0"):
        return

    print()
    print(messages["settings_key_checking"])

    result = validate_api_key(key)

    print(messages[result])

    if result != "settings_key_valid":
        print(messages["settings_key_unsaved"])
        return

    try:
        app_env.save_setting(app_env.API_KEY_SETTING, key)

    except (OSError, UnicodeError):
        print(messages["settings_key_save_error"])
        print(messages["settings_key_unsaved"])
        return

    print(messages["settings_key_saved"])


def remove_api_key(messages):
    """Remove the saved API key after confirmation."""

    print("\n----")
    print(messages["settings_remove_key_confirm"])
    print()

    if ask_confirm(messages["common_choose_option"], messages):

        app_env.save_setting(app_env.API_KEY_SETTING, None)

        print(messages["settings_key_removed"])
