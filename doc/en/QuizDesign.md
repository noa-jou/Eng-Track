<p align="center">
  <img src="../assets/eng-track-logo.png"
       width="100"
       height="100"
       alt="logo">
</p>

# Quiz Design

## Why three quiz modes?

Our learning needs may change from day to day.

Sometimes we know exactly which words we want to practise.

Sometimes we would like someone to arrange our daily review.

At other times, we may simply want to practise more difficult,
recently added, or less frequently encountered words.

Eng-Track provides three quiz modes to accommodate these needs.

| Quiz mode | Suitable when |
| --- | --- |
| Pick individual words | I know which words I want to practise. |
| Automatic review | I want to know which words I should review today. |
| Choose by criteria | I want to decide what kind of words to practise. |

Each quiz contains up to 50 different words.

[Back to the User Guide](UserGuide.md#5-spelling-quizzes)

---

## 1. Pick individual words

### Purpose

Give learners complete control over the contents of a quiz.

For example:

- Preparing for a spelling test with a specific word list.
- Practising a few particularly difficult words.
- Reviewing easily confused spellings.
- Practising recently created flashcards.

### Selection rules

The learner selects every flashcard individually.

There is no predefined quiz size or difficulty quota.

The number of selected cards determines the number of questions.

Selected cards are excluded from subsequent search results
to prevent duplicate selections.

Once selection is complete, the question order is shuffled.

### Why shuffle the questions?

Practising words in the same order repeatedly may encourage
learners to rely on the surrounding words to recall an answer.

Shuffling the questions helps reduce this dependency
and encourages independent recall.

---

## 2. Automatic review

### Purpose

Help learners retain previously studied words over time,
while continuing to introduce new material.

The learner only needs to decide how many words to practise.

Eng-Track arranges the selection.

### Spaced repetition

Human memory tends to fade over time.

Distributing practice across multiple sessions can improve
long-term retention.

Eng-Track uses a simplified spaced repetition system
to determine when each flashcard should next be reviewed.

### Review intervals

| Consecutive successful practice days | Next suggested review |
| ---: | --- |
| 0 | 1 day |
| 1 | 1 day |
| 2 | 3 days |
| 3 | 7 days |
| 4 | 14 days |
| 5 | 30 days |
| 6 | 60 days |
| 7 or more | 90 days |

The review interval increases as the learner accumulates
successful practice days.

An incorrect answer resets the streak and schedules
the next review for the following day.

These intervals represent Eng-Track's initial design.
Their effectiveness should be evaluated through regular use.

### Why count practice days?

Imagine spelling a word incorrectly in the morning,
checking the answer, and immediately spelling it correctly
five times in a row.

Those five correct answers may still benefit from
short-term memory.

Eng-Track therefore applies the following rules:

- Multiple correct answers on the same day count as one successful practice day.
- A day containing an incorrect answer counts as unsuccessful.
- Correcting a mistake later that day does not erase the earlier mistake.
- Days without practice do not interrupt a successful streak.
- Unanswered questions do not affect the review schedule.

These rules help reduce the influence of immediate retries
when estimating long-term retention.

### How is today's quiz arranged?

Flashcards are divided into three groups.

| Group | Description |
| --- | --- |
| Due | The suggested review date has arrived or passed. |
| Unseen | The learner has never submitted an answer. |
| Upcoming | The suggested review date has not yet arrived. |

Approximately 20% of the quiz is initially reserved
for unseen cards.

The remaining places prioritise cards due for review.

For example, a 20-question quiz with sufficient cards
in both groups would contain:

| Group | Questions |
| --- | ---: |
| Due | 16 |
| Unseen | 4 |
| Total | 20 |

If there are insufficient due cards,
additional unseen cards are selected.

Upcoming cards are used only when necessary
to complete the requested quiz size.

### Why reserve places for unseen words?

Reviewing only previously studied words may delay
the introduction of newly created flashcards.

Practising only new words may allow earlier material
to be forgotten.

The 20% reservation provides a practical starting point
for balancing new learning and long-term retention.

### Which cards receive priority?

Among cards due for review:

- More overdue cards receive higher priority.
- Cards missed on their latest practice day receive one additional day of priority.
- Cards with equal priority are selected randomly.

### Why hide the word list by default?

Active recall involves retrieving information from memory
without first looking at the answer.

Previewing every spelling immediately before a quiz
may influence the results.

Automatic review therefore starts without displaying
the selected words by default.

Learners can still choose to preview them.

---

## 3. Choose by criteria

### Purpose

Allow learners to control the direction of their practice
without selecting every flashcard individually.

For example:

- Practising more difficult words.
- Revisiting flashcards created a long time ago.
- Finding words that have rarely been practised.
- Focusing on recently added and unfamiliar words.

### Selection criteria

| Criterion | Required |
| --- | --- |
| Quiz size | Yes |
| Difficulty quotas | Yes |
| Creation date preference | No |
| Answer count preference | No |

### Difficulty quotas

Learners decide how many questions to include
from each difficulty level.

For example, a 10-question quiz might contain:

| Difficulty | Questions |
| --- | ---: |
| Level 1 (Easy) | 2 |
| Level 2 (Medium) | 3 |
| Level 3 (Hard) | 5 |

Only the Easy and Medium quotas need to be entered.

The remaining questions are assigned to Hard.

### Insufficient cards at a difficulty level

Eng-Track preserves the requested quotas where possible,
then fills shortages in the following order.

| Insufficient level | First choice | Second choice |
| --- | --- | --- |
| Easy | Medium | Hard |
| Medium | Hard | Easy |
| Hard | Medium | Easy |

For example:

| Difficulty | Available | Requested | Adjusted |
| --- | ---: | ---: | ---: |
| Easy | 12 | 1 | 4 |
| Medium | 3 | 2 | 3 |
| Hard | 3 | 7 | 3 |
| Total | 18 | 10 | 10 |

A level initially assigned zero questions may still
be used to fill shortages at other levels.

All adjustments are displayed before the quiz begins.

### Creation date

Learners may prioritise:

- Older flashcards.
- Newer flashcards.
- Neither.

### Answer count

Learners may prioritise:

- More frequently answered flashcards.
- Less frequently answered flashcards.
- Neither.

Both correct and incorrect answers count as attempts.

Unanswered questions are excluded.

### How are preferences combined?

When both preferences are specified,
Eng-Track calculates a relative ranking for each criterion
and combines them with equal weight.

For example, a learner might prefer:

- Recently created flashcards.
- Flashcards with fewer answered attempts.

Cards that satisfy both preferences generally receive
higher selection priority.

Eng-Track uses the combined ranking to fill
each difficulty quota.

### When is selection random?

- With neither preference, cards are selected randomly within each difficulty quota.
- With one preference, cards sharing the same rank are selected randomly.
- With both preferences, cards sharing the same combined rank are selected randomly.

This preserves the learner's preferences while giving
equally ranked cards an opportunity to appear.

---

## Comparing the three quiz modes

| Feature | Individual words | Automatic review | By criteria |
| --- | --- | --- | --- |
| Select individual words | ✓ | — | — |
| Choose quiz size | By selection | ✓ | ✓ |
| Set difficulty quotas | — | — | ✓ |
| Creation date preference | — | — | ✓ |
| Answer count preference | — | — | ✓ |
| Schedule reviews based on performance | — | ✓ | — |
| Preview words by default | ✓ | — | ✓ |
| Shuffle question order | ✓ | ✓ | ✓ |

---

## Further reading

The following studies provide background on spaced practice
and retrieval-based learning.

- [Distributed Practice in Verbal Recall Tasks (Cepeda et al., 2006)](https://doi.org/10.1037/0033-2909.132.3.354)
- [Test-Enhanced Learning (Roediger & Karpicke, 2006)](https://doi.org/10.1111/j.1467-9280.2006.01693.x)
- [The Critical Importance of Retrieval for Learning (Karpicke & Roediger, 2008)](https://doi.org/10.1126/science.1152408)

Eng-Track's review intervals, selection ratios and priority
calculations are design decisions informed by these principles.

Their specific values remain open to improvement
through practical experience and testing.

---

[Back to the User Guide](UserGuide.md#5-spelling-quizzes)