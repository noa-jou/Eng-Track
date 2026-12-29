<p align="center">
  <img src="../pic/2.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Eng-Track — File Structure

[Developer Guide](DeveloperGuide.md) |
[Development Tools](DevTools.md) |
[Module Dependencies](ModuleDependencies.md)

---

## Project structure

Run `python3 eng-start.py` from the project root.

Local settings, study data and exports are listed
separately below.

```text
Eng-Track/
├── eng-start.py                    Startup and main menu
├── README.md
├── README.zh-TW.md
├── .gitignore
│
├── card/
│   ├── add/
│   │   ├── menu.py                 Card creation menu
│   │   ├── manual_entry.py         Manual card creation
│   │   ├── api_entry/
│   │   │   ├── single.py           Translate one word
│   │   │   └── batch.py            Create cards from a TXT file
│   │   └── helpers/
│   │       ├── api.py                 Google translation client
│   │       ├── card_form.py           Collect card details and flag duplicates
│   │       ├── translation_checks.py  Check translation settings and limits
│   │       └── batch/
│   │           ├── report.py       Inspection and batch results
│   │           ├── run.py          Translate and save entries
│   │           ├── show.py         Reports and progress
│   │           └── txt.py          Inspect TXT files and select entries
│   └── edit/
│       └── menu.py                 Find, edit and delete cards
│
├── data/
│   ├── schema.sql                  SQLite tables, views and triggers
│   ├── export/
│   │   └── .gitignore              Keep exported collections out of Git
│   ├── import/
│   │   └── .gitignore              Keep personal import files out of Git
│   └── helpers/
│       ├── app_statistics.py       Query study progress
│       ├── card_hints.py           Split, join and merge clues and notes
│       ├── create_card.py          Save cards and related words
│       ├── find_cards.py           Find, update and delete cards
│       ├── find_quizzes.py         Find quizzes and load their questions
│       ├── input_validation.py     Validate words, clues and notes
│       ├── local_files.py          Select TXT and JSON files
│       ├── lock_db.py              Limit sessions to one per database
│       ├── open_db.py              Open, initialise and verify SQLite
│       ├── quiz_history.py         Record quizzes and answers
│       ├── quiz_selection.py       Load candidates and daily results
│       └── transfer_db.py          Export, import and merge cards
│
├── quiz/
│   ├── menu.py                     Quiz mode selection
│   ├── manual.py                   Pick individual words
│   ├── review.py                   Schedule automatic review
│   ├── priority.py                 Select by criteria and quotas
│   ├── session.py                  Ask questions, score and show results
│   ├── retry.py                    Find and retry previous quizzes
│   └── helpers/
│       └── prompts.py              Quiz sizes and quotas
│
├── set/
│   ├── menus.py                    Settings menus
│   ├── transfer.py                 JSON import and export menus
│   ├── helpers/
│   │   ├── api_key.py              Manage the Google API key
│   │   ├── app_env.py              Paths, defaults and .env access
│   │   ├── app_limits.py           Shared limits and defaults
│   │   ├── app_prompts.py          Read and validate input
│   │   ├── google_show.py          Show setup instructions and usage notices
│   │   ├── google_urls.py          Google service links
│   │   ├── monthly_usage.py        Track local translation usage
│   │   ├── search_pagination.py    Browse and select search results
│   │   ├── translation_settings.py Languages and monthly limit
│   │   └── ui_language.py          Load messages and save language
│   └── lang/
│       ├── en/                     English
│       └── zh/                     Traditional Chinese
│
├── stats/
│   └── view.py                     Display learning statistics
│
├── dev_tools/
│   ├── check.py                    Run checks and tests
│   ├── check_docs.py               Check local documentation links
│   ├── check_lang.py               Check messages and Python references
│   ├── dependencies.py             Check or refresh the dependency map
│   ├── preview.py                  Preview screens with scripted input
│   ├── sandbox.py                  Run an interactive offline session
│   └── tests/
│       ├── test_cards.py           Card rules, editing and pagination
│       ├── test_instance.py        Session lock and recovery
│       ├── test_quiz.py            Selection, input, scoring and results
│       ├── test_sandbox.py         Offline application workflows
│       ├── test_transfer.py        JSON transfers and merging
│       ├── test_translation.py     Google replies and batch errors
│       └── test_words.py           Spelling and related word validation
│
└── doc/
    ├── assets/                     Logo and guide illustrations
    ├── Desktop-vs-Terminal.md
    ├── DevelopmentJournal.md
    ├── dev/
    │   ├── DeveloperGuide.md
    │   ├── DevTools.md
    │   ├── FileStructure.md
    │   └── ModuleDependencies.md
    └── use/
        ├── en/                     English guides
        └── zh/                     Traditional Chinese guides
```

---

## Language files

Both `set/lang/en/` and `set/lang/zh/` contain the same files.

| File | Messages |
| --- | --- |
| `batch.json` | TXT inspection and batch translation |
| `common.json` | Shared prompts, navigation and errors |
| `edit.json` | Flashcard editing |
| `manual.json` | Manual card creation |
| `menus.json` | Main, card creation and quiz menus |
| `quiz.json` | Quiz selection, questions and results |
| `retry.json` | Quiz history and retries |
| `settings.json` | Interface and translation settings |
| `single.json` | Single-word translation |
| `statistics.json` | Learning statistics |
| `transfer.json` | JSON import and export |

---

## Local data

| Path | Contents |
| --- | --- |
| `.env` | Settings, API key and monthly usage |
| `data/eng-track.sqlite` | Flashcards and quiz history |
| `data/eng-track.sqlite.lock` | Session lock. Leave this file in place, even after exit. |
| `data/import/` | TXT word lists and JSON files for import |
| `data/export/` | Exported JSON collections |
| `__pycache__/` | Generated Python bytecode |

Personal settings, study data and exported collections
are excluded from version control.

---

## Database

Eng-Track creates the SQLite database beside `schema.sql`
on first access.

| Table | Contents |
| --- | --- |
| `cards` | Spellings, clues, notes and difficulty levels |
| `related_words` | Relationships between words |
| `quizzes` | Internal IDs and fixed quiz codes |
| `quiz_items` | Individual questions and answer results |

The `card_related_words` view provides access to
relationships in both directions.

JSON exports include flashcards and related words.
They exclude quiz history and personal settings.

---

## User documentation

| Guide | English | Traditional Chinese |
| --- | --- | --- |
| Installation | [EN](../use/en/Installation.md) | [繁中](../use/zh/Installation.md) |
| User Guide | [EN](../use/en/UserGuide.md) | [繁中](../use/zh/UserGuide.md) |
| Google API Setup | [EN](../use/en/GoogleAPISetUpGuide.md) | [繁中](../use/zh/GoogleAPISetUpGuide.md) |
| Quiz Design | [EN](../use/en/QuizDesign.md) | [繁中](../use/zh/QuizDesign.md) |

---

[Module Dependencies](ModuleDependencies.md)

[Return to README](../../README.md) |
[返回繁體中文首頁](../../README.zh-TW.md)