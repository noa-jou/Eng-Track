from setting.settings import SETTINGS_FILE
import argparse
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError

from card.add.api_translation.batch import run_batch
from card.add.api_translation.single import DB_PATH, translate_word
from data.open import open_database
from setting.settings import (
    load_api_key,
    load_language,
    load_messages,
    load_translation_settings,
)


def demo_translation(entry):
    if entry.line == 4:
        return ""
    if entry.line == 8:
        raise URLError("Simulated connection failure")
    return f"[demo] {entry.text}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    messages = load_messages(load_language())
    source, target, limit = load_translation_settings()

    if args.demo:
        print(messages["batch_demo"])
        with TemporaryDirectory() as folder:
            with closing(open_database(Path(folder) / "demo.sqlite")) as db:
                run_batch(
                    db, args.file, messages, source, target,
                    limit=2000, lookup=demo_translation,
                )
        return

    key = load_api_key()
    if not key or limit is None:
        print(messages["batch_settings_missing"])
        return

    def lookup(entry):
        return translate_word(entry.text, source, target, key)

    with closing(open_database(DB_PATH)) as db:
        run_batch(db, args.file, messages, source, target, limit, lookup,
                  quota_path=SETTINGS_FILE)


if __name__ == "__main__":
    main()