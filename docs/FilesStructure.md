# Eng-Track file guide

This guide describes the terminal edition as of 26 November 2026.

## Where to make a change

| If you want to… | Open | What it does |
| --- | --- | --- |
| Change the Settings menu or first-run defaults | `settings.py` | Creates `.env` on first use and reads or updates the interface language, API key, translation languages, and local monthly word limit. |
| Edit interface wording | `lang/en.json` and `lang/zh-TW.json` | Store the English and Traditional Chinese messages used by Settings. Keep the same message keys in both files. |
| Change manual card entry | `card_entry.py` | `enter_card()` checks for duplicates and asks for the spelling, quiz clue, optional note, difficulty level, and related words. It passes those values to `create_card()`. |
| Change how a card is saved | `cards.py` | `create_card()` saves the card and its related words together, then returns the card ID. |
| Change the single-word translation demo | `try_translation.py` | Reads the translation settings, checks whether a card already exists, asks before sending the word to Google, and lets the user review the hint and save the card. |
| Change how a TXT word list is checked | `word_list.py` | Reviews one entry per line and reports problems using the original line numbers. Duplicate entries and lines over 20 characters block the batch. Entries with punctuation or spaces require confirmation. |
| Change JSON export or import | `card_transfer.py` | `export_cards()` writes cards and related words to JSON. `import_cards()` restores them, merges links for existing cards, and keeps existing hints. An invalid card rolls back the import. |
| Change how Eng-Track opens a database | `database.py` | `open_database()` opens a SQLite connection and sets up a new database when needed. |
| Change how data is stored or words link automatically | `schema.sql` | Defines the tables, constraints, views, and triggers. When `studying` gets its own card, a trigger connects it to a card that already lists it as a related word. |
| Change quizzes, retakes, or statistics | `quiz.py` | Starts quizzes, saves answers, finds missed or unanswered cards for retakes, and counts submitted and correct answers. |
| Change the interactive quiz demo | `try_quiz.py` | Shows the preview, clears the terminal, asks for answers, displays feedback and related words, and offers a level change. |
| Check whether a change preserves existing behaviour | `test_schema.py` | Runs 21 automated tests covering cards, related words, quiz history, scoring, JSON transfer, and TXT validation. |
| Change how a TXT word list is checked | `word_list.py` | Records original line numbers, reports skipped blank lines, and blocks a batch with duplicates, control characters, or entries over 20 characters. It asks for confirmation when entries contain spaces, punctuation, symbols, or no letters. |
| Change how a reviewed TXT list becomes cards | `try_batch.py` | Shows the numbered preview and remaining local allowance, then asks for one level for the whole batch. Each successful lookup creates a card with the translation as its pre-quiz hint. At the end, failed entries are listed by their original line numbers. |

## What you can run today

Run these commands from the project root.

| Command | What to expect |
| --- | --- |
| `python3 settings.py` | Opens Settings and creates `.env` if needed. Saving an API key makes no translation request. |
| `python3 try_translation.py` | Opens the single-word translation demo. With a configured key, you can confirm a real API request and save the result as a card. |
| `python3 try_quiz.py` | Starts the interactive quiz demo with an in-memory database. Each run starts fresh. |
| `python3 test_schema.py` | Runs the automated tests locally. The TXT tests exercise the checker without sending words to Google. |
| `python3 try_batch.py batch-test.txt --demo` | Reviews the TXT file and runs the batch in a temporary database. Original line 4 simulates an empty translation and line 8 simulates a connection failure. Each run starts fresh. |
| `python3 try_batch.py batch-test.txt` | Reviews the file using the real card database. Choose `0` to cancel or choose a level to start Google Translation lookups with your saved key. |

JSON transfer is available through `export_cards()` and `import_cards()` in `card_transfer.py`. To practise the TXT workflow, use `--demo`. The preview shows how many entries will be sent and where each one appeared in the original file.

## Files created on your computer

| File | What it contains |
| --- | --- |
| `.env` | Your local settings and optional API key. A new file starts with an English interface, translation from `en` to `zh-TW`, and a local limit of 2,000 words per month. Keep this file private. |
| `eng-track.sqlite` | The local card database used by the translation demo. The demo prints its path when it starts. |
| `export/eng-track-cards-*.json` | Calling `export_cards(db)` creates the `export/` folder when needed and writes a timestamped card export there. Passing an explicit path saves the file at that location. |

## Documentation and assets

| Path | Purpose |
| --- | --- |
| `README.md` | Introduces Eng-Track in English. |
| `README.zh-TW.md` | Introduces Eng-Track in Traditional Chinese. |
| `docs/Desktop-vs-Terminal.md` | Compares the original desktop edition with the planned terminal edition. |
| `docs/DevelopmentJournal.md` | Records development decisions, local test results, and examples that shaped the app. |
| `docs/FilesStructure.md` | Helps contributors find the file responsible for a particular behaviour. |
| `docs/assets/eng-track-logo.png` | The project icon used in the README. |

Python creates `__pycache__/` automatically when it imports modules. You can ignore that directory when working on the app.