<p align="center">
  <img src="../assets/eng-track-logo.png"
       width="100"
       height="100"
       alt="logo">
</p>

# Eng-Track — File Structure

This document describes the directories and individual file
responsibilities of the terminal edition of Eng-Track.

For internal imports and dependencies, see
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
│   ├── helpers/
│   │   └── prompts.py
│   ├── manual.py
│   ├── menu.py
│   ├── priority.py
│   ├── retry.py
│   ├── review.py
│   └── session.py
│
├── set/
│   ├── helpers/
│   │   ├── check.py
│   │   ├── env.py
│   │   ├── link.py
│   │   ├── load.py
│   │   ├── prompts.py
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
    │   └── eng-track-logo.png
    ├── Desktop-vs-Terminal.md
    ├── DevelopmentJournal.md
    ├── FileStructure.md
    ├── ModuleDependencies.md
    ├── en/
    │   ├── GoogleAPISetUpGuide.md
    │   ├── Installation.md
    │   └── UserGuide.md
    └── zh/
        ├── GoogleAPISetUpGuide.md
        ├── Installation.md
        └── UserGuide.md
```

Local settings, database files and generated output directories
may be absent from a fresh clone.

Python cache directories are omitted.

## Project root

| File | Purpose |
| --- | --- |
| `eng-start.py` | Application entry point and home menu. |
| `README.md` | English project overview. |
| `README.zh-TW.md` | Traditional Chinese project overview. |
| `.gitignore` | Git exclusion rules. |
| `.env` | Local preferences, API key and translation usage counters. |

## `card/`

Flashcard creation, translation and editing.

### `card/add/`

| File | Purpose |
| --- | --- |
| `menu.py` | Flashcard creation menu. |
| `manual_entry.py` | Manual flashcard creation. |
| `api_entry/single.py` | Single-word translation and card creation. |
| `api_entry/batch.py` | Batch creation from a TXT word list. |

### `card/add/helpers/`

| File | Purpose |
| --- | --- |
| `api.py` | Google Cloud Translation requests. |
| `single/check.py` | Duplicate detection and translation setting checks. |
| `single/save.py` | Card input, cancellation, difficulty selection and saving. |
| `batch/report.py` | Entry, inspection and batch result data structures. |
| `batch/run.py` | Batch preparation, translation and saving. |
| `batch/show.py` | Inspection reports, progress and summaries. |
| `batch/txt.py` | TXT reading, classification and translation selection. |

### `card/edit/`

| File | Purpose |
| --- | --- |
| `menu.py` | Search, browse, edit and delete flashcards. |

## `data/`

Local storage, database operations and file management.

| Path | Purpose |
| --- | --- |
| `eng-track.sqlite` | Local SQLite database. |
| `schema.sql` | Tables, indexes, constraints, views and triggers. |
| `import/` | TXT word lists and JSON flashcard collections. |
| `import/.gitignore` | Keep the directory in Git while excluding personal files. |
| `export/` | Generated JSON exports. |
| `helpers/` | Database operations and shared file utilities. |

### `data/helpers/`

| File | Purpose |
| --- | --- |
| `create_card.py` | Insert flashcards and related words. |
| `files.py` | File discovery, selection and manual path entry. |
| `find_cards.py` | Flashcard searches, updates, relationships and deletion. |
| `find_quizzes.py` | Quiz history searches and result retrieval. |
| `open_db.py` | Database connections, initialisation and spelling normalisation. |
| `quiz_history.py` | Quiz attempts, answers, results and difficulty updates. |
| `quiz_selection.py` | Candidate cards, manual searches and daily review records. |
| `statistics.py` | Overall and daily statistics. |
| `transfer_db.py` | JSON export, validation, import and merging. |

### Database tables

| Table | Purpose |
| --- | --- |
| `cards` | Spellings, clues, notes, difficulty levels and creation dates. |
| `related_words` | Linked cards and unlinked related spellings. |
| `quizzes` | Quiz attempts, starting times and retry references. |
| `quiz_items` | Original spellings and individual answer results. |

Automatic review uses existing quiz records to calculate review
intervals. It requires no additional database tables.

## `quiz/`

Spelling quizzes, automatic review and retries.

| File | Purpose |
| --- | --- |
| `menu.py` | Quiz mode selection. |
| `manual.py` | Individual card selection and pagination. |
| `review.py` | Spaced review based on previous answers. |
| `priority.py` | Difficulty quotas and selection preferences. |
| `retry.py` | Quiz history browsing and retry selection. |
| `session.py` | Quiz preview, questions, feedback and results. |
| `helpers/prompts.py` | Quiz size and difficulty quota input. |

The three quiz modes and the retry workflow share `session.py`.

## `set/`

Application settings, shared input utilities, interface languages
and data management.

| File | Purpose |
| --- | --- |
| `menus.py` | Settings menus and configuration workflows. |
| `transfer.py` | JSON import and export menus. |

### `set/helpers/`

| File | Purpose |
| --- | --- |
| `check.py` | API key, language code and monthly limit validation. |
| `env.py` | Project paths, setting names and defaults. |
| `link.py` | Google Cloud endpoints and documentation links. |
| `load.py` | Settings, interface messages and translation guidance. |
| `prompts.py` | Shared input validation and menu choices. |
| `save.py` | Settings persistence and translation usage management. |

### `set/lang/`

| Folder | Language |
| --- | --- |
| `en/` | English |
| `zh/` | Traditional Chinese (`zh-TW`) |

Both language directories contain the same ten JSON files.

| File | Messages |
| --- | --- |
| `batch.json` | TXT inspection and batch translation. |
| `edit.json` | Flashcard search and editing. |
| `manual.json` | Manual card creation. |
| `menus.json` | Main menus and shared navigation. |
| `quiz.json` | Quiz modes, selection and spelling practice. |
| `retry.json` | Quiz history and retry options. |
| `settings.json` | Application and translation settings. |
| `single.json` | Single-word translation. |
| `statistics.json` | Statistics headings and labels. |
| `transfer.json` | File selection, JSON import and export. |

## `stats/`

| File | Purpose |
| --- | --- |
| `view.py` | Display overall and daily learning statistics. |

## `doc/`

| Path | Purpose |
| --- | --- |
| `assets/` | Project logo and documentation assets. |
| `Desktop-vs-Terminal.md` | Comparison of the desktop and terminal editions. |
| `DevelopmentJournal.md` | Development history and design decisions. |
| `FileStructure.md` | Directories and file responsibilities. |
| `ModuleDependencies.md` | Internal imports and dependencies. |
| `en/` | English user documentation. |
| `zh/` | Traditional Chinese user documentation. |

Both language directories contain the following guides.

| File | Purpose |
| --- | --- |
| `GoogleAPISetUpGuide.md` | Google Cloud Translation setup and billing. |
| `Installation.md` | Installation and startup instructions. |
| `UserGuide.md` | Application features and usage instructions. |

---

[Return to README](../../README.md) | [返回繁體中文首頁](../../README.zh-TW.md)