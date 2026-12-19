# Eng-Track — Module Dependencies

This document describes the architectural layers and internal module
dependencies of the terminal edition of Eng-Track.

For directory structure and individual file responsibilities, see
[File Structure](FileStructure.md).

## Design principles

- Entry-point modules describe the sequence of user actions.
- Helper modules group related implementation details.
- Shared operations are reused across different workflows.
- Feature-specific helpers remain within their own directories.
- Database and file operations are grouped under `data/helpers/`.
- Configuration and interface messages are managed under `set/`.
- Lower-level modules remain independent of higher-level workflows.

A helper module may serve a single workflow when separating it improves
readability and maintainability.

## Architecture overview

```text
                    eng-start.py
                         |
                         v
              Application menus and workflows
                         |
        +----------+-----+------+----------+
        |          |            |          |
        v          v            v          v
      card/      quiz/        stats/      set/
        |          |            |          |
        v          v            |          v
   Card helpers  Quiz session    |     Data transfer
        |          |            |          |
        +----------+------+-----+----------+
                          |
                          v
                 Shared infrastructure
                 /                   \
                v                     v
         data/helpers/           set/helpers/
                |                     |
                v                     v
       SQLite, TXT, JSON        .env, JSON, API
```

The diagram summarises the main architectural layers. Individual modules
may access lower layers directly.

## Architectural layers

| Layer | Modules | Responsibility |
| --- | --- | --- |
| Application | `eng-start.py` | Application startup and main navigation. |
| Menus | `card/add/menu.py`, `card/edit/menu.py`, `set/menus.py` | User interaction and feature selection. |
| Workflows | `manual_entry.py`, `api_entry/`, `quiz/new.py`, `quiz/retry.py`, `set/transfer.py`, `stats/view.py` | Coordination of user operations. |
| Feature helpers | `card/add/helpers/`, `quiz/session.py` | Feature-specific operations and shared workflow logic. |
| Infrastructure | `data/helpers/`, `set/helpers/` | Database access, file selection, configuration and validation. |
| Storage | SQLite, `.env`, TXT and JSON files | Application data, preferences and file exchange. |

## Import relationships

An arrow (`->`) indicates that the module on the left imports from
the module or package on the right.

Paths are relative to the project root unless otherwise indicated.
Python standard library imports are omitted.

### Application

```text
eng-start.py
    |
    +-> card/add/menu.py
    +-> card/edit/menu.py
    +-> quiz/new.py
    +-> quiz/retry.py
    +-> stats/view.py
    +-> set/menus.py
    +-> set/helpers/load.py
    +-> set/helpers/save.py
```

### Flashcard creation

```text
card/add/menu.py
    |
    +-> manual_entry.py
    +-> api_entry/single.py
    +-> api_entry/batch.py
```

Within `card/add/`:

```text
manual_entry.py
    |
    +-> helpers/single/check.py
    +-> helpers/single/save.py

api_entry/single.py
    |
    +-> helpers/api.py
    +-> helpers/single/check.py
    +-> helpers/single/save.py
    +-> data/helpers/open_db.py
    +-> set/helpers/load.py
    +-> set/helpers/save.py

api_entry/batch.py
    |
    +-> helpers/batch/txt.py
    +-> helpers/batch/show.py
    +-> helpers/batch/run.py
```

### Flashcard helpers

Within `card/add/helpers/`:

```text
api.py
    |
    +-> set/helpers/link.py
    +-> set/helpers/load.py

single/check.py
    |
    +-> data/helpers/open_db.py
    +-> set/helpers/load.py
    +-> set/helpers/save.py

single/save.py
    |
    +-> single/check.py
    +-> data/helpers/create_card.py
    +-> data/helpers/open_db.py
```

### Batch helpers

Within `card/add/helpers/`:

```text
batch/txt.py
    |
    +-> batch/report.py
    +-> single/check.py
    +-> single/save.py
    +-> data/helpers/files.py
    +-> data/helpers/open_db.py

batch/show.py
    |
    +-> set/helpers/load.py
    +-> set/helpers/save.py

batch/run.py
    |
    +-> batch/report.py
    +-> batch/show.py
    +-> single/check.py
    +-> single/save.py
    +-> api.py
    +-> set/helpers/load.py
    +-> set/helpers/save.py
```

`batch/report.py` contains independent data structures and has no
internal project imports.

Batch creation reuses individual flashcard operations. Single-card
helpers remain independent of batch-specific helpers.

### Flashcard editing

```text
card/edit/menu.py
    |
    +-> data/helpers/find_cards.py
    +-> data/helpers/open_db.py
```

### Quiz

```text
quiz/new.py
    |
    +-> data/helpers/open_db.py
    +-> data/helpers/quiz_selection.py
    +-> quiz/session.py

quiz/retry.py
    |
    +-> data/helpers/open_db.py
    +-> data/helpers/find_quizzes.py
    +-> quiz/session.py

quiz/session.py
    |
    +-> data/helpers/quiz_history.py
```

New quizzes and retries share the same quiz session logic.

### Statistics

```text
stats/view.py
    |
    +-> data/helpers/open_db.py
    +-> data/helpers/statistics.py
            |
            +-> data/helpers/quiz_history.py
```

### Settings

```text
set/menus.py
    |
    +-> set/helpers/env.py
    +-> set/helpers/link.py
    +-> set/helpers/check.py
    +-> set/helpers/load.py
    +-> set/helpers/save.py
    +-> set/transfer.py
```

Internal dependencies within `set/helpers/`:

```text
load.py  -> env.py
         -> check.py
         -> link.py

save.py  -> env.py
         -> check.py

check.py -> link.py
```

`env.py` and `link.py` have no internal project imports.

### Data management

```text
set/transfer.py
    |
    +-> data/helpers/files.py
    +-> data/helpers/open_db.py
    +-> data/helpers/transfer_db.py
```

The settings menu provides access to JSON import and export.

The transfer interface handles user interaction and confirmation.
Database helpers handle validation, persistence and merging.

### Shared file selection

TXT batch creation and JSON import share the same file selection
utility.

```text
card/add/helpers/batch/txt.py     set/transfer.py
              |                         |
              | .txt              .json |
              +------------+------------+
                           |
                           v
                  data/helpers/files.py
                           |
                           v
                     data/import/
```

Both workflows support numbered file selection, directory refresh
and manual path entry.

File discovery and selection remain independent of translation and
JSON processing.

### Database helpers

Internal dependencies within `data/helpers/`:

```text
create_card.py  -> open_db.py

files.py        -> open_db.py

find_cards.py   -> open_db.py

transfer_db.py  -> open_db.py

statistics.py   -> quiz_history.py
```

The following modules have no internal project imports:

- `open_db.py`
- `find_quizzes.py`
- `quiz_history.py`
- `quiz_selection.py`

Database helpers remain independent of application menus, flashcard
workflows and translation services.

## Data flow

The following diagrams describe the movement of data during common
operations.

### Manual flashcard creation

```text
User input
    |
    v
manual_entry.py
    |
    v
single/save.py
    |
    v
create_card.py
    |
    v
eng-track.sqlite
```

### Translation-assisted creation

```text
Single-word input          TXT word list
        |                        |
        v                        v
    single.py              batch/txt.py
        |                        |
        |                  batch/run.py
        |                        |
        +-----------+------------+
                    |
                    v
                  api.py
                    |
                    v
          Google Cloud Translation
                    |
                    v
              single/save.py
                    |
                    v
              create_card.py
                    |
                    v
             eng-track.sqlite
```

### JSON export

```text
eng-track.sqlite
    |
    v
transfer_db.py
    |
    v
data/export/
    |
    v
JSON flashcard collection
```

### JSON import

```text
JSON flashcard collection
    |
    v
files.py
    |
    v
set/transfer.py
    |
    v
transfer_db.py
    |
    v
eng-track.sqlite
```

JSON import and export operate independently of Google Cloud
Translation and the monthly translation allowance.

## Dependency direction

Dependencies generally flow from higher-level workflows towards
lower-level services and storage.

```text
Application
    |
    v
Menus and workflows
    |
    v
Feature helpers
    |
    v
Configuration and data access
    |
    v
Storage
```

When adding a new feature:

1. Keep the user workflow in its entry-point module.
2. Place reusable operations in an appropriate helper module.
3. Keep database operations within `data/helpers/`.
4. Reuse existing configuration and file utilities where appropriate.
5. Avoid importing higher-level menus from lower-level helpers.
6. Check for circular imports after reorganising modules.