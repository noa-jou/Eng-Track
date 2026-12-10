import json
from contextlib import closing
from html import unescape
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from card.add.card_helpers import CardCancelled, ask, card_exists, finish_card
from data.open import DB_PATH, open_database
from .quota import count_success, remaining_words
from setting.settings import (
    load_api_key,
    load_language,
    load_messages,
    load_translation_settings,
)


TRANSLATE_URL = "https://translation.googleapis.com/language/translate/v2"
QUOTAS_URL = "https://console.cloud.google.com/apis/api/translate.googleapis.com/quotas"
BILLING_URL = "https://console.cloud.google.com/billing/reports"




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
        
    source, target, limit = load_translation_settings()
    key = load_api_key()

    print(messages["add_translate"])
    print()
    print(messages["single_direction"].format(source=source, target=target))
    print(messages["single_limit"].format(limit=remaining_words()))
    

    if not key or limit is None:
        print()
        print(messages["single_settings"])
        return

    print()
    print(messages["single_intro"])
    print(messages["manual_cancel_help"])

    try:
        with closing(open_database(DB_PATH)) as db:
            while True:
                print("\n----")
                word = ask(messages["single_word"])

                if word in ("", "0"):
                    return

                if card_exists(db, word):
                    print()
                    print(messages["manual_duplicate"].format(word=word))
                    continue
                
                prompt = messages["single_confirm"].format(
                    word=word,
                    count=len(word),
                )
                print()
                answer = ask(prompt).casefold()

                while answer not in ("", "n", "no", "y", "yes"):
                    print(messages["single_yes_no"])
                    print()
                    answer = ask(prompt).casefold()

                if answer not in ("y", "yes", ""):
                    continue

                if remaining_words() < 1:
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

                if not suggestion.strip():
                    print(messages["single_empty_translation"])
                    continue

                count_success()
                print()
                print("-----")
                print(messages["single_suggestion"].format(suggestion=suggestion))
                print()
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