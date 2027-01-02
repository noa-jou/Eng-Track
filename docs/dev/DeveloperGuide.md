<p align="center">
  <img src="../pic/1.png" width="150" height="150" alt="Eng-Track">
</p>

# Developer Guide

## Contents

1. [Design decisions](#design-decisions)
   - [Code organisation](#code-organisation)
   - [Database design](#database-design)
   - [Keyboard conventions](#keyboard-conventions)
2. [How the rules work in practice](#how-the-rules-work-in-practice)
   - [Card validation](#card-validation)
   - [Saving cards and importing JSON](#saving-cards-and-importing-json)
   - [Translation allowance](#translation-allowance)
   - [Quizzes and retries](#quizzes-and-retries)
   - [Interface messages](#interface-messages)
3. [Where to find the code](#where-to-find-the-code)

For commands, previews, sandbox sessions and tests,
see [Development Tools](DevTools.md).

---

## Design decisions

### Code organisation

Keep each file focused on one task.

When deciding whether to share code, ask
**which parts should change together?**

Edit and manual quiz selection share the same search rules.
A learner who finds a card by its note in Edit should be able
to find it the same way when choosing quiz questions.

| Responsibility | Example |
| --- | --- |
| Menus and forms | Ask for a search term and display the results. |
| Feature logic | Open the selected card for editing or add it to a quiz. |
| Data helpers | Find matching cards for both features. |

Keep feature-specific helpers near their callers.

Use descriptive names, write docstrings in English and
explain non-obvious decisions in comments.

### Database design

**A card keeps its identity when its spelling changes.**

Each row in `quiz_items` links a quiz to a card by ID.

The primary key `(quiz_id, card_id)` prevents a card
from appearing twice in the same quiz.

Quiz history reads the current spelling from `cards`.
Correcting a typo updates earlier results without changing
the grades.

Deleting a card removes its quiz items through
`ON DELETE CASCADE`.

Scores and statistics reflect the remaining cards.
Empty quizzes disappear from search and statistics,
but their codes stay reserved.

**Why does a related word survive deletion?**

A quiz result belongs to a particular card.
A related word can still help the learner even if it
has no card of its own.

Suppose `study` lists `studying` as a related word.

SQLite stores the spelling until a matching card exists.
A trigger then links the cards.

Both cards display the same link.

If `studying` is deleted, `study` keeps the spelling
as a related word.

### Keyboard conventions

- **`Y`** confirms the action named on screen.
- **Enter** takes the displayed default.
- **`0`** usually leaves the current step.
  It can also be a valid number.

Use `0 \ Enter = Back` only when both keys lead
to the same place.

Otherwise, show each action on a separate line.

| Prompt | `Y` | Enter | `0` |
| --- | --- | --- | --- |
| Standard submenu | — | Back | Back |
| Send one word to Google | Send | Send | Back |
| Delete, import or export | Confirm | Cancel | Cancel |
| Difficulty quota | — | Back | Zero questions |
| Final quiz confirmation | Start | Ask again | Cancel |

In search results, Enter advances one page or returns
to search on the last page.

`0` returns to search from any page.

When viewing a flashcard or continuing manual selection,
`0` returns to the remaining results and Enter starts a new search.

After a successful edit, display the updated flashcard.

---

## How the rules work in practice

### Card validation

Apply the same spelling rules to forms, edits,
TXT files and JSON imports.

Check the original text before trimming it
so a leading Tab is detected.

Split stored clues and notes before validating
their contents.

In `"C++" + 語言`, the two values are `C++` and `語言`.

The quotation marks protect the literal plus signs.

### Saving cards and importing JSON

**What should succeed or fail together?**

This determines who commits the database changes.

A card and its related words form one transaction.

A TXT batch saves each card independently so earlier
work survives an interruption.

```text
save_new_card()          Opens and closes the connection
└── create_card()        Commits the card and related words together
    └── insert_card()    Validates and inserts one row into cards
```

#### `save_new_card()`

Use this when you need a database connection.

It returns the card ID or `None` for a duplicate.

#### `create_card()`

Use this with an existing connection when one card
can be committed independently.

If saving a related word fails, the entire card rolls back.

#### `insert_card()`

Use this when the caller manages a larger transaction.

It returns `(card_id, normalised_spelling)` and leaves
the commit to the caller.

#### Why does JSON import use `insert_card()`?

JSON import sets invalid entries aside and writes
all valid changes in one transaction.

It merges distinct clues and notes, keeps the higher
difficulty and adds missing links last.

This lets `study` and `studying` appear in either order.

Calling `create_card()` could commit part of the import
too early.

Using `insert_card()` allows the importer to roll back
all changes if a database write fails.

### Translation allowance

A successful translation uses the service even if
the user later discards the card.

Count each non-blank translation when it arrives.

Batch checks the entire selection before sending anything.

Both modes check the remaining allowance before
each request.

The local limit counts words.
Google bills by character.

### Quizzes and retries

The three quiz modes choose cards differently.
They share the same grading rules.

Each retry creates an independent quiz with its own code.

**Finishing selection and starting a quiz are
separate decisions.**

Only `Y` at the start prompt begins a quiz or retry.

| Manual selection | `Y` | `L` | `0` | Enter |
| --- | --- | --- | --- | --- |
| Card added, room for more | Finish selection | List words | Back to results | New search |
| List open, room for more | Finish selection | — | Back to results | New search |
| All cards selected or 50 reached | Start quiz | List words | Discard selection | — |
| Full list open or final preview | Start quiz | — | Discard selection | — |

If no matches remain, both `0` and Enter return to search.

A dash means the key is unavailable.

At the spelling prompt, a blank answer counts as incorrect.

Typing `0` stops the quiz and leaves the question unanswered.

| Input | Stored result | Counts as answered |
| --- | --- | --- |
| Correct spelling | `1` | Yes |
| Incorrect spelling | `0` | Yes |
| Blank answer | `0` | Yes |
| Unanswered question | `NULL` | No |

This is why `COUNT(i.result)` counts both correct
and incorrect answers while excluding unanswered questions.

See Quiz Design in [English](../use/en/QuizDesign.md)
or [繁體中文](../use/zh/QuizDesign.md)
for the selection rules.

### Interface messages

Share wording when the action has the same meaning.

All three searches use `common_search_prompt`.

Keep feature-specific instructions in their own
language files.

Shared labels such as `{common_choose_option}`
expand once when messages load.

Python fills in values such as `{count}` later.

Avoid nesting shared labels.

---

## Where to find the code

| Task | Start here |
| --- | --- |
| Tables, triggers and upgrades | [schema.sql](https://github.com/noa-jou/Eng-Track/blob/main/data/schema.sql), [open_db.py](https://github.com/noa-jou/Eng-Track/blob/main/data/helpers/open_db.py) |
| Input and pagination | [app_prompts.py](https://github.com/noa-jou/Eng-Track/blob/main/set/helpers/app_prompts.py), [search_pagination.py](https://github.com/noa-jou/Eng-Track/blob/main/set/helpers/search_pagination.py) |
| Card forms and searches | [card_form.py](https://github.com/noa-jou/Eng-Track/blob/main/card/add/helpers/card_form.py), [manage_cards.py](https://github.com/noa-jou/Eng-Track/blob/main/data/helpers/manage_cards.py) |
| Validation and hint formatting | [card_validation.py](https://github.com/noa-jou/Eng-Track/blob/main/data/helpers/card_validation.py), [card_hints.py](https://github.com/noa-jou/Eng-Track/blob/main/data/helpers/card_hints.py) |
| Saving cards and JSON transfers | [create_card.py](https://github.com/noa-jou/Eng-Track/blob/main/data/helpers/create_card.py), [card_transfer.py](https://github.com/noa-jou/Eng-Track/blob/main/data/helpers/card_transfer.py) |
| TXT inspection and batch processing | [txt.py](https://github.com/noa-jou/Eng-Track/blob/main/card/add/helpers/batch/txt.py), [run.py](https://github.com/noa-jou/Eng-Track/blob/main/card/add/helpers/batch/run.py) |
| Translation and usage | [prepare_web.py](https://github.com/noa-jou/Eng-Track/blob/main/card/add/helpers/prepare_web.py), [monthly_usage.py](https://github.com/noa-jou/Eng-Track/blob/main/set/helpers/monthly_usage.py) |
| Quiz selection | [manual.py](https://github.com/noa-jou/Eng-Track/blob/main/quiz/new/manual.py), [review.py](https://github.com/noa-jou/Eng-Track/blob/main/quiz/new/review.py), [priority.py](https://github.com/noa-jou/Eng-Track/blob/main/quiz/new/priority.py) |
| Grading, history and retries | [session.py](https://github.com/noa-jou/Eng-Track/blob/main/quiz/helpers/session.py), [quiz_history.py](https://github.com/noa-jou/Eng-Track/blob/main/data/helpers/quiz_history.py), [retry.py](https://github.com/noa-jou/Eng-Track/blob/main/quiz/retry.py) |
| Interface messages | [ui_language.py](https://github.com/noa-jou/Eng-Track/blob/main/set/helpers/ui_language.py), [English](https://github.com/noa-jou/Eng-Track/tree/main/set/lang/en/), [繁體中文](https://github.com/noa-jou/Eng-Track/tree/main/set/lang/zh/) |

For the complete project tree,
see [File Structure](FileStructure.md).

To find which files import a module,
see [Module Dependencies](ModuleDependencies.md).

---

[Back to contents](#contents) |
[Development Journal](../DevelopmentJournal.md) |
[Return to README](https://github.com/noa-jou/Eng-Track/blob/main/README.md) |
[返回繁體中文首頁](https://github.com/noa-jou/Eng-Track/blob/main/README.zh-TW.md)