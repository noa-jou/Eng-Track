from contextlib import closing
from http.client import HTTPException
from pathlib import Path
from urllib.error import URLError

from card.add.card_helpers import (
    CardCancelled,
    ask,
    ask_level,
    card_exists,
    save_new_card,
)
from data.open import DB_PATH, open_database
from setting.settings import SETTINGS_FILE, load_api_key, load_translation_settings

from .quota import count_success, remaining_words
from .single import BILLING_URL, translate_word
from .txt_review import inspect_word_list, review_word_list, show_entries


def add_from_txt(messages):
    source, target, limit = load_translation_settings()
    key = load_api_key()

    if not key or limit is None:
        print(messages["batch_settings_missing"])
        return

    print(messages["batch_file_intro"])

    try:
        path_text = ask(messages["batch_path_prompt"])
        while not path_text:
            path_text = ask(messages["batch_path_prompt"])
    except CardCancelled:
        return

    def lookup(entry):
        return translate_word(entry.text, source, target, key)

    with closing(open_database(DB_PATH)) as db:
        run_batch(
            db,
            Path(path_text).expanduser(),
            messages,
            source,
            target,
            limit,
            lookup,
            quota_path=SETTINGS_FILE,
        )




def run_batch(db, path, messages, source, target, limit, lookup, *, quota_path=None):
    try:
        report = inspect_word_list(path, db)
    except (OSError, UnicodeError) as error:
        print(messages["batch_file_error"].format(error=error))
        return

    entries = review_word_list(report, messages)
    if not entries:
        return

    title = messages["batch_preview"].format(
        count=len(entries),
        source=source,
        target=target,
    )
    print(f"\n{title}")

    for number, entry in enumerate(entries, start=1):
        print(
            messages["batch_preview_item"].format(
                number=number,
                text=entry.text,
                line=entry.line,
            )
        )

    # Offline demos keep their allowance in memory.
    remaining = limit if quota_path is None else remaining_words(quota_path)
    print(messages["batch_remaining"].format(count=remaining))

    if len(entries) > remaining:
        print(messages["batch_limit"])
        print(BILLING_URL)
        return

    try:
        level = ask_level(messages["batch_level"], messages["batch_level"])
    except CardCancelled:
        print(messages["batch_cancelled"])
        return

    created = 0
    failed = []
    skipped = []
    unsent = []

    for index, entry in enumerate(entries):
        # A card may have been created after the preview.
        if card_exists(db, entry.text):
            skipped.append(entry)
            continue

        if quota_path is not None:
            remaining = remaining_words(quota_path)
        if remaining < 1:
            unsent = entries[index:]
            break

        try:
            translation = lookup(entry)
        except (
            URLError,
            OSError,
            HTTPException,
            ValueError,
            KeyError,
            IndexError,
            TypeError,
        ):
            failed.append(entry)
            continue

        if not isinstance(translation, str) or not translation.strip():
            failed.append(entry)
            continue

        if quota_path is None:
            remaining -= 1
        else:
            count_success(quota_path)
            remaining = remaining_words(quota_path)

        card_id = save_new_card(db, entry.text, translation.strip(), level)
        if card_id is None:
            skipped.append(entry)
        else:
            created += 1

    print(messages["batch_summary"].format(count=created, level=level))
    print(messages["batch_remaining"].format(count=remaining))
    show_entries(messages["batch_failed"], failed)
    show_entries(messages["batch_skipped"], skipped)

    if unsent:
        show_entries(messages["batch_unsent"], unsent)
        print(messages["batch_limit"])
        print(BILLING_URL)