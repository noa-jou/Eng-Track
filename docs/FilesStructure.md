# Eng-Track file guide

Updated 4 December 2026.

From the project root, run `python3 eng-start.py`. The home menu opens Settings and Create flashcards. Create flashcards offers manual entry, single-word Google translation, and TXT batch translation.

## Menus and settings

| To change… | Open | What it controls |
| --- | --- | --- |
| The home menu | `eng-start.py` | Starts the app, opens Settings or Create flashcards, and reloads the interface language when the user returns. |
| The Create flashcards menu | `card/add/menu.py` | Opens the three creation modes and displays their menu-depth markers. |
| Settings and language loading | `setting/settings.py` | Manages the interface language, API key, translation direction, and local monthly limit. `load_messages()` combines the five files for the selected interface language. |

A line of dashes marks the current depth. The home menu shows `-`, the card menu shows `--`, and each card creation page starts with `---`. Single-word translation shows `----` when it asks for the next word.

## Card creation

| To change… | Open | What it controls |
| --- | --- | --- |
| Manual spelling and clue entry | `card/add/card_manual_entry.py` | `enter_card()` asks for a new spelling and a pre-quiz clue, then calls `finish_card()`. |
| Rules shared by the three creation modes | `card/add/card_helpers.py` | Handles `0` to cancel, difficulty choices, duplicate checks, and saving a new card. `finish_card()` asks for the optional note, difficulty, and related words in both interactive single-card flows. |
| Single-word Google translation | `card/add/api_translation/single.py` | Checks for an existing card, shows the character count, and asks before sending the word. The user can accept the translation, append a clue with `+`, or replace it. This file also contains `translate_word()` and `reserve_word()`, which batch mode uses. |
| TXT file checks and warnings | `card/add/api_translation/txt_review.py` | Reads one entry per line and reports the original line numbers. It identifies repeated entries, existing cards, invalid lines, and entries that need confirmation. |
| TXT batch creation | `card/add/api_translation/batch.py` | `add_from_txt()` asks for the path. `run_batch()` previews the entries, checks the remaining allowance, asks for one difficulty for the batch, and reports created, skipped, failed, or unsent entries. |
| How a card and its related words are written to SQLite | `data/create_card.py` | `create_card()` saves the card and its relationships in one transaction. A related spelling can be saved before it has a card of its own. |

For example, to change what happens when a user enters a related word, open `card_helpers.py`. To change how that relationship is stored, open `data/create_card.py`.

## Interface wording

English messages are in `setting/lang/en/`. Traditional Chinese messages are in `setting/lang/zh/`. The `zh-TW` interface setting loads the `zh/` folder. The Google translation target is configured separately.

| File in each language folder | Contents |
| --- | --- |
| `menus.json` | Home and card menu labels, navigation, and invalid-choice messages. |
| `settings.json` | Settings menus, API key prompts, translation settings, and the Google Cloud guide. |
| `manual.json` | Manual entry and shared card prompts, including notes, difficulty, related words, cancellation, and save confirmation. |
| `single.json` | Single-word translation prompts, request confirmation, translation errors, and clue editing. |
| `batch.json` | TXT path prompts, file checks, warnings, preview, batch difficulty, and results. |

Keep message keys and formatting fields such as `{word}` and `{count}` aligned across both languages. For example, the TXT option in the card menu belongs in `menus.json`, while the prompt asking for the TXT path belongs in `batch.json`.

## Data, quizzes, and transfer

| Path | Purpose |
| --- | --- |
| `data/open.py` | Opens the SQLite database and initialises a new database when needed. |
| `data/schema.sql` | Defines tables, constraints, views, and triggers, including automatic linking when a related spelling gets its own card. |
| `data/transfer.py` | Provides `export_cards()` and `import_cards()` for JSON backup, restore, and merging card data. |
| `quiz/quiz.py` | Contains quiz, retry, scoring, and history logic. |
| `.env` | Stores local settings and the optional Google Cloud API key. Keep this file private. |
| `data/eng-track.sqlite` | Stores the cards, relationships, quiz history, and local translation usage for this copy of Eng-Track. |
| `data/export/` | Holds timestamped JSON card exports. |

## Development checks

Run these commands from the project root.

| Command | What it exercises |
| --- | --- |
| `python3 eng-start.py` | The normal user workflow, including language switching, menu navigation, and the three card creation modes. |
| `python3 -m test.try_batch test/step2-words.txt --demo` | Runs `studying` and `pencil` through batch creation using a temporary database and simulated translations. Choosing `2` should create two Level 2 cards. |
| `python3 -m test.try_batch test/batch-test.txt --demo` | Exercises a longer TXT list. Original line 4 simulates an empty translation and line 8 simulates a connection failure. |

`test/test_schema.py` contains checks for card storage, related words, quiz history, JSON transfer, and TXT validation. `test/try_quiz.py` and `test/try_translation.py` are development scripts. The user-facing translation flows live under `card/add/api_translation/`.

## Other documentation

| Path | Purpose |
| --- | --- |
| `README.md` and `README.zh-TW.md` | Project introductions in English and Traditional Chinese. |
| `docs/Desktop-vs-Terminal.md` | Comparison of the original desktop edition and the terminal edition. |
| `docs/DevelopmentJournal.md` | Dated decisions and test results. |
| `docs/assets/eng-track-logo.png` | Project logo used in the README. |