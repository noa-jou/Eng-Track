<p align="center">
  <img src="../assets/2.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Eng-Track — File Structure

This document provides an overview of the project directories
and the purpose of each file.

[Developer Guide](DeveloperGuide.md) |
[Module Dependencies](ModuleDependencies.md)

---

## Project structure

```text
Eng-Track/
├── eng-start.py                Main menu and startup
├── README.md
├── README.zh-TW.md
├── .gitignore
│
├── card/
│   ├── add/
│   │   ├── menu.py             Card creation menu
│   │   ├── manual_entry.py     Manual card creation
│   │   ├── api_entry/
│   │   │   ├── single.py       Single translation
│   │   │   └── batch.py        Batch translation
│   │   └── helpers/
│   │       ├── api.py          Google translation client
│   │       ├── single/
│   │       │   ├── check.py    Duplicate and settings checks
│   │       │   └── save.py     Card details and saving
│   │       └── batch/
│   │           ├── report.py   Inspection and batch results
│   │           ├── run.py      Translation and saving
│   │           ├── show.py     Progress and summaries
│   │           └── txt.py      TXT inspection and selection
│   └── edit/
│       └── menu.py             Find, edit and delete cards
│
├── data/
│   ├── schema.sql              SQLite database schema
│   ├── eng-track.sqlite        Local database
│   ├── export/                 Exported JSON collections
│   ├── import/
│   │   └── .gitignore          Exclude personal imports
│   └── helpers/
│       ├── open_db.py          Database access and validation
│       ├── create_card.py      Create cards and relationships
│       ├── files.py            Shared TXT and JSON selection
│       ├── find_cards.py       Card search and editing
│       ├── find_quizzes.py     Quiz history search
│       ├── hints.py            Quote and merge clues and notes
│       ├── quiz_history.py     Record quizzes and answers
│       ├── quiz_selection.py   Quiz candidates and history
│       ├── statistics.py       Progress queries
│       └── transfer_db.py      JSON import, export and merging
│
├── quiz/
│   ├── menu.py                 Quiz mode selection
│   ├── manual.py               Individual word selection
│   ├── review.py               Automatic review
│   ├── priority.py             Selection by criteria
│   ├── retry.py                Retry previous quizzes
│   ├── session.py              Questions, feedback and results
│   └── helpers/
│       └── prompts.py          Quiz sizes and quotas
│
├── set/
│   ├── menus.py                Application settings
│   ├── transfer.py             Database management menu
│   ├── helpers/
│   │   ├── api_key.py              Google API key management
│   │   ├── app_env.py              Defaults and .env file access
│   │   ├── app_limits.py           Application limits and defaults
│   │   ├── app_prompts.py          Shared input validation
│   │   ├── google_guides.py        Setup and billing guidance
│   │   ├── google_urls.py          Google service URLs
│   │   ├── monthly_usage.py        Monthly word usage and allowance
│   │   ├── search_pagination.py    Search result navigation
│   │   ├── translation_settings.py Translation languages and word limit
│   │   └── ui_language.py         Interface language and messages
│   └── lang/
│       ├── en/                 English
│       └── zh/                 Traditional Chinese
│
├── stats/
│   └── view.py                 Display learning statistics
│
├── dev_tools/
│   ├── check.py                Run all checks
│   ├── check_docs.py           Check documentation links
│   ├── check_lang.py           Check language files
│   ├── dependencies.py         Check or update the dependency map
│   └── preview.py              Preview interface screens
│
└── doc/
    ├── assets/
    │   └── eng-track-logo.png
    ├── Desktop-vs-Terminal.md
    ├── DevelopmentJournal.md
    ├── dev/
    │   ├── DeveloperGuide.md
    │   ├── FileStructure.md
    │   └── ModuleDependencies.md
    ├── en/
    └── zh/
```

Generated files and directories may be absent before
the application is first used.

---

## Language files

Both `set/lang/en/` and `set/lang/zh/` contain the following
11 files.

| File | Purpose |
| --- | --- |
| `batch.json` | Batch translation and TXT inspection |
| `common.json` | Shared prompts, messages and errors |
| `edit.json` | Flashcard editing |
| `manual.json` | Manual card creation |
| `menus.json` | Main and card creation menus |
| `quiz.json` | Quiz selection and practice |
| `retry.json` | Quiz history and retries |
| `settings.json` | Application and translation settings |
| `single.json` | Single-word translation |
| `statistics.json` | Learning statistics |
| `transfer.json` | JSON import and export |

---

## Database

The local database is stored beside `schema.sql`.

| Table | Contents |
| --- | --- |
| `cards` | Spellings, clues, notes and difficulty levels |
| `related_words` | Relationships between words |
| `quizzes` | Quiz sessions |
| `quiz_items` | Individual questions and answer results |

The `card_related_words` view provides access to related
spellings.

---

## Local and generated files

| Path | Contents |
| --- | --- |
| `.env` | Personal settings, API key and monthly usage |
| `data/eng-track.sqlite` | Personal flashcards and quiz history |
| `data/import/` | TXT word lists and JSON collections |
| `data/export/` | Exported flashcard collections |
| `__pycache__/` | Python bytecode |

Personal settings, study data and generated files are excluded
from version control.

---

## Documentation

Both `doc/en/` and `doc/zh/` use identical filenames.

| File | Purpose |
| --- | --- |
| `Installation.md` | Installation instructions |
| `UserGuide.md` | Application usage |
| `GoogleAPISetUpGuide.md` | Google Cloud configuration |
| `QuizDesign.md` | Quiz selection and review principles |

Development documentation is stored in `doc/dev/`.

The development journal and the comparison between the desktop
and terminal editions are stored directly in `doc/`.

---

[Module Dependencies](ModuleDependencies.md)

[Return to README](../../README.md) |
[返回繁體中文首頁](../../README.zh-TW.md)