<p align="center">
  <img src="../assets/eng-track-logo.png"
       width="100"
       height="100"
       alt="Eng-Track">
</p>

# Module Dependencies

This document describes the internal dependencies of Eng-Track,
from independent modules to the main entry point.

[Return to File Structure](FileStructure.md) |
[Developer Guide](DeveloperGuide.md)

---

## Overview

| Item | Count |
| --- | ---: |
| Application Python files | 38 |
| Development tools | 1 |
| Total Python files | 39 |
| Direct internal imports | 100 |
| Dependency levels | 9 |

---

## How to read

```text
A.py [2]
  -> B.py
  -> C.py
```

- `B.py` and `C.py` directly import `A.py`.
- `[2]` indicates the number of importing files.
- Each importing file counts once.
- Follow the importing files upwards to trace further dependencies.

Level 0 contains files with no internal imports.

Each higher level imports modules from lower levels.

For example, a change to shared input validation may affect
automatic review through the following path.

```text
set/helpers/prompts.py
  -> quiz/helpers/prompts.py
      -> quiz/review.py
          -> quiz/menu.py
              -> eng-start.py
```

Only direct internal Python imports are included.
Standard library imports and file access are excluded.

---

## Level 0

```text
set/helpers/prompts.py [17]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/single/save.py
  -> card/add/menu.py
  -> card/edit/menu.py
  -> data/helpers/files.py
  -> eng-start.py
  -> quiz/helpers/prompts.py
  -> quiz/manual.py
  -> quiz/menu.py
  -> quiz/priority.py
  -> quiz/retry.py
  -> quiz/session.py
  -> set/helpers/save.py
  -> set/menus.py
  -> set/transfer.py
  -> stats/view.py

data/helpers/open_db.py [13]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/single/check.py
  -> card/add/helpers/single/save.py
  -> card/edit/menu.py
  -> data/helpers/create_card.py
  -> data/helpers/files.py
  -> data/helpers/find_cards.py
  -> data/helpers/transfer_db.py
  -> quiz/menu.py
  -> quiz/retry.py
  -> set/transfer.py
  -> stats/view.py

set/helpers/link.py [4]
  -> card/add/helpers/api.py
  -> set/helpers/check.py
  -> set/helpers/load.py
  -> set/menus.py

data/helpers/quiz_selection.py [3]
  -> quiz/manual.py
  -> quiz/menu.py
  -> quiz/review.py

set/helpers/env.py [3]
  -> set/helpers/load.py
  -> set/helpers/save.py
  -> set/menus.py

card/add/helpers/batch/report.py [2]
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/txt.py

data/helpers/quiz_history.py [2]
  -> data/helpers/statistics.py
  -> quiz/session.py

data/helpers/find_quizzes.py [1]
  -> quiz/retry.py

dev_tools/check_lang.py [0]
```

---

## Level 1

```text
quiz/session.py [4]
  -> quiz/manual.py
  -> quiz/priority.py
  -> quiz/retry.py
  -> quiz/review.py

set/helpers/check.py [3]
  -> set/helpers/load.py
  -> set/helpers/save.py
  -> set/menus.py

data/helpers/files.py [2]
  -> card/add/helpers/batch/txt.py
  -> set/transfer.py

quiz/helpers/prompts.py [2]
  -> quiz/priority.py
  -> quiz/review.py

data/helpers/create_card.py [1]
  -> card/add/helpers/single/save.py

data/helpers/find_cards.py [1]
  -> card/edit/menu.py

data/helpers/statistics.py [1]
  -> stats/view.py

data/helpers/transfer_db.py [1]
  -> set/transfer.py
```

---

## Level 2

```text
set/helpers/load.py [7]
  -> card/add/api_entry/single.py
  -> card/add/helpers/api.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/show.py
  -> card/add/helpers/single/check.py
  -> eng-start.py
  -> set/menus.py

set/helpers/save.py [6]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/show.py
  -> card/add/helpers/single/check.py
  -> eng-start.py
  -> set/menus.py

card/edit/menu.py [1]
  -> eng-start.py

quiz/manual.py [1]
  -> quiz/menu.py

quiz/priority.py [1]
  -> quiz/menu.py

quiz/retry.py [1]
  -> eng-start.py

quiz/review.py [1]
  -> quiz/menu.py

set/transfer.py [1]
  -> set/menus.py

stats/view.py [1]
  -> eng-start.py
```

---

## Level 3

```text
card/add/helpers/single/check.py [5]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/single/save.py
  -> card/add/manual_entry.py

card/add/helpers/api.py [2]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py

card/add/helpers/batch/show.py [2]
  -> card/add/api_entry/batch.py
  -> card/add/helpers/batch/run.py

quiz/menu.py [1]
  -> eng-start.py

set/menus.py [1]
  -> eng-start.py
```

---

## Level 4

```text
card/add/helpers/single/save.py [3]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/manual_entry.py

card/add/helpers/batch/txt.py [1]
  -> card/add/api_entry/batch.py
```

---

## Level 5

```text
card/add/api_entry/single.py [1]
  -> card/add/menu.py

card/add/helpers/batch/run.py [1]
  -> card/add/api_entry/batch.py

card/add/manual_entry.py [1]
  -> card/add/menu.py
```

---

## Level 6

```text
card/add/api_entry/batch.py [1]
  -> card/add/menu.py
```

---

## Level 7

```text
card/add/menu.py [1]
  -> eng-start.py
```

---

## Level 8

```text
eng-start.py [0]
```

---

## Maintenance notes

Changes to heavily shared modules may affect several
application workflows.

Pay particular attention to:

- `set/helpers/prompts.py`
- `data/helpers/open_db.py`
- `set/helpers/load.py`
- `set/helpers/save.py`

`dev_tools/check_lang.py` is a standalone development tool.
It reads application source files and language files without
importing the application.

---

[Return to File Structure](FileStructure.md)

[Return to README](../../README.md) |
[返回繁體中文首頁](../../README.zh-TW.md)