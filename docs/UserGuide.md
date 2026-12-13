# Eng-Track User Guide

Eng-Track is a terminal-based flashcard application designed to help you practise spelling, organise vocabulary, and review your progress.

You can create flashcards and practise spelling entirely offline.

Automatic translation is optional. All other learning features are available without an API key.

## Contents

1. [Getting started](#1-getting-started)
2. [Navigation](#2-navigation)
3. [Settings](#3-settings)
4. [Creating flashcards manually](#4-creating-flashcards-manually)
5. [Single-word translation](#5-single-word-translation)
6. [Batch translation from a TXT file](#6-batch-translation-from-a-txt-file)
7. [Related words](#7-related-words)
8. [Finding and editing flashcards](#8-finding-and-editing-flashcards)
9. [Spelling quizzes](#9-spelling-quizzes)
10. [Retrying a quiz](#10-retrying-a-quiz)
11. [Statistics](#11-statistics)
12. [Local translation allowance](#12-local-translation-allowance)
13. [Local data and privacy](#13-local-data-and-privacy)

## 1. Getting started

For installation instructions, see [Installation](Installation.md).

Open a terminal in the Eng-Track project folder and run the following command.

```bash
python3 eng-start.py
```

The home menu provides access to the following features.

- Settings
- Create flashcards
- Edit flashcards
- Spelling quiz
- Retry a quiz
- Statistics

You can start creating flashcards manually immediately after installation.

## 2. Navigation

Enter the number or command shown beside an option and press Enter.

| Input | Action |
| --- | --- |
| `0` | Go back or cancel the current operation where indicated. |
| `Enter` | Confirm, skip, or keep the current value, depending on the prompt. |
| `Y` | Confirm a choice. |
| `N` | Decline a choice. |
| `Ctrl+C` | Exit the application. |

During interactive flashcard creation, entering `0` at any prompt discards the current unsaved card.

Previously saved flashcards remain available.

## 3. Settings

### Interface language

Eng-Track supports English and Traditional Chinese.

Changing the interface language does not change the translation languages.

### Default settings

| Setting | Default |
| --- | --- |
| Interface language | English |
| Translate from | English (`en`) |
| Translate into | Traditional Chinese (`zh-TW`) |
| Monthly word limit | 2,000 |
| Google API key | Not set |

### Automatic translation

Eng-Track supports optional automatic translation through Google Cloud Translation.

This feature requires an internet connection and your own API key.

If you would like to read about my experience setting up the service, see [How I Connected Eng-Track to Google Cloud Translation](GoogleAPISetUpGuide.md).

Third-party services may involve additional charges.

### Managing your API key

To add an API key:

1. Open Settings.
2. Select Google Cloud Translation API key.
3. Choose Add key.
4. Paste your API key when prompted.
5. Wait for Eng-Track to verify the key.

Your input is hidden while you enter the key.

Eng-Track verifies the key before saving it.

If verification fails while replacing an existing key, the previously saved key is preserved.

You can replace or remove your saved key at any time.

Removing a key from Eng-Track only removes the locally saved copy. It does not revoke the key or close your third-party account.

### Translation languages and monthly limit

You can change the source language, target language, and monthly word limit independently of the interface language.

Examples of language codes include the following.

| Language | Code |
| --- | --- |
| English | `en` |
| Traditional Chinese | `zh-TW` |
| Simplified Chinese | `zh-CN` |
| Japanese | `ja` |
| French | `fr` |
| German | `de` |
| Spanish | `es` |

For details about the local monthly word limit, see [Local translation allowance](#12-local-translation-allowance).

## 4. Creating flashcards manually

Open Create flashcards and select manual entry.

Enter the following information.

| Field | Required | Example |
| --- | --- | --- |
| Spelling | Yes | `study` |
| Pre-quiz clue | Yes | `學習` |
| Post-answer note | No | `I study English every day.` |
| Difficulty | Yes | `2` |
| Related words | No | `studying`, `studied` |

The pre-quiz clue helps you recall the spelling during a quiz.

The post-answer note appears after you answer. You can use it for example sentences, grammar notes, or additional meanings.

### Difficulty levels

| Level | Difficulty |
| --- | --- |
| 1 | Easy |
| 2 | Medium |
| 3 | Hard |

Choose a difficulty based on how challenging the word is for you to spell.

### Letter case

Eng-Track preserves uppercase and lowercase letters.

For example, the following spellings can be stored as separate flashcards.

- `Apple` and `apple`
- `May` and `may`
- `US` and `us`
- `Polish` and `polish`

Enter each word using the spelling you want to learn.

## 5. Single-word translation

Open Create flashcards and select single-word translation.

Eng-Track displays the translation direction and your remaining local monthly allowance.

1. Enter a word.
2. Review the spelling and character count.
3. Confirm whether to send the word for translation.
4. Review the suggested translation.
5. Keep, extend, or replace the translation.
6. Complete the remaining flashcard fields.

### Customising a translated clue

Suppose the suggested translation for `light` is `光`.

| Your input | Saved clue |
| --- | --- |
| Press Enter | `光` |
| `+輕的` | `光+輕的` |
| `+輕的+淺色的` | `光+輕的+淺色的` |
| `光線` | `光線` |

Starting with `+` appends your text to the suggested translation.

Entering a new clue without `+` replaces the translation.

You can review and customise the suggested translation before saving the flashcard.

## 6. Batch translation from a TXT file

Use batch translation to create multiple flashcards from a plain-text file.

### Preparing a word list

Save the file using UTF-8 encoding and enter one word per line.

```text
apple
banana
orange
pencil
study
studying
```

Each non-empty line represents one entry.

Leading and trailing whitespace is removed automatically.

### File validation

Eng-Track checks the file before submitting any translation requests.

| Condition | Action |
| --- | --- |
| Empty line | Skip |
| Leading or trailing whitespace | Remove automatically |
| Existing flashcard | Skip |
| Repeated spelling in the TXT file | Stop and request correction |
| More than 20 characters after trimming | Stop and request correction |
| Internal tabs or control characters | Stop and request correction |
| Internal spaces | Ask for confirmation |
| Punctuation or symbols | Ask for confirmation |
| No letters | Ask for confirmation |

The validation report includes the original line numbers so you can locate entries in the TXT file.

### Reviewing warnings

| Input | Action |
| --- | --- |
| `Y` | Include the flagged entries. |
| `N` or Enter | Skip the flagged entries and keep the remaining valid entries. |
| `0` | Cancel the entire batch. |

### Starting translation

1. Enter the TXT file path.
2. Review the validation report.
3. Confirm whether to include flagged entries.
4. Review the list of words and remaining local allowance.
5. Choose a difficulty level for the entire batch.

Selecting the difficulty level confirms the batch and starts translation.

If the selected entries exceed your remaining monthly allowance, Eng-Track stops before sending any translation requests.

### Understanding the results

| Result | Meaning |
| --- | --- |
| Created | The flashcard was saved successfully. |
| Failed | Eng-Track could not obtain a usable translation. |
| Skipped | The flashcard already exists. |
| Unsaved | A translation was received, but the flashcard could not be saved. |
| Unsent | The entry was not submitted for translation. |

If a database error interrupts the batch, previously saved flashcards remain available.

You can correct the problem and submit the same TXT file again. Eng-Track skips flashcards that already exist.

Previously translated but unsaved entries may require another translation request.

## 7. Related words

Related words help you connect different forms of a word or distinguish words you often confuse.

For example, a flashcard for `study` can include the following related words.

```text
studying
studied
studies
```

Enter one related word per line.

Press Enter after each word. Leave the line blank and press Enter to finish and save the flashcard.

### Automatic linking

A related word does not need to have its own flashcard.

If you add `studying` to the `study` card and later create a separate `studying` card, Eng-Track automatically links them.

The relationship works in both directions.

If you delete the `studying` card, its spelling remains visible as a related word on the `study` card.

A flashcard cannot link to itself.

## 8. Finding and editing flashcards

Open Edit flashcards to browse or search your collection.

You can search by the following information.

- Spelling
- Pre-quiz clue
- Post-answer note
- Related word
- Creation date

Press Enter without entering a search term to browse all flashcards.

### Search behaviour

Search ignores letter case and supports partial matches.

For example, searching for `apple` can find `apple`, `Apple`, and `pineapple`.

Search results are prioritised in the following order.

1. Exact spelling matches.
2. Exact spelling matches ignoring letter case.
3. Partial spelling matches.
4. Matches in clues, notes, related words, or creation dates.

Newer flashcards appear first within each group.

### Searching by date

| Search | Results |
| --- | --- |
| `2026` | Cards created in 2026 |
| `202612` | Cards created in December 2026 |
| `20261212` | Cards created on 12 December 2026 |

### Editing a flashcard

Select a flashcard from the search results to change its spelling, clue, note, difficulty, or related words.

You can also delete a flashcard after confirming your choice.

Editing a flashcard does not rewrite the spelling recorded in previous quiz attempts.

## 9. Spelling quizzes

Open Spelling quiz to practise words from your collection.

You can configure the quiz by choosing the following options.

- Number of words
- Number of words from each difficulty level
- Individual flashcards
- Preference for older or newer flashcards
- Preference for frequently or less frequently practised words

A quiz can contain up to 50 words, depending on the size of your collection.

### Selecting words

You can select individual words before Eng-Track fills the remaining places.

A flashcard already selected for the current quiz is excluded from subsequent selection results.

If a difficulty group contains too few cards, Eng-Track can fill the remaining places from other groups.

### Taking a quiz

Review the selected words and difficulty distribution before starting.

During the quiz, use the displayed clue to recall each spelling.

After answering, review the correct spelling, additional notes, and related words.

Eng-Track saves each recorded answer so that completed questions remain available in your quiz history if the session is interrupted.

## 10. Retrying a quiz

Open Retry a quiz to find a previous attempt.

You can search by year, month, date, or quiz ID.

Each result shows your progress and the number of correct answers.

For example:

```text
5/10 answered | 2/5 correct
```

You can review words according to their original results.

- Correct
- Incorrect
- Unanswered

Choose an available group to practise again.

Each retry creates a separate quiz attempt. Your original results remain unchanged.

## 11. Statistics

Open Statistics to review your overall progress or today's activity.

Accuracy is calculated using submitted answers.

For example, if a quiz contains ten words and you answer six correctly, two incorrectly, and leave two unanswered, your accuracy is calculated as follows.

```text
6 correct / 8 answered = 75%
```

Unanswered questions are excluded from the accuracy calculation.

A quiz belongs to the day it started, even if you finish it after midnight.

## 12. Local translation allowance

Eng-Track provides a monthly word limit to help you manage automatic translation usage on your device.

The default limit is 2,000 words per month.

You can change this limit in Settings.

Single-word and batch translations share the same allowance.

### How words are counted

| Activity | Counts towards the local allowance |
| --- | --- |
| Manual flashcard creation | No |
| API key verification | No |
| Cancelling before sending a word | No |
| Skipping an existing flashcard | No |
| Receiving an empty translation | No |
| Receiving a successful translation | Yes |
| Cancelling after receiving a translation | Yes |
| Editing a translated clue | No additional usage |

The local counter follows the calendar month on your device.

For example, if your monthly limit is 2,000 words and you successfully translate 15 words, your remaining allowance is 1,985 words.

### Limitations

Eng-Track only tracks translation usage recorded locally.

It cannot determine:

- Your remaining third-party free allowance.
- Your actual third-party account balance.
- Translation requests made by other applications or devices.
- Your final third-party translation charges.

A request may reach the translation provider even if Eng-Track does not receive a successful response.

The local monthly word limit does not guarantee a maximum bill or prevent all third-party charges.

## 13. Local data and privacy

Eng-Track stores your flashcards, related words, quiz history, and results in a local SQLite database.

| Location | Contents |
| --- | --- |
| `data/eng-track.sqlite` | Flashcards and quiz history |
| `.env` | Preferences, API key, and translation usage |
| `data/export/` | Exported flashcard collections |

### Offline use

Manual flashcard creation, editing, spelling practice, and reviewing your progress can be used offline.

### Automatic translation

When you use automatic translation, the submitted words and translation language settings are sent to Google Cloud Translation.

Avoid submitting confidential or sensitive information.

### Protecting your API key

Your API key is stored locally in plain text.

Keep the `.env` file private.

Do not include it in public repositories, screenshots, shared project archives, or public support requests.

### Backups

Keep regular backups of `data/eng-track.sqlite` if you want to preserve both your flashcards and quiz history.

Store your backups in a safe location.