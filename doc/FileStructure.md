# Eng-Track — File Structure

This document describes the directory structure and individual file
responsibilities of the terminal edition of Eng-Track.

For architectural diagrams and internal dependencies, see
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
│   │   ├── api_entry/
│   │   │   ├── single.py
│   │   │   └── batch.py
│   │   └── helpers/
│   │       ├── api.py
│   │       ├── single/
│   │       │   ├── check.py
│   │       │   └── save.py
│   │       └── batch/
│   │           ├── report.py
│   │           ├── run.py
│   │           ├── show.py
│   │           └── txt.py
│   └── edit/
│       └── menu.py
│
├── data/
│   ├── export/
│   ├── helpers/
│   │   ├── create_card.py
│   │   ├── files.py
│   │   ├── find_cards.py
│   │   ├── find_quizzes.py
│   │   ├── open_db.py
│   │   ├── quiz_history.py
│   │   ├── quiz_selection.py
│   │   ├── statistics.py
│   │   └── transfer_db.py
│   ├── import/
│   │   └── .gitignore
│   ├── eng-track.sqlite
│   └── schema.sql
│
├── quiz/
│   ├── new.py
│   ├── retry.py
│   └── session.py
│
├── set/
│   ├── helpers/
│   │   ├── check.py
│   │   ├── env.py
│   │   ├── link.py
│   │   ├── load.py
│   │   └── save.py
│   ├── lang/
│   │   ├── en/
│   │   └── zh/
│   ├── menus.py
│   └── transfer.py
│
├── stats/
│   └── view.py
│
└── doc/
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

The directory tree includes local configuration, database files and
output directories that may be absent from a fresh clone.

Python cache directories are omitted.

## Project root

| File | Purpose |
| --- | --- |
| `eng-start.py` | Application entry point and home menu. |
| `README.md` | English project overview. |
| `README.zh-TW.md` | Traditional Chinese project overview. |
| `.gitignore` | Git exclusion rules. |
| `.env` | Local preferences, API key, translation settings and monthly usage counters. |

## `card/`

Flashcard creation, translation, editing and relationship management.

### `card/add/`

| File | Purpose |
| --- | --- |
| `menu.py` | Flashcard creation menu. |
| `manual_entry.py` | Manual flashcard creation. |

### `card/add/api_entry/`

| File | Purpose |
| --- | --- |
| `single.py` | Interactive single-word translation and flashcard creation. |
| `batch.py` | Batch creation workflow from a TXT word list. |

### `card/add/helpers/`

| File | Purpose |
| --- | --- |
| `api.py` | Google Cloud Translation requests and the `Translator` class. |

### `card/add/helpers/single/`

Individual flashcard operations shared by manual, single and batch entry.

| File | Purpose |
| --- | --- |
| `check.py` | Duplicate flashcard detection and translation setting validation. |
| `save.py` | User input, cancellation, difficulty selection and flashcard saving. |

### `card/add/helpers/batch/`

Operations specific to batch flashcard creation.

| File | Purpose |
| --- | --- |
| `report.py` | Data structures for individual entries, inspection reports and batch results. |
| `run.py` | Batch preparation, allowance checks, translation, saving and error handling. |
| `show.py` | Inspection reports, translation settings, progress and final summaries. |
| `txt.py` | TXT reading, entry classification, duplicate detection, character counts and selection. |

### `card/edit/`

| File | Purpose |
| --- | --- |
| `menu.py` | Flashcard search, pagination, editing, relationship management and deletion. |

## `data/`

Local storage, database schema, file selection and data transfer.

| Path | Purpose |
| --- | --- |
| `eng-track.sqlite` | Local SQLite database. |
| `schema.sql` | Database tables, indexes, constraints, views and triggers. |
| `import/` | TXT word lists and JSON flashcard collections available for import. |
| `import/.gitignore` | Keep the import directory in Git while excluding personal files. |
| `export/` | Generated JSON flashcard collections. |
| `helpers/` | Database operations and shared file utilities. |

### `data/helpers/`

| File | Purpose |
| --- | --- |
| `create_card.py` | Transactional insertion of flashcards and related words. |
| `files.py` | File discovery, extension filtering, numbered selection and manual path entry. |
| `find_cards.py` | Flashcard searches, retrieval, updates, relationship changes and deletion. |
| `find_quizzes.py` | Quiz history searches and result counts. |
| `open_db.py` | Database connections, initialisation, schema version checks, paths and Unicode NFC normalisation. |
| `quiz_history.py` | Quiz attempts, answer records, results and retry relationships. |
| `quiz_selection.py` | Quiz question selection and filtering. |
| `statistics.py` | Overall and daily statistics calculations. |
| `transfer_db.py` | Export summaries, JSON export, validation, import and flashcard merging. |

### Database tables

| Table | Purpose |
| --- | --- |
| `cards` | Flashcard spellings, clues, notes, difficulty levels and creation dates. |
| `related_words` | Linked flashcards and unlinked related spellings. |
| `quizzes` | Quiz attempts, starting times and source quiz references. |
| `quiz_items` | Original spellings and individual answer results. |

### Import and export formats

| Format | Purpose |
| --- | --- |
| `.txt` | Create flashcards from a word list using Google Cloud Translation. |
| `.json` | Transfer flashcards, clues, notes, difficulty levels and related words. |
| `.sqlite` | Store the local flashcard database and quiz history. |

JSON exports exclude quiz history, individual answer records, original
creation dates, personal settings and API keys.

## `quiz/`

Quiz configuration, spelling practice and retry workflows.

| File | Purpose |
| --- | --- |
| `new.py` | Quiz configuration, word selection and selection preferences. |
| `retry.py` | Quiz history browsing and retry configuration. |
| `session.py` | Quiz preview, spelling questions, answer feedback and results. |

## `set/`

Application preferences, translation configuration, interface languages
and data management.

| File | Purpose |
| --- | --- |
| `menus.py` | Settings menus, language selection, API key management and translation configuration. |
| `transfer.py` | Data management menu, export confirmation, JSON import and transfer results. |

### `set/helpers/`

| File | Purpose |
| --- | --- |
| `check.py` | API key verification, language code validation and monthly word limit validation. |
| `env.py` | Project paths, environment variable names, default values and basic setting retrieval. |
| `link.py` | Google Cloud API endpoints, console URLs and documentation links. |
| `load.py` | Configuration loading, interface message loading and translation guidance. |
| `save.py` | Default setting initialisation, configuration persistence, API key storage and monthly usage management. |

### `set/lang/`

Interface messages are organised by language and feature.

| Folder | Language |
| --- | --- |
| `en/` | English |
| `zh/` | Traditional Chinese (`zh-TW`) |

Both language folders contain the same ten JSON files.

| File | Messages |
| --- | --- |
| `batch.json` | TXT inspection, entry classification, batch confirmation and translation results. |
| `edit.json` | Flashcard search and editing. |
| `manual.json` | Manual entry and shared flashcard creation prompts. |
| `menus.json` | Main menus and shared navigation. |
| `quiz.json` | Quiz configuration and spelling practice. |
| `retry.json` | Quiz history and retry options. |
| `settings.json` | Configuration, API key verification and Google Cloud setup. |
| `single.json` | Single-word translation and shared translation errors. |
| `statistics.json` | Statistics headings and labels. |
| `transfer.json` | Shared file selection, data management, JSON import and export. |

## `stats/`

| File | Purpose |
| --- | --- |
| `view.py` | Terminal display of overall and daily statistics. |

## `doc/`

Project documentation, installation instructions, user guides and
development records.

| Path | Purpose |
| --- | --- |
| `Desktop-vs-Terminal.md` | Comparison of the desktop and terminal editions. |
| `DevelopmentJournal.md` | Development history, design decisions and test results. |
| `FileStructure.md` | Project directories and individual file responsibilities. |
| `ModuleDependencies.md` | Architectural layers and internal module dependencies. |
| `GoogleAPISetUpGuide.md` | English Google Cloud Translation setup and billing guide. |
| `GoogleAPISetUpGuide.zh-TW.md` | Traditional Chinese Google Cloud Translation setup and billing guide. |
| `Installation.md` | English installation instructions. |
| `Installation.zh-TW.md` | Traditional Chinese installation instructions. |
| `UserGuide.md` | English application features and usage instructions. |
| `UserGuide.zh-TW.md` | Traditional Chinese application features and usage instructions. |
| `assets/eng-track-logo.png` | Project logo. |