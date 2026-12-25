from set.helpers.limits import MAX_MONTHLY_WORD_LIMIT
import json
import re

from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from .link import VALIDATE_KEY_URL


def check_limit_input(value):
    """Validate the monthly word limit."""
    if not isinstance(value, str) or len(value) > len(str(MAX_MONTHLY_WORD_LIMIT)):
        return None
    if not value.isascii() or not value.isdecimal():
        return None
    n = int(value)
    return n if 1 <= n <= MAX_MONTHLY_WORD_LIMIT else None


def validate_language_code(value: str) -> bool:
    """Check the format of a translation language code."""

    pattern = r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{1,8})*"

    return bool(re.fullmatch(pattern, value))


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