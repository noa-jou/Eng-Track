import json

from html import unescape
from urllib.request import Request, urlopen

from setting.helpers.dict import TRANSLATE_URL


def translate_word(word, source, target, key):
    """Translate one entry using Google Cloud Translation."""

    payload = {
        "q": word,
        "source": source,
        "target": target,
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
        key,
    )

    with urlopen(request, timeout=20) as response:
        data = json.load(response)

    try:
        translation = (
            data["data"]["translations"][0]["translatedText"]
        )

    except (KeyError, IndexError, TypeError):
        return ""

    if not isinstance(translation, str):
        return ""

    return unescape(translation).strip()