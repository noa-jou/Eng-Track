"""Run Eng-Track with disposable data and offline Google responses."""

import argparse
import json
import runpy
import shutil
import sys

from contextlib import chdir, closing
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError


ROOT = Path(__file__).resolve().parents[1]


def offline(request, **kwargs):
    """Accept only the demo key and simulate both Google endpoints."""

    if request.get_header("X-goog-api-key") != "demo":
        raise HTTPError(
            request.full_url,
            401,
            "Invalid demo key",
            {},
            None,
        )

    # Simulate API key validation.
    if request.data is None:
        data = {
            "languages": [
                {"language": "en"}
            ]
        }

    # Simulate a translation response.
    else:
        word = json.loads(request.data)["q"]

        text = {
            "apple": "蘋果",
            "quote": '"test"',
        }.get(word, f"Demo {word}")

        data = {
            "translations": [
                {"translatedText": text}
            ]
        }

    return BytesIO(
        json.dumps({"data": data}).encode()
    )


def prepare(root, args):
    """Copy only source files, language files and the schema."""

    # Exclude personal settings, databases and exported files.
    for pattern in (
        "eng-start.py",
        "dev_tools/preview.py",
        "data/schema.sql",
        "data/helpers/*.py",
        "card/**/*.py",
        "quiz/**/*.py",
        "stats/**/*.py",
        "set/**/*.py",
        "set/lang/*/*.json",
    ):
        for src in ROOT.glob(pattern):

            dst = root / src.relative_to(ROOT)

            dst.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            shutil.copyfile(src, dst)

    # Create temporary settings.
    lang = "zh-TW" if args.lang == "zh" else "en"

    settings = (
        f"ENG_TRACK_LANGUAGE={lang}\n"
        "GOOGLE_CLOUD_TRANSLATION_API_KEY=demo\n"
    )

    if args.bad_limit:
        settings += "ENG_TRACK_MONTHLY_API_TRANS_WORD_LIMIT=abc\n"

    (root / ".env").write_text(
        settings,
        encoding="utf-8",
    )

    # Prepare sample import files.
    folder = root / "data/import"
    folder.mkdir()

    (folder / "batch.txt").write_text(
        "apple\n\n123\napple\nquote\ngood luck\npear\n",
        encoding="utf-8",
    )

    # A TXT file with invalid UTF-8 encoding.
    (folder / "invalid.txt").write_bytes(
        b"\xff\xfeA\x00"
    )

    # A JSON file containing only an invalid card.
    (folder / "invalid.json").write_text(
        json.dumps({
            "format": "eng-track-cards",
            "version": 1,
            "cards": [
                {"spelling": "0"}
            ],
        }),
        encoding="utf-8",
    )


def seed():
    """Add sample cards, quizzes and one quiz with a deleted card."""

    from data.helpers.create_card import create_card
    from data.helpers.manage_cards import delete_card
    from data.helpers.open_db import open_database
    from data.helpers.quiz_history import start_quiz
    from dev_tools.preview import sample_data

    with closing(open_database()) as db:

        # Reuse the preview samples.
        sample_data(db)

        # Create a quiz whose only card has been deleted.
        card = create_card(
            db,
            "removed",
            "demo",
            1,
        )

        start_quiz(db, [card])

        delete_card(db, card)


def main():
    """Start the interactive app inside a temporary project."""

    parser = argparse.ArgumentParser(
        description=__doc__
    )

    parser.add_argument(
        "lang",
        choices=("zh", "en"),
        nargs="?",
        default="zh",
    )

    parser.add_argument(
        "--empty",
        action="store_true",
    )

    parser.add_argument(
        "--bad-limit",
        action="store_true",
    )

    args = parser.parse_args()

    # Remove the temporary project automatically on exit.
    with (
        TemporaryDirectory(prefix="eng-track-") as tmp,
        chdir(tmp),
    ):
        root = Path.cwd()

        prepare(root, args)

        print(f"[Sandbox] {root}")

        if args.lang == "zh":
            print(
                "離線測試，金鑰請用 demo。"
                "離開後會刪除測試資料及匯出檔。"
            )
        else:
            print(
                "Offline. Use key 'demo' only. "
                "Test data and exports vanish on exit."
            )

        # Patch before importing any application modules.
        with (
            patch.object(
                sys,
                "path",
                [str(root), *sys.path],
            ),
            patch("urllib.request.urlopen", offline),
        ):
            from set.helpers.app_env import PROJECT_DIR
            from data.helpers.open_db import DATA_DIR

            # Verify that the application uses temporary paths.
            if (
                PROJECT_DIR != root
                or DATA_DIR != root / "data"
            ):
                raise RuntimeError(
                    "Sandbox path mismatch."
                )

            if not args.empty:
                seed()

            runpy.run_path(
                "eng-start.py",
                run_name="__main__",
            )


if __name__ == "__main__":
    main()