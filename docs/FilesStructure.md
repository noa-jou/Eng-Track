# Eng-Track file structure

Updated 12 December 2026.

## Project root

| File | Purpose |
| --- | --- |
| `eng-start.py` | Application entry point and home menu. |
| `README.md` | English project overview. |
| `README.zh-TW.md` | Traditional Chinese project overview. |
| `.gitignore` | Git exclusion rules. |
| `.env` | Local preferences, API key, translation settings, and monthly usage counters. |

## `card/`

### `card/add/`

| File | Purpose |
| --- | --- |
| `menu.py` | Flashcard creation menu. |
| `manual_entry.py` | Manual flashcard creation. |

### `card/add/helpers/`

| File | Purpose |
| --- | --- |
| `api.py` | Google Cloud Translation requests and the `Translator` class. |
| `check.py` | Duplicate flashcard checks and translation setting validation. |
| `save.py` | Shared input handling, cancellation, difficulty selection, and flashcard saving. |
| `txt.py` | TXT parsing, entry validation, duplicate detection, and inspection reports. |

### `card/add/api_translation/`

| File | Purpose |
| --- | --- |
| `single.py` | Single-word translation and interactive flashcard creation. |
| `batch.py` | TXT batch translation, allowance checks, and result summaries. |

### `card/edit/`

| File | Purpose |
| --- | --- |
| `menu.py` | Flashcard search, pagination, editing, relationship management, and deletion. |

## `data/`

| File | Purpose |
| --- | --- |
| `open.py` | Database connections, initialisation, schema version checks, and Unicode NFC normalisation. |
| `schema.sql` | SQLite tables, indexes, constraints, views, and triggers. |
| `create_card.py` | Transactional insertion of flashcards and related words. |
| `find_cards.py` | Flashcard searches, retrieval, updates, relationship changes, and deletion. |
| `quiz_selection.py` | Quiz question selection and filtering. |
| `quiz_history.py` | Quiz attempts, answer records, results, and retry relationships. |
| `find_quizzes.py` | Quiz history searches and result counts. |
| `statistics.py` | Overall and daily statistics calculations. |
| `transfer.py` | JSON export, import, restoration, and merging. |

### Local data and output

| Path | Purpose |
| --- | --- |
| `eng-track.sqlite` | Local SQLite database. |
| `export/` | Exported flashcard collections. |
| `summary/` | Reserved for generated summaries. |

### Database tables

| Table | Purpose |
| --- | --- |
| `cards` | Flashcard spellings, clues, notes, difficulty levels, and creation dates. |
| `related_words` | Linked flashcards and unlinked related spellings. |
| `quizzes` | Quiz attempts, starting times, and source quiz references. |
| `quiz_items` | Original spellings and individual answer results. |

## `quiz/`

| File | Purpose |
| --- | --- |
| `new_quiz.py` | Quiz configuration, word selection, and selection preferences. |
| `retry.py` | Quiz history browsing and retry configuration. |
| `session.py` | Quiz preview, spelling questions, answer feedback, and results. |
| `statistics_view.py` | Terminal display of overall and daily statistics. |

## `setting/`

| File | Purpose |
| --- | --- |
| `settings.py` | Settings menu and configuration screens. |

### `setting/helpers/`

| File | Purpose |
| --- | --- |
| `env.py` | File paths, environment variable names, default values, and basic setting readers. |
| `dict.py` | Google Cloud API endpoints, console URLs, and documentation links. |
| `check.py` | API key verification and language code validation. |
| `load.py` | Default setting initialisation, configuration loading, and interface message loading. |
| `save.py` | Configuration persistence and monthly translation usage management. |

### `setting/lang/`

| Folder | Language |
| --- | --- |
| `en/` | English |
| `zh/` | Traditional Chinese (`zh-TW`) |

Both language folders contain the same nine files.

| File | Messages |
| --- | --- |
| `menus.json` | Main menus and shared navigation. |
| `settings.json` | Configuration, API key verification, and Google Cloud setup. |
| `manual.json` | Manual entry and shared flashcard creation prompts. |
| `single.json` | Single-word translation and related error messages. |
| `batch.json` | TXT validation, batch translation, and results. |
| `edit.json` | Flashcard search and editing. |
| `quiz.json` | Quiz configuration and spelling practice. |
| `retry.json` | Quiz history and retry options. |
| `statistics.json` | Statistics headings and labels. |

## `test/`

| Path | Purpose |
| --- | --- |
| `__init__.py` | Python package marker. |
| `test_schema.py` | Database, flashcard, quiz history, transfer, and TXT validation tests. |
| `test_edit_cards.py` | Flashcard editing, pagination, and deletion tests. |
| `try_batch.py` | Batch creation development script. |
| `try_quiz.py` | Quiz session development script. |
| `try_translation.py` | Translation development script. |
| `batch-test.txt` | TXT validation sample. |
| `step1.sqlite` | Early development database. |
| `step2-words.txt` | Batch creation and automatic linking sample. |
| `pagination-20.txt` | Pagination test sample. |
| `merge-*/` | JSON merge test inputs and results. |
| `restore-*/` | Database restoration test inputs and results. |

## `docs/`

| Path | Purpose |
| --- | --- |
| `Desktop-vs-Terminal.md` | Comparison of the desktop and terminal editions. |
| `DevelopmentJournal.md` | Development history, design decisions, and test results. |
| `FilesStructure.md` | Project structure and file responsibilities. |
| `Installation.md` | English installation instructions. |
| `Installation.zh-TW.md` | Traditional Chinese installation instructions. |
| `UserGuide.md` | Application features and usage instructions. |
| `assets/eng-track-logo.png` | Project logo. |