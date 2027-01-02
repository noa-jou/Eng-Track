<p align="center">
  <img src="../pic/3.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Module Dependencies

[Return to File Structure](FileStructure.md) |
[Developer Guide](DeveloperGuide.md) |
[Development Tools](DevTools.md)

---

## Overview

Start with the file you plan to change.

Follow the arrows to find which files import it
and which features may need testing.

| Item | Count |
| --- | ---: |
| Application Python files | 45 |
| Development tools | 6 |
| Total Python files | 51 |
| Direct internal imports | 176 |
| Dependency levels | 10 |

The totals cover the application and Python files
directly under `dev_tools/`.

They exclude `dev_tools/tests/`.

---

## How to read the map

```text
set/helpers/search_pagination.py [3]
  -> card/edit/menu.py
  -> quiz/new/manual.py
  -> quiz/retry.py
```

`A -> B` means B imports A. Here, `[3]` counts the files that import the pagination helper.

After changing it, check card editing, manual quiz
selection and quiz retries.

To trace a change further, look up one of those files
in its own level.

For example, one path reaches the main menu through
the quiz menu.

```text
set/helpers/search_pagination.py
  -> quiz/new/manual.py
      -> quiz/new/menu.py
          -> eng-start.py
```

### Reading the numbers

- Each importing file counts once, even if it imports
  several functions.
- `[0]` means no other file in this map imports the
  module. A script may still run directly.
- Level 0 contains modules with no internal imports.
- Each other module sits one level above its
  highest-level dependency.

The map shows direct internal Python imports.

Standard library imports, file access and commands
started through subprocesses are excluded.

`dev_tools/check.py` is at Level 0 because it imports no project
modules. It runs the other checks in separate processes.

---

## Level 0

```text
data/helpers/open_db.py [16]
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/card_form.py
  -> card/edit/menu.py
  -> data/helpers/card_transfer.py
  -> data/helpers/card_validation.py
  -> data/helpers/create_card.py
  -> data/helpers/local_files.py
  -> data/helpers/lock_db.py
  -> data/helpers/manage_cards.py
  -> dev_tools/preview.py
  -> dev_tools/sandbox.py
  -> quiz/helpers/session.py
  -> quiz/new/menu.py
  -> quiz/retry.py
  -> set/card_transfer_menu.py
  -> stats/view.py

set/helpers/app_limits.py [13]
  -> card/add/helpers/batch/show.py
  -> data/helpers/card_validation.py
  -> data/helpers/quiz_history.py
  -> quiz/helpers/session.py
  -> quiz/new/manual.py
  -> quiz/new/menu.py
  -> quiz/new/priority.py
  -> quiz/new/review.py
  -> set/card_transfer_menu.py
  -> set/helpers/app_prompts.py
  -> set/helpers/search_pagination.py
  -> set/helpers/translation_settings.py
  -> set/menus.py

set/helpers/app_env.py [8]
  -> dev_tools/preview.py
  -> dev_tools/sandbox.py
  -> eng-start.py
  -> set/helpers/api_key.py
  -> set/helpers/monthly_usage.py
  -> set/helpers/translation_settings.py
  -> set/helpers/ui_language.py
  -> set/menus.py

data/helpers/card_hints.py [5]
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/card_form.py
  -> card/edit/menu.py
  -> data/helpers/card_transfer.py
  -> data/helpers/create_card.py

set/helpers/google_urls.py [4]
  -> card/add/helpers/google_api.py
  -> set/helpers/api_key.py
  -> set/helpers/google_display.py
  -> set/menus.py

card/add/helpers/batch/report.py [3]
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/txt.py
  -> dev_tools/preview.py

data/helpers/find_quizzes.py [3]
  -> quiz/helpers/session.py
  -> quiz/new/priority.py
  -> quiz/retry.py

data/helpers/quiz_selection.py [3]
  -> dev_tools/preview.py
  -> quiz/new/menu.py
  -> quiz/new/review.py

data/helpers/app_statistics.py [1]
  -> stats/view.py

dev_tools/check.py [0]

dev_tools/check_docs.py [0]

dev_tools/dependencies.py [0]
```

---

## Level 1

```text
data/helpers/card_validation.py [8]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/card_form.py
  -> data/helpers/card_transfer.py
  -> data/helpers/create_card.py
  -> data/helpers/manage_cards.py
  -> set/helpers/app_prompts.py

set/helpers/google_display.py [5]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/show.py
  -> card/add/helpers/prepare_web.py
  -> dev_tools/preview.py
  -> set/menus.py

set/helpers/ui_language.py [4]
  -> dev_tools/check_lang.py
  -> dev_tools/preview.py
  -> eng-start.py
  -> set/menus.py

data/helpers/quiz_history.py [3]
  -> dev_tools/preview.py
  -> dev_tools/sandbox.py
  -> quiz/helpers/session.py

set/helpers/translation_settings.py [3]
  -> card/add/helpers/google_api.py
  -> set/helpers/monthly_usage.py
  -> set/menus.py

data/helpers/lock_db.py [1]
  -> eng-start.py
```

---

## Level 2

```text
set/helpers/app_prompts.py [19]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/card_form.py
  -> card/add/menu.py
  -> card/edit/menu.py
  -> data/helpers/local_files.py
  -> dev_tools/preview.py
  -> eng-start.py
  -> quiz/helpers/prompts.py
  -> quiz/helpers/session.py
  -> quiz/new/manual.py
  -> quiz/new/menu.py
  -> quiz/new/priority.py
  -> quiz/retry.py
  -> set/card_transfer_menu.py
  -> set/helpers/api_key.py
  -> set/helpers/search_pagination.py
  -> set/menus.py
  -> stats/view.py

data/helpers/manage_cards.py [9]
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/card_form.py
  -> card/edit/menu.py
  -> data/helpers/create_card.py
  -> dev_tools/sandbox.py
  -> quiz/helpers/session.py
  -> quiz/new/manual.py
  -> set/card_transfer_menu.py

set/helpers/monthly_usage.py [6]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/batch/show.py
  -> card/add/helpers/batch/txt.py
  -> card/add/helpers/prepare_web.py
  -> set/menus.py

dev_tools/check_lang.py [0]
```

---

## Level 3

```text
data/helpers/create_card.py [5]
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/card_form.py
  -> data/helpers/card_transfer.py
  -> dev_tools/preview.py
  -> dev_tools/sandbox.py

quiz/helpers/session.py [5]
  -> dev_tools/preview.py
  -> quiz/new/manual.py
  -> quiz/new/priority.py
  -> quiz/new/review.py
  -> quiz/retry.py

set/helpers/api_key.py [3]
  -> card/add/helpers/google_api.py
  -> card/add/helpers/prepare_web.py
  -> set/menus.py

set/helpers/search_pagination.py [3]
  -> card/edit/menu.py
  -> quiz/new/manual.py
  -> quiz/retry.py

card/add/helpers/batch/show.py [2]
  -> card/add/api_entry/batch.py
  -> card/add/helpers/batch/run.py

data/helpers/local_files.py [2]
  -> card/add/helpers/batch/txt.py
  -> set/card_transfer_menu.py

quiz/helpers/prompts.py [2]
  -> quiz/new/priority.py
  -> quiz/new/review.py

stats/view.py [2]
  -> dev_tools/preview.py
  -> eng-start.py
```

---

## Level 4

```text
card/add/helpers/card_form.py [4]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/manual_entry.py
  -> dev_tools/preview.py

card/add/helpers/google_api.py [4]
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py
  -> card/add/helpers/prepare_web.py
  -> dev_tools/preview.py

card/add/helpers/batch/txt.py [2]
  -> card/add/api_entry/batch.py
  -> dev_tools/preview.py

card/edit/menu.py [2]
  -> dev_tools/preview.py
  -> eng-start.py

quiz/new/manual.py [2]
  -> dev_tools/preview.py
  -> quiz/new/menu.py

quiz/new/priority.py [2]
  -> dev_tools/preview.py
  -> quiz/new/menu.py

quiz/new/review.py [2]
  -> dev_tools/preview.py
  -> quiz/new/menu.py

quiz/retry.py [2]
  -> dev_tools/preview.py
  -> eng-start.py

data/helpers/card_transfer.py [1]
  -> set/card_transfer_menu.py
```

---

## Level 5

```text
card/add/helpers/prepare_web.py [3]
  -> card/add/api_entry/batch.py
  -> card/add/api_entry/single.py
  -> card/add/helpers/batch/run.py

card/add/manual_entry.py [2]
  -> card/add/menu.py
  -> dev_tools/preview.py

set/card_transfer_menu.py [2]
  -> dev_tools/preview.py
  -> set/menus.py

quiz/new/menu.py [1]
  -> eng-start.py
```

---

## Level 6

```text
card/add/api_entry/single.py [2]
  -> card/add/menu.py
  -> dev_tools/preview.py

set/menus.py [2]
  -> dev_tools/preview.py
  -> eng-start.py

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

After changing internal imports, run these commands
from the project root.

```bash
python3 dev_tools/dependencies.py --write
python3 dev_tools/check.py
```

The first command refreshes the overview counts and
all numbered dependency levels.

Keep handwritten explanations outside those sections.

Review and commit the updated dependency map together
with the code changes.

---

[Return to File Structure](FileStructure.md)

[Return to README](https://github.com/noa-jou/Eng-Track/blob/main/README.md) |
[返回繁體中文首頁](https://github.com/noa-jou/Eng-Track/blob/main/README.zh-TW.md)