# Module Dependencies

This document describes the internal dependencies of Eng-Track,
from the lowest-level helpers to the main entry point.

[Return to the Project Directory Structure](FileStructure.md)

## How to Read

```text
A.py [2]
├──> B.py
└──> C.py
```

- `A.py` is directly imported by `B.py` and `C.py`.
- `[2]` indicates the number of files directly importing `A.py`.
- Follow each importing file upward to trace further dependencies.
- Standard library and external package imports are excluded.

Each level contains files whose internal dependencies belong
to lower levels.

## Level 0 — Independent Modules

These files do not import other Eng-Track modules.

```text
data/helpers/open_db.py [13]
├──> data/helpers/create_card.py
├──> data/helpers/files.py
├──> data/helpers/find_cards.py
├──> data/helpers/transfer_db.py
├──> card/add/helpers/single/check.py
├──> card/add/helpers/single/save.py
├──> card/add/helpers/batch/txt.py
├──> card/add/api_entry/single.py
├──> card/edit/menu.py
├──> quiz/new.py
├──> quiz/retry.py
├──> set/transfer.py
└──> stats/view.py

data/helpers/quiz_history.py [2]
├──> data/helpers/statistics.py
└──> quiz/session.py

data/helpers/quiz_selection.py [1]
└──> quiz/new.py

data/helpers/find_quizzes.py [1]
└──> quiz/retry.py

set/helpers/link.py [4]
├──> set/helpers/check.py
├──> set/helpers/load.py
├──> set/menus.py
└──> card/add/helpers/api.py

set/helpers/env.py [3]
├──> set/helpers/load.py
├──> set/helpers/save.py
└──> set/menus.py

card/add/helpers/batch/report.py [2]
├──> card/add/helpers/batch/txt.py
└──> card/add/helpers/batch/run.py
```

## Level 1 — Database and Validation Helpers

```text
data/helpers/create_card.py [1]
└──> card/add/helpers/single/save.py

data/helpers/files.py [2]
├──> card/add/helpers/batch/txt.py
└──> set/transfer.py

data/helpers/find_cards.py [1]
└──> card/edit/menu.py

data/helpers/statistics.py [1]
└──> stats/view.py

data/helpers/transfer_db.py [1]
└──> set/transfer.py

set/helpers/check.py [3]
├──> set/helpers/load.py
├──> set/helpers/save.py
└──> set/menus.py

quiz/session.py [2]
├──> quiz/new.py
└──> quiz/retry.py
```

## Level 2 — Settings and Feature Modules

```text
set/helpers/load.py [7]
├──> card/add/helpers/api.py
├──> card/add/helpers/single/check.py
├──> card/add/helpers/batch/show.py
├──> card/add/helpers/batch/run.py
├──> card/add/api_entry/single.py
├──> set/menus.py
└──> eng-start.py

set/helpers/save.py [6]
├──> card/add/helpers/single/check.py
├──> card/add/helpers/batch/show.py
├──> card/add/helpers/batch/run.py
├──> card/add/api_entry/single.py
├──> set/menus.py
└──> eng-start.py

set/transfer.py [1]
└──> set/menus.py

card/edit/menu.py [1]
└──> eng-start.py

quiz/new.py [1]
└──> eng-start.py

quiz/retry.py [1]
└──> eng-start.py

stats/view.py [1]
└──> eng-start.py
```

## Level 3 — Translation and Card Validation

```text
card/add/helpers/api.py [2]
├──> card/add/api_entry/single.py
└──> card/add/helpers/batch/run.py

card/add/helpers/single/check.py [5]
├──> card/add/helpers/single/save.py
├──> card/add/helpers/batch/txt.py
├──> card/add/helpers/batch/run.py
├──> card/add/api_entry/single.py
└──> card/add/manual_entry.py

card/add/helpers/batch/show.py [2]
├──> card/add/helpers/batch/run.py
└──> card/add/api_entry/batch.py

set/menus.py [1]
└──> eng-start.py
```

## Level 4 — Card Creation Helper

```text
card/add/helpers/single/save.py [4]
├──> card/add/helpers/batch/txt.py
├──> card/add/helpers/batch/run.py
├──> card/add/api_entry/single.py
└──> card/add/manual_entry.py
```

## Level 5 — Card Creation Workflows

```text
card/add/helpers/batch/txt.py [1]
└──> card/add/api_entry/batch.py

card/add/helpers/batch/run.py [1]
└──> card/add/api_entry/batch.py

card/add/api_entry/single.py [1]
└──> card/add/menu.py

card/add/manual_entry.py [1]
└──> card/add/menu.py
```

## Level 6 — Batch Entry

```text
card/add/api_entry/batch.py [1]
└──> card/add/menu.py
```

## Level 7 — Card Creation Menu

```text
card/add/menu.py [1]
└──> eng-start.py
```

## Level 8 — Main Entry Point

```text
eng-start.py [0]
```

The application starts here.

## Dependency Example

Changing `data/helpers/files.py` may affect both batch card
creation and JSON data management.

```text
data/helpers/files.py
│
├──> card/add/helpers/batch/txt.py
│    └──> card/add/api_entry/batch.py
│         └──> card/add/menu.py
│              └──> eng-start.py
│
└──> set/transfer.py
     └──> set/menus.py
          └──> eng-start.py
```

## Most Shared Modules

| Module | Direct importers |
|---|---:|
| `data/helpers/open_db.py` | 13 |
| `set/helpers/load.py` | 7 |
| `set/helpers/save.py` | 6 |
| `card/add/helpers/single/check.py` | 5 |
| `card/add/helpers/single/save.py` | 4 |
| `set/helpers/link.py` | 4 |
| `set/helpers/env.py` | 3 |
| `set/helpers/check.py` | 3 |

Review the importing modules when changing shared functions,
parameters or return values.

[Return to the Project Directory Structure](FileStructure.md)