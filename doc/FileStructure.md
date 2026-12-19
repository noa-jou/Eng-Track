# Eng-Track — File Structure

This document describes the directory structure, module responsibilities,
and main workflows of the terminal edition of Eng-Track.

For module dependencies and architectural diagrams, see
[Module Dependencies](ModuleDependencies.md).

## Project overview

```text
Eng-Track/
├── eng-start.py
├── README.md
├── README.zh-TW.md
├── .gitignore
├── .env
│
├── card/
│   ├── add/
│   │   ├── menu.py
│   │   ├── manual_entry.py
│   │   │
│   │   ├── api_entry/
│   │   │   ├── single.py
│   │   │   └── batch.py
│   │   │
│   │   └── helpers/
│   │       ├── api.py
│   │       │
│   │       ├── single/
│   │       │   ├── check.py
│   │       │   └── save.py
│   │       │
│   │       └── batch/
│   │           ├── txt.py
│   │           ├── report.py
│   │           ├── show.py
│   │           └── run.py
│   │
│   └── edit/
│       └── menu.py
│
├── data/
│   ├── open.py
│   ├── schema.sql
│   ├── create_card.py
│   ├── find_cards.py
│   ├── find_quizzes.py
│   ├── quiz_selection.py
│   ├── quiz_history.py
│   ├── statistics.py
│   ├── transfer.py
│   ├── eng-track.sqlite
│   ├── export/
│   └── summary/
│
├── quiz/
│   ├── new.py
│   ├── retry.py
│   └── session.py
│
├── stats/
│   └── view.py
│
├── settings/
│   ├── menus.py
│   ├── helpers/
│   │   ├── env.py
│   │   ├── link.py
│   │   ├── check.py
│   │   ├── load.py
│   │   └── save.py
│   └── lang/
│       ├── en/
│       └── zh/
│
└── docs/
    ├── assets/
    ├── Desktop-vs-Terminal.md
    ├── DevelopmentJournal.md
    ├── FileStructure.md
    ├── ModuleDependencies.md
    ├── GoogleAPISetUpGuide.md
    ├── GoogleAPISetUpGuide.zh-TW.md
    ├── Installation.md
    ├── Installation.zh-TW.md
    ├── UserGuide.md
    └── UserGuide.zh-TW.md
    
```

The directory tree includes local configuration, database files, and
output directories that may be absent from a fresh clone.

Python cache directories are omitted.

## Design principles

Eng-Track groups modules by feature and responsibility.

- Entry-point modules describe the main workflow of a user action.
- Helper modules contain related implementation details.
- Shared operations are reused across workflows.
- Feature-specific helpers remain within their own directories.
- Database operations are grouped under `data/`.
- Configuration and interface messages are managed under `settings/`.

Short modules with clear responsibilities make individual features
easier to locate, understand, and maintain.

A helper module may serve a single workflow when separating it improves
readability.

## Project root

| File | Purpose |
| --- | --- |
| `eng-start.py` | Application entry point and home menu. |
| `README.md` | English project overview. |
| `README.zh-TW.md` | Traditional Chinese project overview. |
| `.gitignore` | Git exclusion rules. |
| `.env` | Local preferences, API key, translation settings, and monthly usage counters. |

The `.env` file contains local configuration and may contain sensitive
information. It should be excluded from version control.

## `card/`

Flashcard creation, translation, editing, and relationship management.

### `card/add/`

| File | Purpose |
| --- | --- |
| `menu.py` | Flashcard creation menu and workflow selection. |
| `manual_entry.py` | Manual flashcard creation without requesting a translation. |

### `card/add/api_entry/`

Entry points for flashcard creation using Google Cloud Translation.

| File | Purpose |
| --- | --- |
| `single.py` | Single-word translation and interactive flashcard creation. |
| `batch.py` | Coordination of TXT inspection, entry review, confirmation, batch execution, and result display. |

The entry-point modules describe the sequence of operations required
to complete each workflow.

### `card/add/helpers/`

| File | Purpose |
| --- | --- |
| `api.py` | Google Cloud Translation requests and the `Translator` class. |

### `card/add/helpers/single/`

Individual flashcard operations shared by manual, single, and batch entry.

| File | Purpose |
| --- | --- |
| `check.py` | Duplicate flashcard detection and translation setting validation. |
| `save.py` | User input, cancellation, difficulty selection, and flashcard saving. |

### `card/add/helpers/batch/`

Additional operations specific to batch entry.

| File | Purpose |
| --- | --- |
| `txt.py` | TXT reading, validation, duplicate detection, and entry selection. |
| `report.py` | Data structures for inspection and batch execution results. |
| `show.py` | Inspection results, previews, progress, and final summaries. |
| `run.py` | Batch preparation, allowance checks, translation, and error handling. |

### `card/edit/`

| File | Purpose |
| --- | --- |
| `menu.py` | Flashcard search, pagination, editing, relationship management, and deletion. |

## `data/`

SQLite database access, flashcard storage, quiz records, statistics,
and data transfer.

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

Quiz configuration, spelling practice, and retry workflows.

| File | Purpose |
| --- | --- |
| `new.py` | Quiz configuration, word selection, and selection preferences. |
| `retry.py` | Quiz history browsing and retry configuration. |
| `session.py` | Quiz preview, spelling questions, answer feedback, and results. |

## `stats/`

| File | Purpose |
| --- | --- |
| `view.py` | Terminal display of overall and daily statistics. |

Statistics calculations are handled by `data/statistics.py`.

## `settings/`

Application preferences, translation configuration, API key management,
and interface languages.

| File | Purpose |
| --- | --- |
| `menus.py` | Settings menus, interface language selection, API key management, and translation configuration. |

### `settings/helpers/`

| File | Purpose |
| --- | --- |
| `env.py` | Project paths, environment variable names, default values, and basic setting retrieval. |
| `link.py` | Google Cloud API endpoints, console URLs, and documentation links. |
| `check.py` | API key verification, language code validation, and monthly word limit validation. |
| `load.py` | Configuration loading, interface message loading, and translation guidance. |
| `save.py` | Default setting initialisation, configuration persistence, API key storage, and monthly translation usage management. |

### `settings/lang/`

Interface messages are organised by language and feature.

| Folder | Language |
| --- | --- |
| `en/` | English |
| `zh/` | Traditional Chinese (`zh-TW`) |

Both language folders contain the same nine JSON files.

| File | Messages |
| --- | --- |
| `menus.json` | Main menus and shared navigation. |
| `settings.json` | Configuration, API key verification, and Google Cloud setup. |
| `manual.json` | Manual entry and shared flashcard creation prompts. |
| `single.json` | Single-word translation and shared translation errors. |
| `batch.json` | TXT validation, batch confirmation, translation errors, and execution results. |
| `edit.json` | Flashcard search and editing. |
| `quiz.json` | Quiz configuration and spelling practice. |
| `retry.json` | Quiz history and retry options. |
| `statistics.json` | Statistics headings and labels. |

### Adding interface messages

`load_messages()` in `settings/helpers/load.py` loads and merges the
message files for the selected interface language.

When adding a new interface message:

1. Choose the JSON file associated with the feature.
2. Add the same message key to both language folders.
3. Keep formatting placeholders consistent across languages.
4. Check that the message key is unique across the merged files.

When introducing a new JSON file, add its name to `MESSAGE_FILES`
in `settings/helpers/load.py`.

## `docs/`

Project documentation, installation instructions, user guides,
and development records.

| Path | Purpose |
| --- | --- |
| `Desktop-vs-Terminal.md` | Comparison of the desktop and terminal editions. |
| `DevelopmentJournal.md` | Development history, design decisions, and test results. |
| `FileStructure.md` | Project structure, module responsibilities, and workflows. |
| `GoogleAPISetUpGuide.md` | English Google Cloud Translation setup and billing guide. |
| `GoogleAPISetUpGuide.zh-TW.md` | Traditional Chinese Google Cloud Translation setup and billing guide. |
| `Installation.md` | English installation instructions. |
| `Installation.zh-TW.md` | Traditional Chinese installation instructions. |
| `UserGuide.md` | English application features and usage instructions. |
| `UserGuide.zh-TW.md` | Traditional Chinese application features and usage instructions. |
| `assets/eng-track-logo.png` | Project logo. |
| `ModuleDependencies.md` | Architectural layers, internal imports, and module dependency diagrams. |