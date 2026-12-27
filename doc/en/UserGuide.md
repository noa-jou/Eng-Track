<p align="center">
  <img src="../assets/8.png"
       width="150"
       height="150"
       alt="logo">
</p>

# Eng-Track User Guide

Eng-Track is a terminal-based vocabulary learning application.
Create your own flashcards, practise spelling and track your progress.

The main learning features work offline.
Automatic translation is an optional Google Cloud Translation service.

[繁體中文使用手冊](../zh/UserGuide.md)

## Contents

1. [Getting started](#1-getting-started)
2. [Settings](#2-settings)
3. [Creating flashcards](#3-creating-flashcards)
4. [Finding and editing flashcards](#4-finding-and-editing-flashcards)
5. [Spelling quizzes](#5-spelling-quizzes)
6. [Retrying a quiz](#6-retrying-a-quiz)
7. [Statistics](#7-statistics)
8. [Backups and privacy](#8-backups-and-privacy)

## 1. Getting started

See the [Installation Guide](Installation.md) for installation instructions.

Open a terminal in the Eng-Track project directory and run:

```bash
python3 eng-start.py
```

### Home menu

| Option | Feature |
| --- | --- |
| 1 | Settings |
| 2 | Create flashcards |
| 3 | Edit flashcards |
| 4 | Spelling quiz |
| 5 | Retry a quiz |
| 6 | Statistics |
| 0 | Exit |

### Navigation

Enter the number or command shown on the screen and press Enter.

- `0` usually returns to the previous screen or cancels an operation.
- Enter may accept a default, skip an option or return.
- `Y` and `N` answer confirmation questions.

Follow the instructions shown at each prompt.

### Selecting a file

Place TXT word lists and JSON flashcard collections in:

```text
data/import/
```

Eng-Track lists files matching the current operation.

| Command | Action |
| --- | --- |
| File number | Select a file |
| `R` | Refresh the list |
| `M` | Enter a file path manually |
| `0` or Enter | Return |

You can add files while the application is running and refresh the list.

## 2. Settings

### Interface language

Choose English or Traditional Chinese.

Changing the interface language does not affect your flashcards
or translation languages.

### Automatic translation

Use your own Google Cloud Translation API key to translate words.

The default translation settings are:

| Setting | Default |
| --- | --- |
| Source language | English (`en`) |
| Target language | Traditional Chinese (`zh-TW`) |
| Monthly word limit | 2,000 |
| API key | Not configured |

Single-word and batch translations share the same monthly allowance.

Eng-Track counts successful translations locally.
Google Cloud charges depend on the characters submitted and
its applicable pricing rules.

The local allowance does not represent your Google Cloud bill
or remaining free quota.

See the [Google Cloud Translation Setup Guide](GoogleAPISetUpGuide.md)
for configuration and billing information.

### Database Management

Open Settings → Database Management to transfer flashcards.

Both operations work offline.

#### Exporting flashcards

1. Select **Export flashcards to a JSON file**.
2. Check the card count and the earliest and latest creation times.
3. Enter `Y` to confirm, or `N` or Enter to cancel.

Exports are saved in `data/export/` with timestamped filenames.

#### Importing flashcards

1. Place an Eng-Track JSON export in `data/import/`.
2. Select **Import flashcards from a JSON file**.
3. Choose the file or enter its path.
4. Enter `Y` to confirm.

Each spelling counts once. Matching cards keep the higher difficulty
and gain new clues, notes and related words.
Invalid cards are skipped and reported. Invalid JSON syntax stops the import.
A plus sign separates parts. Parts containing a plus sign are quoted automatically.

## 3. Creating flashcards

Eng-Track offers three ways to create flashcards.

- Manual entry.
- Single-word translation.
- Batch translation from a TXT file.

Spellings and related words have a 50-character limit.
Card fields cannot contain straight double quotes, slashes, backslashes,
tabs, line breaks or control characters.

For a single invalid translation, enter a new clue or press 0 to discard the card.
Batch creation skips the card and reports the reason at the end.
You can then create the card manually.

### Understanding a flashcard

| Field | Example |
| --- | --- |
| Spelling | `study` |
| Pre-quiz clue | `To spend time learning something` |
| Post-answer note | `I study English every day.` |
| Difficulty | `2` |
| Related words | `studying`, `studied`, `studies` |

The clue appears before you answer.
The note and related words appear afterwards.

### Difficulty levels

| Level | Difficulty |
| --- | --- |
| 1 | Easy |
| 2 | Medium |
| 3 | Hard |

You can change the difficulty while editing a card or after
answering a quiz question.

### Manual entry

Enter a spelling and a clue, followed by an optional note,
a difficulty level and any related words.

A clue can be a translation, definition or personal memory aid.

Enter one related word at a time.
Leave the field blank and press Enter to finish.

Enter `0` in any field to abandon the current card.

### Single-word translation

Enter a word and confirm the translation request.

You can accept, extend or replace the suggested translation.

Suppose the translation of `light` is `光`.

| Your input | Saved clue |
| --- | --- |
| Enter | `光` |
| `+輕的` | `光輕的` |
| `光線` | `光線` |

A successful translation counts towards your monthly allowance
even if you later cancel card creation.

### Batch translation from a TXT file

Prepare a UTF-8 plain text file containing one word or phrase per line.

```text
apple
banana
well-known
ice cream
study
studying
```

Save the file in `data/import/` and select the batch creation option.

Eng-Track inspects the entire file before translation.

| Category | Action |
| --- | --- |
| Blank lines | Skip |
| Existing flashcards | Skip |
| New entries without warnings | Eligible for translation |
| New entries with warnings | Optional |
| Ineligible entries | Skip |
| Repeated entries | Keep the first occurrence |

Entries containing spaces, punctuation or symbols receive warnings.

Entries are ineligible if they:

- Exceed 50 characters after trimming.
- Contain tabs or other control characters after trimming.
- Contain no letters.

The inspection report shows original line numbers, entry counts
and character counts.

| Choice | Action |
| --- | --- |
| `Y` | Translate only entries without warnings |
| `N` | Include entries with warnings |
| `0` or Enter | Cancel the batch |

The selected batch must fit within the remaining monthly allowance.

Choose a difficulty level to begin translation.
Enter `0` or press Enter to cancel.

Each successfully created card is saved immediately.
Previously saved cards remain available if the batch is interrupted.

Review the final summary and edit the generated clues if necessary.

### Related words

Related words can include different word forms, synonyms,
opposites or commonly confused words.

Examples include `study` and `studying`, or `affect` and `effect`.

A related word can be recorded before its own flashcard exists.
Eng-Track links the cards automatically when both are available.

## 4. Finding and editing flashcards

Open **Edit flashcards** to search or browse your collection.

Search by spelling, clue, note, related word or creation date.

Leave the search field blank and press Enter to browse all cards.

| Search | Example |
| --- | --- |
| Partial spelling | `apple` |
| Year | `2026` |
| Month | `202612` |
| Date | `20261222` |

Press Enter or `N` for the next page and `U` for the previous page.
On the last page, Enter returns to search. `0` returns to search from any page.

Select a card to change its spelling, clue, note,
difficulty or related words.

For merged clues or notes, select a part by number or press A to add one.

Enter `D` to delete a card and confirm the deletion.

Previous quiz records retain the original spelling and answer result.

## 5. Spelling quizzes

Open **Spelling quiz** and select a quiz mode.

For more information about the design of each quiz mode,
word selection and spaced repetition,
see [Quiz Design](QuizDesign.md).

Each quiz contains up to 50 different words.

| Mode | Purpose |
| --- | --- |
| 1. Pick individual words | Choose every word yourself. |
| 2. Automatic review | Practise words according to your learning history. |
| 3. Choose by criteria | Set difficulty quotas and selection preferences. |

### Pick individual words

Search for flashcards or press Enter to browse your collection.

Select a card by its displayed number.

After adding a word:

- `Y` finishes the selection.
- Enter continues the search.
- `0` lists the selected words and returns to a new search.

Once the selection limit is reached, only `Y` and `0` are available.

In the preview, press Enter to start or `0` to keep your selection and go back.
If the selection is full, you can then press `Y` to see the preview again
or `0` to discard your selection. Typing `0` in the search field also discards it.

### Automatic review

Eng-Track uses your previous answers and the time since
your last practice to arrange a review.

Enter the number of words you want to practise.
Press Enter to accept the default of 20 words, or fewer
if your collection is smaller.

Enter `0` to return.

#### Starting a review

| Command | Action |
| --- | --- |
| Enter | Start without seeing the answers |
| `V` | Preview the selected words |
| `0` | Return |

### Choose by criteria

Set the following four conditions.

| Condition | Required |
| --- | --- |
| Quiz size | Yes |
| Questions per difficulty level | Yes |
| Creation date preference | No |
| Answer count preference | No |

#### Difficulty quotas

Enter the number of Easy and Medium questions.
The remaining questions are assigned to Hard.

For example:

| Difficulty | Questions |
| --- | ---: |
| Easy | 2 |
| Medium | 3 |
| Hard | 5 |
| Total | 10 |

Enter `0` to request zero questions from a level.
Press Enter to return.

If a level has insufficient cards, Eng-Track fills the shortage
using nearby difficulty levels, including levels assigned zero.

Any adjustments are displayed before you continue.

#### Selection preferences

| Preference | Command |
| --- | --- |
| Older cards first | `F` |
| Newer cards first | `N` |
| More answered attempts first | `M` |
| Fewer answered attempts first | `L` |

Press Enter to skip a preference or `0` to return.

When both preferences are selected, they receive equal weight.
Cards with equal combined rankings are selected randomly.

Skipping both preferences produces a random selection
within each difficulty quota.

### Preview and spelling practice

Individual selection and selection by criteria display the chosen
words before the quiz begins.

Press Enter to begin or `0` to return.

Read the clue and enter the corresponding word.

Spelling comparisons ignore differences in letter case.

After each answer, you can review the result, notes and related words.

Choose a new difficulty level or press Enter to keep the current one.

Enter `0` to leave the quiz early.

Each submitted answer is recorded immediately.
Remaining questions are marked as unanswered.


## 6. Retrying a quiz

Open **Retry a quiz** to browse previous attempts.

Your quiz ID appears at the beginning and again when you finish
or leave early. A retry also shows the original quiz ID.

Search by date or full quiz ID.

| Search | Example |
| --- | --- |
| All quizzes | Enter |
| Year | `2026` |
| Month | `202612` |
| Date | `20261222` |
| Quiz ID | `20261222-01` |

Select a quiz to review its original words and results.

Depending on the available cards, you can retry:

- All words.
- Incorrect and unanswered words.
- Unanswered words only.
- Incorrect words only.

Deleted cards remain visible in the original results and are
excluded from retries.

Each retry creates a separate quiz record and preserves
the original results.

## 7. Statistics

Open **Statistics** to view overall and daily progress.

The summary includes:

- Flashcard counts.
- Completed and incomplete quizzes.
- Questions answered.
- Spelling accuracy.

Accuracy is calculated using answered questions only.

For example, six correct answers, two incorrect answers
and two unanswered questions produce an accuracy of 75%.

Quizzes belong to the local calendar day on which they started.

## 8. Backups and privacy

Eng-Track stores your learning data locally.

### Choosing a backup method

| Data | JSON export | SQLite backup |
| --- | :---: | :---: |
| Flashcards and clues | Yes | Yes |
| Notes and related words | Yes | Yes |
| Difficulty levels | Yes | Yes |
| Original creation dates | No | Yes |
| Quiz history | No | Yes |
| Review history | No | Yes |
| Personal settings | No | No |
| API key | No | No |

Use JSON to transfer or merge flashcard collections.

To preserve your complete learning history, close Eng-Track
and copy the database file:

```text
data/eng-track.sqlite
```

Keep your backup in a safe location outside the project directory.

Newly imported JSON cards use their import time as their creation time.

### Personal settings

Preferences, API keys and local translation usage are stored in `.env`.

The API key is stored as plain text.
Keep this file private.

### Third-party services

Selected text is sent to Google Cloud Translation when using
automatic translation.

Avoid submitting sensitive information.

Review your clues and personal notes before sharing a JSON export.

---

[Return to README](../../README.md)