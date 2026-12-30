<p align="center">
  <img src="../../pic/8.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Eng-Track User Guide

[繁體中文使用手冊](../zh/UserGuide.md) · [Installation Guide](Installation.md)

Create flashcards, practise spelling and track your progress
in a terminal.

The main learning features work offline.
You only need an API key if you want Google to translate words for you.

## 1. Getting started

Open a terminal in the Eng-Track folder and run the following command.

```bash
python3 eng-start.py
```

Windows users can run `py -3 eng-start.py`.

All menu paths in this guide start at the home menu.
Press Enter after each choice.

The interface starts in English.
Choose `1 → 1 → 2` for Traditional Chinese.

Only one Eng-Track window can use a database at a time.

### Home menu

| Option | Feature |
| --- | --- |
| 1 | [Settings](#2-settings) |
| 2 | [Create flashcards](#3-creating-flashcards) |
| 3 | [Edit flashcards](#4-finding-and-editing-flashcards) |
| 4 | [Spelling quiz](#5-spelling-quizzes) |
| 5 | [Retry a quiz](#6-retrying-a-quiz) |
| 6 | [Statistics](#7-statistics) |
| 0 or Enter | Exit |

For your first quiz, create a card with `2 → 1`,
then return home and choose `4 → 2`.

Letter commands are case-insensitive.
The action assigned to Enter depends on the current prompt.

## 2. Settings

| Path | Feature |
| --- | --- |
| `1 → 1` | Change the interface language |
| `1 → 2` | Add, replace or remove your Google Cloud Translation API key |
| `1 → 3` | Set the translation direction, initially `en → zh-TW` |
| `1 → 4` | Set the monthly word limit on this device |
| `1 → 5` | Read the Google translation quick start |
| `1 → 6` | [Database management (export/import flashcards)](#8-backups-and-privacy) |

The interface language and translation languages are independent.

### Google translation

See the [Google Translation Setup Guide](GoogleAPISetUpGuide.md)
for detailed instructions.

The local monthly limit defaults to 2,000 words.
You can set it between 1 and 9,999.

Each successful translation counts towards this limit,
even if you discard the card.

Blank translations are flagged as failed. They create no card and do not count towards local usage.
Google bills by character.

**The local word limit cannot cap your Google Cloud charges.**

## 3. Creating flashcards

### Flashcard fields

| Field | Purpose |
| --- | --- |
| Spelling | The answer you need to type |
| Pre-quiz clue | The clue shown before answering |
| Post-answer note | A note or example shown after answering |
| Difficulty | 1 Easy, 2 Medium, 3 Hard |
| Related words | Other forms or easily confused words |

Spellings and related words can each contain up to 50 characters.
Clues and notes have no such limit.

All text fields accept ordinary spaces, apostrophes, plus signs and curly quotes.
Spellings and related words must include a letter from any language.
`C++` and `學習` qualify. `+123` and `!!!` do not.
Spellings and related words exclude invisible characters, special spaces and emoji.
Clues and notes may include emoji. The same rules apply to manual entry,
Google translation, editing, TXT lists and JSON transfers.

Double quotes `"`, forward slashes `/`, backslashes `\`,
tabs, line breaks and other control characters are prohibited.

### Manual entry (2 → 1)

1. Enter a word to practise, such as `study`.
2. Enter a clue, such as `學習`.
3. Add a note or example, such as `I study English.`, or press Enter to skip.
4. Choose a spelling difficulty.
5. Enter related words such as `studied` and `studying`, one per line.
6. Press Enter on an empty line to save the card.

You can create cards for related words later.
Once both cards exist, Eng-Track links them in both directions.

When creating a single card, enter `0` on its own to discard it.
At the word prompt, press Enter to go back.

If the word already has a card, both single-card modes ask for another
word. Eng-Track skips the translation request for duplicates.

### Single-word translation (2 → 2)

Enter a word and confirm whether to send it to Google.

| Choice | Action |
| --- | --- |
| Y or Enter | Send for translation |
| N | Enter another word |
| 0 | Go back |

Once you receive the translation, choose your pre-quiz clue.

- Press Enter to keep the translation.
- Type a new clue to replace it.
- Start with `+` to append text directly.

For example, if Google returns `C++`, typing `+語言`
produces one clue, `"C++語言"`.

Eng-Track automatically adds quotation marks around clues
and notes containing literal plus signs.

If the translation contains a prohibited character,
enter a replacement clue or press `0` to discard the card.

### Batch translation from a TXT file (2 → 3)

Prepare a UTF-8 TXT file with one word or phrase per line.

Example

```text
apple
banana
good luck
well-known
```

Place the file in `data/import/` and select its number.

| Choice | Action |
| --- | --- |
| R | Refresh the file list |
| M | Enter a file path manually |
| 0 or Enter | Cancel file selection |

JSON imports use the same file selection controls.

#### File inspection

Before requesting translations, Eng-Track displays the original
line numbers and inspection results.

| Category | Action |
| --- | --- |
| Blank lines | Skip |
| Existing flashcards | Skip |
| Repeated entries | Keep the first occurrence |
| Invalid entries or entries without letters | Skip |
| Entries without warnings | Eligible for translation |
| Entries with spaces, punctuation or symbols | Let you decide |

#### Confirming the batch

Eng-Track shows the entry and character counts for both choices.

- `Y` translates only entries without warnings.
- `N` includes entries with warnings.
- `0` or Enter cancels the batch.

If the selected entries exceed your remaining monthly allowance,
Eng-Track cancels the batch without sending any words to Google.

Translation begins when you choose a difficulty for the whole batch.
You can still press `0` or Enter at the difficulty prompt to cancel.

Cards are saved individually. Failed entries show the line, word and reason.
Blank translations are skipped. Network or language configuration errors
stop the batch and leave saved cards intact.

If a translation breaks a card rule, Eng-Track reports the reason,
skips that card and continues with the remaining entries.
You can create the skipped card manually later.

## 4. Finding and editing flashcards

Choose `3` from the home menu.

Search by part of a spelling, clue, note, related word or date added.

Search ignores case. Use `YYYY`, `YYYYMM` or `YYYYMMDD` for dates.

Press Enter to browse all cards.

### Search results

Card editing, manual quiz selection and quiz retries share
the same navigation controls, with up to nine results per page.

| Choice | Action |
| --- | --- |
| A listed number | Select an item |
| N or Enter | Next page |
| U | Previous page |
| 0 | Back to search |
| Enter on the last page | Back to search |

### Editing a card

Open a card and choose `1–5` to edit the corresponding field.

For a clue or note with multiple parts,
select a part by number or press `A` to add another.

- `D` deletes the card and its quiz results after confirmation.
- `0` or Enter returns to the search results.

## 5. Spelling quizzes

Each quiz contains up to 50 different cards.
Each word appears once.

See [Quiz Design](QuizDesign.md) for the selection rules
and review schedule behind the three quiz modes.

### Pick individual words (4 → 1)

Search for and select the cards you want to practise.
Your selection determines the quiz size.

While you can still add cards, press `Y` to preview your selection,
Enter to keep searching or `0` to list your words.

From that list, `0` or Enter returns to search and keeps your selection.

In search results, `0` returns to search.
At the search prompt, `0` discards the selection.

Once you have selected every card or reached 50, press `Y` to start,
Enter to see the list or `0` to cancel.

When viewing a full list or the final preview, the only options
are `Y` to start and `0` to cancel.

### Automatic review (4 → 2)

Eng-Track uses your previous answers to schedule practice
and displays three groups of cards.

- Due for review.
- Never answered.
- Not yet due.

Enter the number of words to practise or press Enter
for the default of 20 cards.

If you have fewer than 20 cards, all are selected.

Press `V` to preview, `Y` to start or `0` to cancel.

### Choose by criteria (4 → 3)

With one or two cards, choose only the quiz size. If you request one of two cards, the choice is random.

With three or more cards, set the following criteria.

| Criterion | Requirement |
| --- | --- |
| Quiz size | Required |
| Difficulty quotas | Required |
| Date added | Optional |
| Number of previous attempts | Optional |

Set the Easy and Medium quotas.
The remaining questions are assigned to Hard.

At a quota prompt, `0` means zero questions and Enter goes back.

If a level has too few cards, Eng-Track fills the shortage
from nearby levels, including levels originally assigned zero.

Optional preferences include

- `F` for older cards or `N` for newer cards.
- `M` for more attempts or `L` for fewer attempts.

Press Enter to skip either preference.

Skip both for random selection within each difficulty level.
Equal rankings are also resolved randomly.

At the preview, press `Y` to start or `0` to cancel.

### Answering and stopping

Spell the word using the clue.

Grading ignores case and surrounding spaces.

**A blank answer counts as incorrect.**

Enter `0` to stop the quiz.
The current and remaining questions stay unanswered.

After answering, review your note and related words,
then reassess the spelling difficulty.

- `1–3` changes the difficulty.
- Enter keeps the current difficulty.
- `0` leaves the quiz with your submitted answer saved.

## 6. Retrying a quiz

The quiz ID appears when you start, finish or stop a quiz.
It keeps the original local date and number even after a time zone change.

Choose `5` from the home menu.
Press Enter to browse all quizzes or search using the following formats.

| Search | Example |
| --- | --- |
| Year | `2026` |
| Month | `202612` |
| Date | `20261226` |
| Full quiz ID | `20261226-03` |

Review the quiz results.
Press Enter to choose what to retry or `0` to return to the results.

At the retry preview, `Y` starts and `0` returns to the retry options.

Available retry options include

1. All words.
2. Incorrect and unanswered words.
3. Unanswered words only.
4. Incorrect words only.

Empty groups are hidden.

Each retry gets a new ID and leaves earlier answers unchanged.

Editing a spelling updates past quizzes without regrading answers.
Deleting a card removes its questions from every quiz. Scores and
statistics use the remaining questions. Empty quizzes are hidden
and excluded from statistics.

Creating the same word again does not restore its previous results.

## 7. Statistics

Choose `6` to view your overall record and today's progress.

- Number of flashcards.
- Number of quizzes, including retries.
- Complete and incomplete quizzes.
- Questions answered and accuracy.

Only answered questions count towards accuracy.

For example, six correct answers, two incorrect answers
and two unanswered questions give an accuracy of `6 ÷ 8 = 75%`.

## 8. Backups and privacy

### Exporting flashcards (1 → 6 → 1)

Review the card count and the earliest and latest creation dates.

Press `Y` to export the cards to `data/export/`.

If a card fails the import rules, export stops at the first error.
Correct the card and export again.

The JSON file contains spellings, clues, notes,
difficulty levels and related words.

### Importing flashcards (1 → 6 → 2)

Select a JSON file exported by Eng-Track and press `Y` to confirm.

For matching spellings, Eng-Track will

- Merge distinct clues and notes.
- Merge distinct related words.
- Keep the higher difficulty level.

Spelling comparisons are case-sensitive.

For example, if `study` already has the clue `學習`,
importing another card with the clue `研究` produces

```text
學習 + 研究
```

Importing the same content again does not duplicate it.

Invalid cards are reported and skipped.
Other valid cards are still imported.

If the JSON file itself is invalid, the database stays unchanged.

### Preserving your learning history

JSON exports exclude original creation times, quiz history
and personal settings.

Newly imported cards receive the import time as their creation time.

To preserve your full learning history, close Eng-Track
and copy `data/eng-track.sqlite` to a safe location
outside the project.

### Privacy

The `.env` file contains personal settings, local translation usage
and your API key in plain text.

Keep this file private.

Check your notes before sharing JSON files.

Automatic translation sends selected text to Google.
Avoid submitting sensitive information.

---

[Return to README](../../../README.md)