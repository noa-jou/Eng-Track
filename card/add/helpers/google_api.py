import json

from html import unescape
from urllib.request import Request, urlopen

from set.helpers.google_urls import TRANSLATE_URL

from set.helpers.api_key import load_api_key
from set.helpers.translation_settings import load_translation_settings


class MissingAPIKeyError(Exception):
    """No Google Cloud Translation API key is available."""


class Translator:
    """Manage translation settings and Google API requests."""

    def __init__(self):
        self.source, self.target, self.limit = load_translation_settings()
        self._key = None

    def translate_word(self, word):
        """Translate one entry using Google Cloud Translation."""

        # Load the API key only when first needed.
        if self._key is None:
            self._key = load_api_key()

            if not self._key:
                raise MissingAPIKeyError

        payload = {
            "q": word,
            "source": self.source,
            "target": self.target,
            "format": "text",
        }

        request = Request(
            TRANSLATE_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
            },
            method="POST",
        )

        request.add_unredirected_header(
            "X-Goog-Api-Key",
            self._key,
        )

        with urlopen(request, timeout=20) as response:
            data = json.load(response)

        try:
            text = data["data"]["translations"][0]["translatedText"]

        except (KeyError, IndexError, TypeError):
            return ""

        if not isinstance(text, str):
            return ""

        # Whitespace alone is not a translation. Preserve controls in
        # nonempty replies for the usual card validation.
        text = unescape(text).strip(" ")
        return text if text.strip() else ""