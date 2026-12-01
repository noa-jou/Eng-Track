# Eng-Track file guide

Updated 1 December 2026.

## Start the app

From the project root, run:

    python3 eng-start.py

The home menu opens Settings or Create flashcards. The card menu offers manual entry, single-word translation, and TXT batch translation.

## Where to make a change

| To change… | Open | What it handles |
| --- | --- | --- |
| The home menu or card menu | `eng-start.py` | Connects menu choices to Settings and the three card-entry flows. Reloads the interface language after returning from Settings. |
| Settings | `setting/settings.py` | Manages the interface language, optional API key, translation languages, and local monthly word limit. |
| English or Traditional Chinese wording | `setting/lang/en.json`, `setting/lang/zh-TW.json` | Keep matching message keys in both files. The home menu, Settings, and manual card entry use these files. |
| Manual card entry | `card/add/card_entry.py` | Checks for duplicates, asks for hints, level, and related words, and passes the finished card to `create_card()`. Entering `0` cancels the unfinished card. |
| Saving a card and its related words | `card/add/cards.py` | `create_card()` saves the card and its related words together. |
| TXT file validation | `card/add/word_list.py` | Checks entries before lookup and reports problems using the original line numbers. |
| Single-word translation | `test/try_translation.py` | Runs the single-word entry flow and provides the Google lookup function, monthly allowance counter, and card database path. |
| TXT batch creation | `test/try_batch.py` | `run_batch()` previews the list, asks for one level, saves successful entries, and reports failures. |
| Opening a database | `data/open.py` | `open_database()` opens an Eng-Track database and applies `data/schema.sql` when creating one. |
| Tables and automatic word links | `data/schema.sql` | Defines the tables, views, and triggers. A related spelling becomes a two-way link when its card is created. |
| JSON export and import | `data/transfer.py` | Exports cards and related words. On import, an existing card keeps its filled hints, gains missing hints and links, and takes the higher level. |
| Quiz logic and history | `quiz/quiz.py` | Creates quizzes, records results, identifies missed or unanswered words, and calculates performance. |

## Data and tests

| Path | Contents |
| --- | --- |
| `data/eng-track.sqlite` | The card database used by the app. |
| `data/export/` | Default location for timestamped JSON card exports. |
| `test/test_schema.py` | Automated tests for the database, word links, quiz history, JSON transfer, and TXT validation. |
| `test/try_quiz.py` | Interactive quiz demo. |
| `test/batch-test.txt` | Sample input for the TXT batch demo. |
| `test/step1.sqlite`, `test/step2-words.txt` | Local data used to check automatic linking after batch creation. |
| `test/restore-*/`, `test/merge-*/` | Local databases and JSON files from restore and merge checks. |

The current home menu imports `test/try_translation.py` and `test/try_batch.py`. Both are still needed to run the app. Move their app code into `card/add/translation/` and update the imports before leaving `test/` out of a release.

## Documentation

| Path | Purpose |
| --- | --- |
| `README.md`, `README.zh-TW.md` | Project introductions in English and Traditional Chinese. |
| `docs/Desktop-vs-Terminal.md` | Comparison of the original desktop app and the terminal edition. |
| `docs/DevelopmentJournal.md` | Development decisions and results verified during each work session. |
| `docs/FilesStructure.md` | This guide. |
| `docs/assets/eng-track-logo.png` | Project logo. |