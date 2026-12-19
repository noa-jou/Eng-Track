# Eng-Track — Module Dependencies

This document describes the architectural layers and internal module
dependencies of the terminal edition of Eng-Track.

For an overview of the project directories and individual file
responsibilities, see [File Structure](FileStructure.md).

## Module dependencies

Eng-Track is organised into several layers according to module
responsibilities and dependencies.

Higher-level modules coordinate user workflows, while lower-level
modules provide reusable operations, configuration, and data access.

### Architecture overview

```text
                 Application Entry Point
                       eng-start.py
                            |
                            v
                 Menus and User Workflows
              +-------------+-------------+
              |             |             |
            card/         quiz/         stats/
              |             |             |
              v             v             |
       Feature Helpers   Quiz Session     |
       card/add/helpers/ quiz/session.py  |
              |             |             |
              +-------------+-------------+
                            |
                            v
                  Shared Infrastructure
              +-------------+-------------+
              |                           |
       settings/helpers/                data/
              |                           |
              v                           v
        .env and JSON                  SQLite
```

This diagram summarises the main architectural layers. Individual
modules may access lower layers directly.

### Dependency layers

| Layer | Modules | Responsibility |
| --- | --- | --- |
| Application | `eng-start.py` | Application startup and main navigation. |
| Menus | `card/add/menu.py`, `card/edit/menu.py`, `settings/menus.py` | User interaction and feature selection. |
| Workflows | `manual_entry.py`, `api_entry/`, `quiz/new.py`, `quiz/retry.py`, `stats/view.py` | Coordination of individual features. |
| Feature helpers | `card/add/helpers/`, `quiz/session.py` | Feature-specific operations and shared workflow logic. |
| Infrastructure | `data/`, `settings/helpers/` | Database access, configuration, validation, and persistence. |
| Storage | SQLite, `.env`, JSON files | Persistent application data and interface messages. |

### Import relationships

An arrow (`->`) indicates that the module on the left imports from
the module or package on the right.

The following diagrams show the main internal dependencies.
Python standard library imports are omitted.

#### Application

```text
eng-start.py
    |
    +-> card/add/menu.py
    +-> card/edit/menu.py
    +-> quiz/new.py
    +-> quiz/retry.py
    +-> stats/view.py
    +-> settings/menus.py
    +-> settings/helpers/load.py
    +-> settings/helpers/save.py
```

#### Flashcard creation

```text
card/add/menu.py
    |
    +-> manual_entry.py
    |       +-> helpers/single/
    |
    +-> api_entry/single.py
    |       +-> helpers/api.py
    |       +-> helpers/single/
    |       +-> settings/helpers/
    |       +-> data/
    |
    +-> api_entry/batch.py
            +-> helpers/batch/
```

```text
helpers/batch/  -> helpers/single/
                -> helpers/api.py
                -> settings/helpers/
                -> data/

helpers/single/ -> settings/helpers/
                -> data/

helpers/api.py  -> settings/helpers/
```

Batch creation reuses individual flashcard operations.
Single-card helpers remain independent of batch-specific helpers.

#### Flashcard editing

```text
card/edit/menu.py
    |
    +-> data/open.py
    +-> data/find_cards.py
```

#### Quiz

```text
quiz/new.py
    |
    +-> data/open.py
    +-> data/quiz_selection.py
    +-> quiz/session.py

quiz/retry.py
    |
    +-> data/open.py
    +-> data/find_quizzes.py
    +-> quiz/session.py

quiz/session.py
    |
    +-> data/quiz_history.py
```

New quizzes and retries share the same quiz session logic.

#### Statistics

```text
stats/view.py
    |
    +-> data/open.py
    +-> data/statistics.py
            |
            +-> data/quiz_history.py
```

#### Settings

```text
settings/menus.py
    |
    +-> helpers/env.py
    +-> helpers/link.py
    +-> helpers/check.py
    +-> helpers/load.py
    +-> helpers/save.py
```

Internal dependencies within `settings/helpers/`:

```text
load.py  -> env.py
         -> check.py
         -> link.py

save.py  -> env.py
         -> check.py

check.py -> link.py
```

#### Database

Internal dependencies within `data/`:

```text
create_card.py  -> open.py
find_cards.py   -> open.py
statistics.py   -> quiz_history.py
```

Database modules remain independent of application menus and
feature-specific helpers.

### Dependency direction

Dependencies generally flow from higher-level modules towards
lower-level modules.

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

Lower-level modules should remain independent of the user workflows
that use them. This allows shared operations to be reused and tested
individually while reducing the risk of circular imports.