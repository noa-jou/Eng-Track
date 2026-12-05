# Eng-Track file guide

Updated 5 December 2026.

From the project root, run `python3 eng-start.py`. The home menu opens Settings, Create flashcards, Edit flashcards, and Spelling quiz.

## Menus and settings

| To change… | Open | What it controls |
| --- | --- | --- |
| The home menu | `eng-start.py` | Starts the app, opens each feature, and reloads the interface language when the user returns. |
| The Create flashcards menu | `card/add/menu.py` | Opens manual entry, single-word Google translation, or TXT batch translation. |
| Settings and language loading | `setting/settings.py` | Manages the interface language, API key, translation direction, and monthly word limit. `load_messages()` brings together the message files for the selected language. |

A line of dashes marks the current depth. The home menu shows `-`. Feature menus show `--`. Within quiz setup, each selection stage starts with `---`, and the final preview starts with `----`.

## Creating flashcards

| To change… | Open | What it controls |
| --- | --- | --- |
| Manual spelling and clue entry | `card/add/card_manual_entry.py` | `enter_card()` asks for the spelling and pre-quiz clue, then calls `finish_card()`. |
| Shared card-entry rules | `card/add/card_helpers.py` | Handles cancellation, difficulty choices, duplicate checks, and saving. `finish_card()` collects the optional note, difficulty, and related words for manual and single-word entry. |
| Single-word Google translation | `card/add/api_translation/single.py` | Shows the character count and asks before sending a word. The user can keep the translation, append a clue with `+`, or replace it. Batch mode also uses `translate_word()`. |
| Monthly API allowance | `card/add/api_translation/quota.py` | Calculates the remaining allowance from the configured limit and the current month's successful translations. Single-word and batch translation share this count. |
| TXT file checks | `card/add/api_translation/txt_review.py` | Reads one entry per line. Reports original line numbers, duplicates, existing cards, invalid lines, and entries needing confirmation. |
| TXT batch creation | `card/add/api_translation/batch.py` | `add_from_txt()` asks for the path. `run_batch()` previews the entries, checks the allowance, asks for one difficulty, and reports the results. |
| Saving a card and its links | `data/create_card.py` | `create_card()` saves the card and its relationships in one transaction. A related spelling can be saved before it has its own card. |

## Finding and editing flashcards

| To change… | Open | What it controls |
| --- | --- | --- |
| Card searches | `data/find_cards.py` | Finds cards by spelling, hint, related word, or creation date. A date can be a year, month, or day (`YYYY`, `YYYYMM`, or `YYYYMMDD`). |
| Browsing and editing | `card/edit/menu.py` | Shows up to nine cards per page. Selecting a card opens its numbered fields. The user can edit a field, manage related words, or confirm deletion of the card. |

## Spelling quizzes

| To change… | Open | What it controls |
| --- | --- | --- |
| The questions asked before a quiz | `quiz/new_quiz.py` | Asks for the quiz size, optional difficulty counts, and any words the user wants to pick. It then asks about age and practice frequency for the places still open. |
| Which cards fill the quiz | `data/quiz_selection.py` | Looks up the available cards and selects a set of distinct words using the user's chosen cards, difficulty counts, and preferences. |
| The preview and the quiz itself | `quiz/session.py` | `run_quiz()` previews the words, starts the attempt, presents each clue, records answers, offers a difficulty change, and displays the results. A retry can use the same session with a source quiz ID. |
| Saved attempts and results | `data/quiz_history.py` | Starts a quiz, records submitted answers, reads results, and retrieves missed or unanswered words. A retry gets its own ID linked to the original quiz. |

For example, to change **when** the quiz asks about older cards, open `quiz/new_quiz.py`. To change **how** that preference affects the draw, open `data/quiz_selection.py`.

The retry history and shared session have been tested together. Home-menu option 5, where the user will find an earlier quiz and choose what to retake, is the next feature to build.

## Interface wording

English messages live in `setting/lang/en/`. Traditional Chinese messages live in `setting/lang/zh/`. The `zh-TW` interface setting selects the `zh/` folder. The Google translation target is configured separately.

| File in each language folder | Contents |
| --- | --- |
| `menus.json` | Home and card menu labels, navigation, and invalid-choice messages. |
| `settings.json` | Settings menus, API key prompts, translation settings, and the Google Cloud guide. |
| `manual.json` | Manual entry and shared prompts for notes, difficulty, related words, cancellation, and saving. |
| `single.json` | Single-word translation, request confirmation, remaining allowance, errors, and clue editing. |
| `batch.json` | TXT paths, file checks, warnings, preview, allowance, batch difficulty, and results. |
| `edit.json` | Card search, result pages, editable fields, related-word actions, and deletion. |
| `quiz.json` | Quiz size, difficulty, word selection, random preferences, preview, questions, feedback, and results. |

Keep message keys and placeholders such as `{word}` and `{count}` aligned across both languages. Use `\n` to put a question and its choices on separate lines when a prompt would otherwise wrap awkwardly.

## Storage and transfer

| Path | Purpose |
| --- | --- |
| `data/open.py` | Opens the SQLite database and initialises a new one when needed. |
| `data/schema.sql` | Defines tables, constraints, views, and triggers. This includes linking a related spelling when it gets its own card. |
| `data/eng-track.sqlite` | Stores flashcards, relationships, quiz attempts, and results. |
| `.env` | Stores local settings and the optional API key. The remaining translation allowance is `ENG_TRACK_MONTHLY_API_TRANS_WORD_LIMIT` minus the current month's `ENG_TRACK_MONTHLY_API_USED_WORD_YYYYMM`. Only successful translations count. Keep this file private. |
| `data/transfer.py` | Provides `export_cards()` and `import_cards()` for JSON backup, restore, and merging card data. |
| `data/export/` | Holds timestamped JSON card exports. |

## Development checks

Run these commands from the project root.

| Command | What it exercises |
| --- | --- |
| `python3 eng-start.py` | The normal user workflow. Choose `4` to set up and take a spelling quiz. |
| `python3 -m unittest -v test.test_edit_cards` | Nine-card pagination, selection on later pages, deletion confirmation, and preservation of related spellings and quiz history. |
| `python3 -m test.try_batch test/step2-words.txt --demo` | Creates cards for `studying` and `pencil` in a temporary database using simulated translations. |
| `python3 -m test.try_batch test/batch-test.txt --demo` | Exercises a longer TXT list. Line 4 simulates an empty translation and line 8 a connection failure. |

`test/test_schema.py` covers card storage, related words, quiz history, JSON transfer, and TXT validation. `test/try_quiz.py` and `test/try_translation.py` are development scripts.

## Other documentation

| Path | Purpose |
| --- | --- |
| `README.md` and `README.zh-TW.md` | Project introductions in English and Traditional Chinese. |
| `docs/Desktop-vs-Terminal.md` | Comparison of the original desktop edition and the terminal edition. |
| `docs/DevelopmentJournal.md` | Dated design decisions and test results. |
| `docs/assets/eng-track-logo.png` | Project logo used in the README. |