import json
from contextlib import closing
from datetime import datetime
from html import unescape
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from card.add.card_helpers import CardCancelled, ask, card_exists, finish_card
from data.open import DB_PATH, open_database
from setting.settings import (
    load_api_key,
    load_language,
    load_messages,
    load_translation_settings,
)


TRANSLATE_URL = "https://translation.googleapis.com/language/translate/v2"
QUOTAS_URL = "https://console.cloud.google.com/apis/api/translate.googleapis.com/quotas"
BILLING_URL = "https://console.cloud.google.com/billing/reports"


def reserve_word(db, limit):
    """Count one translation attempt if the local monthly limit allows it."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        month = datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m")

        db.execute(
            """
            CREATE TABLE IF NOT EXISTS monthly_translation_words (
                month TEXT PRIMARY KEY,
                words INTEGER NOT NULL CHECK (words >= 0)
            )
            """
        )
        db.execute(
            "INSERT OR IGNORE INTO monthly_translation_words VALUES (?, 0)",
            (month,),
        )
        updated = db.execute(
            """
            UPDATE monthly_translation_words
            SET words = words + 1
            WHERE month = ? AND words < ?
            """,
            (month, limit),
        )
        return updated.rowcount == 1


def translate_word(word, source, target, key):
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
            "X-Goog-Api-Key": key,
        },
        method="POST",
    )

    with urlopen(request, timeout=20) as response:
        data = json.load(response)

    return unescape(data["data"]["translations"][0]["translatedText"])


def main(messages=None):
    if messages is None:
        messages = load_messages(load_language())

    print(messages["add_translate"])
    print(messages["single_intro"])

    source, target, limit = load_translation_settings()
    key = load_api_key()

    if not key or limit is None:
        print(messages["single_settings"])
        return

    print(messages["single_direction"].format(source=source, target=target))
    print(messages["single_limit"].format(limit=limit))
    print(messages["manual_cancel_help"])

    try:
        with closing(open_database(DB_PATH)) as db:
            while True:
                print("\n----")
                word = ask(messages["single_word"])

                if not word or any(character.isspace() for character in word):
                    print(messages["single_one_word"])
                    continue

                if card_exists(db, word):
                    print(messages["manual_duplicate"].format(word=word))
                    continue

                prompt = messages["single_confirm"].format(
                    word=word,
                    count=len(word),
                )
                answer = ask(prompt).casefold()

                while answer not in ("", "n", "no", "y", "yes"):
                    print(messages["single_yes_no"])
                    answer = ask(prompt).casefold()

                if answer not in ("y", "yes"):
                    continue

                if not reserve_word(db, limit):
                    print(messages["single_limit_reached"].format(limit=limit))
                    print(QUOTAS_URL)
                    print(BILLING_URL)
                    return

                try:
                    suggestion = translate_word(word, source, target, key)
                except HTTPError as error:
                    print(messages["single_http_error"].format(code=error.code))
                    return
                except (URLError, TimeoutError):
                    print(messages["single_connection_error"])
                    return

                print(messages["single_suggestion"].format(suggestion=suggestion))
                edited = ask(messages["single_clue"])

                if edited.startswith("+"):
                    clue = suggestion + edited
                else:
                    clue = edited or suggestion

                finish_card(db, word, clue, messages)

    except CardCancelled:
        return


if __name__ == "__main__":
    main()