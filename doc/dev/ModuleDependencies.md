<p align="center">
  <img src="../assets/3.png"
       width="150"
       height="150"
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
| Application Python files | 44 |
| Development tools | 6 |
| Total Python files | 50 |
| Direct internal imports | 168 |
| Dependency levels | 10 |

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
set/helpers/app_prompts.py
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
data/helpers/open_db.py [17]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/single/check.py
  -> card/add/helpers/single/save.py
  -> card/edit/menu.py
  -> data/helpers/create_card.py
  -> data/helpers/files.py
  -> data/helpers/find_cards.py
  -> data/helpers/transfer_db.py
  -> data/helpers/validation.py
  -> dev_tools/preview.py
  -> dev_tools/sandbox.py
  -> quiz/menu.py
  -> quiz/retry.py
  -> quiz/session.py
  -> set/transfer.py
  -> stats/view.py

set/helpers/app_limits.py [13]
  -> card/add/helpers/batch/show.py
  -> data/helpers/quiz_history.py
  -> data/helpers/validation.py
  -> quiz/manual.py
  -> quiz/menu.py
  -> quiz/priority.py
  -> quiz/review.py
  -> quiz/session.py
  -> set/helpers/app_prompts.py
  -> set/helpers/search_pagination.py
  -> set/helpers/translation_settings.py
  -> set/menus.py
  -> set/transfer.py

set/helpers/app_env.py [8]
  -> dev_tools/preview.py
  -> dev_tools/sandbox.py
  -> eng-start.py
  -> set/helpers/api_key.py
  -> set/helpers/monthly_usage.py
  -> set/helpers/translation_settings.py
  -> set/helpers/ui_language.py
  -> set/menus.py

data/helpers/hints.py [4]
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/single/save.py
  -> card/edit/menu.py
  -> data/helpers/transfer_db.py

set/helpers/google_urls.py [4]
  -> card/add/helpers/api.py
  -> set/helpers/api_key.py
  -> set/helpers/google_guides.py
  -> set/menus.py

card/add/helpers/batch/report.py [3]
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/txt.py
  -> dev_tools/preview.py

data/helpers/quiz_selection.py [3]
  -> dev_tools/preview.py
  -> quiz/menu.py
  -> quiz/review.py

data/helpers/find_quizzes.py [2]
  -> quiz/retry.py
  -> quiz/session.py

data/helpers/statistics.py [1]
  -> stats/view.py

dev_tools/check.py [0]

dev_tools/check_docs.py [0]

dev_tools/check_lang.py [0]

dev_tools/dependencies.py [0]
```

---

## Level 1

```text
data/helpers/validation.py [6]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/single/save.py
  -> data/helpers/transfer_db.py
  -> set/helpers/app_prompts.py

set/helpers/google_guides.py [6]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/show.py
  -> card/add/helpers/single/check.py
  -> dev_tools/preview.py
  -> set/menus.py

data/helpers/find_cards.py [5]
  -> card/edit/menu.py
  -> data/helpers/create_card.py
  -> dev_tools/sandbox.py
  -> quiz/manual.py
  -> quiz/session.py

set/helpers/translation_settings.py [4]
  -> card/add/helpers/api.py
  -> card/add/helpers/single/check.py
  -> set/helpers/monthly_usage.py
  -> set/menus.py

data/helpers/quiz_history.py [3]
  -> dev_tools/preview.py
  -> dev_tools/sandbox.py
  -> quiz/session.py

set/helpers/ui_language.py [3]
  -> dev_tools/preview.py
  -> eng-start.py
  -> set/menus.py
```

---

## Level 2

```text
set/helpers/app_prompts.py [19]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/single/save.py
  -> card/add/menu.py
  -> card/edit/menu.py
  -> data/helpers/files.py
  -> dev_tools/preview.py
  -> eng-start.py
  -> quiz/helpers/prompts.py
  -> quiz/manual.py
  -> quiz/menu.py
  -> quiz/priority.py
  -> quiz/retry.py
  -> quiz/session.py
  -> set/helpers/api_key.py
  -> set/helpers/search_pagination.py
  -> set/menus.py
  -> set/transfer.py
  -> stats/view.py

set/helpers/monthly_usage.py [5]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/show.py
  -> card/add/helpers/single/check.py
  -> set/menus.py

data/helpers/create_card.py [3]
  -> card/add/helpers/single/save.py
  -> dev_tools/preview.py
  -> dev_tools/sandbox.py

data/helpers/transfer_db.py [1]
  -> set/transfer.py
```

---

## Level 3

```text
quiz/session.py [5]
  -> dev_tools/preview.py
  -> quiz/manual.py
  -> quiz/priority.py
  -> quiz/retry.py
  -> quiz/review.py

set/helpers/api_key.py [3]
  -> card/add/helpers/api.py
  -> card/add/helpers/single/check.py
  -> set/menus.py

set/helpers/search_pagination.py [3]
  -> card/edit/menu.py
  -> quiz/manual.py
  -> quiz/retry.py

card/add/helpers/batch/show.py [2]
  -> card/add/api_entry/batch.py
  -> card/add/helpers/batch/run.py

data/helpers/files.py [2]
  -> card/add/helpers/batch/txt.py
  -> set/transfer.py

quiz/helpers/prompts.py [2]
  -> quiz/priority.py
  -> quiz/review.py

stats/view.py [2]
  -> dev_tools/preview.py
  -> eng-start.py
```

---

## Level 4

```text
card/add/helpers/single/check.py [6]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/single/save.py
  -> card/add/manual_entry.py
  -> dev_tools/preview.py

card/add/helpers/api.py [3]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> dev_tools/preview.py

card/edit/menu.py [2]
  -> dev_tools/preview.py
  -> eng-start.py

quiz/manual.py [2]
  -> dev_tools/preview.py
  -> quiz/menu.py

quiz/priority.py [2]
  -> dev_tools/preview.py
  -> quiz/menu.py

quiz/retry.py [2]
  -> dev_tools/preview.py
  -> eng-start.py

quiz/review.py [2]
  -> dev_tools/preview.py
  -> quiz/menu.py

set/transfer.py [2]
  -> dev_tools/preview.py
  -> set/menus.py
```

---

## Level 5

```text
card/add/helpers/single/save.py [4]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/manual_entry.py
  -> dev_tools/preview.py

card/add/helpers/batch/txt.py [2]
  -> card/add/api_entry/batch.py
  -> dev_tools/preview.py

set/menus.py [2]
  -> dev_tools/preview.py
  -> eng-start.py

quiz/menu.py [1]
  -> eng-start.py
```

---

## Level 6

```text
card/add/api_entry/single.py [2]
  -> card/add/menu.py
  -> dev_tools/preview.py

card/add/manual_entry.py [2]
  -> card/add/menu.py
  -> dev_tools/preview.py

card/add/helpers/batch/run.py [1]
  -> card/add/api_entry/batch.py
```

---

## Level 7

```text
card/add/api_entry/batch.py [2]
  -> card/add/menu.py
  -> dev_tools/preview.py
```

---

## Level 8

```text
card/add/menu.py [1]
  -> eng-start.py

dev_tools/preview.py [1]
  -> dev_tools/sandbox.py
```

---

## Level 9

```text
dev_tools/sandbox.py [0]

eng-start.py [0]
```

---

## Maintenance notes

Changes to heavily shared modules may affect several
application workflows.

Pay particular attention to:

- `set/helpers/app_prompts.py`
- `data/helpers/open_db.py`
- `set/helpers/app_env.py`
- `set/helpers/app_limits.py`

`dev_tools/check_lang.py` is a standalone development tool.
It reads application source files and language files without
importing the application.

---

[Return to File Structure](FileStructure.md)

[Return to README](../../README.md) |
[返回繁體中文首頁](../../README.zh-TW.md)