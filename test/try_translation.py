from contextlib import closing
from datetime import datetime
from html import unescape
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from data.open import open_database
from setting.settings import load_api_key, load_translation_settings


DB_PATH = Path(__file__).resolve().parents[1] / "data" / "eng-track.sqlite"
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


def main():
    source, target, limit = load_translation_settings()
    key = load_api_key()

    if not key or limit is None:
        print("Open Settings and check your API key and monthly word limit.")
        return

    print(f"Translation: {source} → {target}")
    print(f"Local monthly limit: {limit} words")
    print(f"Card database: {DB_PATH}")

    with closing(open_database(DB_PATH)) as db:
        while True:
            word = input("\nWord to translate (Enter to finish): ").strip()
            if not word:
                return
            if any(character.isspace() for character in word):
                print("Please enter one word at a time.")
                continue

            existing = db.execute(
                "SELECT 1 FROM cards WHERE spelling = ? COLLATE NOCASE",
                (word,),
            ).fetchone()
            if existing:
                print(f"You already have a card for '{word}'.")
                continue

            answer = input(
                f"Send '{word}' to Google ({len(word)} characters)? [y/N]: "
            ).strip().lower()
            if answer not in ("y", "yes"):
                continue

            if not reserve_word(db, limit):
                print(f"You have reached your local limit of {limit} words.")
                print("Check Google Cloud before raising your limit in Settings.")
                print(QUOTAS_URL)
                print(BILLING_URL)
                return

            try:
                suggestion = translate_word(word, source, target, key)
            except HTTPError as error:
                print(f"Google returned HTTP {error.code}: {error.reason}.")
                return
            except (URLError, TimeoutError):
                print("Could not confirm a response from Google. Check your connection.")
                return

            print(f"Suggested pre-quiz hint: {suggestion}")
            edited = input("Press Enter to keep it, or type your own hint: ").strip()
            clue = edited or suggestion
            note = input("Post-answer hint (Enter to skip): ").strip() or None

            while True:
                level = input("Spelling level (1 = Easy, 2 = Medium, 3 = Hard): ").strip()
                if level in ("1", "2", "3"):
                    break

            with db:
                saved = db.execute(
                    """
                    INSERT INTO cards (spelling, pre_quiz_hint, post_answer_hint, level)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(spelling) DO NOTHING
                    """,
                    (word, clue, note, int(level)),
                )
            if saved.rowcount:
                print(f"Saved '{word}'.")
            else:
                print(f"A card for '{word}' already exists.")


if __name__ == "__main__":
    main()