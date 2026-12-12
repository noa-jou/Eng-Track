# Eng-Track User Guide

Eng-Track is a terminal-based flashcard application designed to help you practise spelling, organise vocabulary, and review your progress.

You can create flashcards and practise spelling offline. Google Cloud Translation is an optional service for generating translations.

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
12. [Translation usage and charges](#12-translation-usage-and-charges)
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

You can start creating flashcards manually without a Google Cloud account or an API key.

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

### Google Cloud Translation API key

Automatic translation requires a Google Cloud Translation API key.

1. [Create or select a Google Cloud project](https://console.cloud.google.com/cloud-resource-manager).
2. [Enable the Cloud Translation API](https://console.cloud.google.com/apis/library/translate.googleapis.com).
3. Open [Credentials](https://console.cloud.google.com/apis/credentials).
4. Create an API key and restrict it to the Cloud Translation API.
5. Open Settings in Eng-Track.
6. Select Google Cloud Translation API key.
7. Choose Add key and paste your key when prompted.

Eng-Track verifies the key before saving it. Input is hidden while you enter the key.

If verification fails while replacing an existing key, the previously saved key is preserved.

You can replace or remove your key at any time.

### Translation languages

Choose the source and target languages independently.

| Language | Code |
| --- | --- |
| English | `en` |
| Traditional Chinese | `zh-TW` |
| Simplified Chinese | `zh-CN` |
| Japanese | `ja` |
| French | `fr` |
| German | `de` |
| Spanish | `es` |

See [Google Cloud Translation language support](https://cloud.google.com/translate/docs/languages) for the complete list.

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

The pre-quiz clue helps you recall the spelling.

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

Eng-Track displays the translation direction and your remaining monthly allowance.

1. Enter a word.
2. Review the spelling and character count.
3. Confirm whether to send it to Google.
4. Review the suggested translation.
5. Keep, extend, or replace the translation.
6. Complete the remaining flashcard fields.

### Customising a translated clue

Suppose Google translates `light` as `光`.

| Your input | Saved clue |
| --- | --- |
| Press Enter | `光` |
| `+輕的` | `光+輕的` |
| `+輕的+淺色的` | `光+輕的+淺色的` |
| `光線` | `光線` |

Starting with `+` appends your text to the suggested translation.

Entering a new clue without `+` replaces the translation.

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

Eng-Track checks the file before sending any words to Google.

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

The report includes the original line numbers so you can locate entries in the TXT file.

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
4. Review the list of words and remaining allowance.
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
| Unsent | The entry was not sent to Google. |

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

## 12. Translation usage and charges

Eng-Track is free to use. Google Cloud Translation may charge for translation requests.

### Local monthly allowance

Eng-Track provides a monthly word limit for the current device.

The default limit is 2,000 words. You can change it in Settings.

Single-word and batch translations share the same allowance.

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

### Google Cloud billing

Google Cloud calculates translation usage separately. Its billing may depend on the number of characters processed and the translation service used.

Eng-Track's local word limit does not guarantee a maximum bill.

A request may reach Google even if your device does not receive a successful response.

Review your Google Cloud account before increasing the local limit.

- [Translation pricing](https://cloud.google.com/translate/pricing)
- [Translation quotas](https://console.cloud.google.com/apis/api/translate.googleapis.com/quotas)
- [Billing reports](https://console.cloud.google.com/billing/reports)

## 13. Local data and privacy

Eng-Track stores your flashcards, related words, quiz history, and results in a local SQLite database.

| Location | Contents |
| --- | --- |
| `data/eng-track.sqlite` | Flashcards and quiz history |
| `.env` | Preferences, API key, and translation usage |
| `data/export/` | Exported flashcard collections |

Manual flashcard creation and spelling practice can be used offline.

When automatic translation is selected, the submitted words and translation language settings are sent to Google Cloud Translation.

Your API key is stored locally in plain text. Keep the `.env` file private and exclude it from public repositories and shared project archives.

Restrict your API key to the Cloud Translation API.

Keep regular backups of your database if you want to preserve both your flashcards and quiz history.