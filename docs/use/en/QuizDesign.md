<p align="center">
  <img src="../../pic/6.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Quiz Design

[繁體中文](../zh/QuizDesign.md) · [Back to the User Guide](UserGuide.md#5-spelling-quizzes)

## Why three quiz modes?

Our learning needs may change from day to day.

Sometimes we know exactly which words we want to practise.

Sometimes we would like someone to arrange our daily review.

At other times, we may want to practise more difficult,
recently added or less frequently encountered words.

Eng-Track provides three quiz modes to accommodate these needs.

| Quiz mode | Suitable when |
| --- | --- |
| Pick individual words | I know which words I want to practise. |
| Automatic review | I want to know which words I should review today. |
| Choose by criteria | I want to decide what kind of words to practise. |

Each quiz contains up to 50 different words.

All three modes shuffle the question order after selecting the cards.

---

## 1. Pick individual words

### Purpose

Give learners complete control over the contents of a quiz.

Suppose you frequently confuse these three words.

- quiet
- quite
- quit

You can select just these three cards and concentrate on them.

This mode is also useful when preparing for a spelling test
with a specific word list or practising words you have just learnt.

### Selection rules

- There is no predefined quiz size.
- There are no difficulty quotas.
- The number of selected cards determines the quiz size.
- Selected cards are excluded from subsequent search results.

After adding a card, press `L` to list your selected words.

While you can still add cards, press `0` to return to the
remaining results or Enter to search again.

Press `Y` to finish selecting and preview the quiz.

Once you select all cards or reach 50,
you go straight to the start prompt.
You can still press `L` to see the list.

At the start prompt, press `Y` to begin
or `0` to discard your selection.

### Why shuffle the questions?

If `quite` always follows `quiet`,
the previous question may gradually become an extra clue.

Shuffling reduces reliance on question order
and encourages you to recall each spelling independently.

---

## 2. Automatic review

### Purpose

Help learners retain previously studied words over time,
while continuing to introduce new material.

You only need to decide how many words to practise.

Eng-Track arranges the selection.

The default quiz size is 20 questions.
If you have fewer than 20 cards, all are selected.

### Spaced repetition

Human memory tends to fade over time.

Distributing practice across different days can improve
long-term retention.

Eng-Track uses previous answers to determine
when each flashcard should next be reviewed.

### Why count practice days?

Imagine spelling a word incorrectly in the morning,
checking the answer and immediately spelling it correctly
five times in a row.

Will you still remember it tomorrow?

Those five correct answers may still benefit from
having seen the answer moments earlier.

Eng-Track records every attempt.
For review scheduling, it combines each card's answers
into one result per practice day.

- Multiple correct answers on the same day count as one successful practice day.
- A single incorrect answer resets the successful streak.
- Correcting a mistake later that day does not erase the earlier mistake.
- Days without practice leave the streak intact.
- Unanswered questions do not affect the review schedule.

The practice date is determined by the local date
when the quiz started. Reviews and statistics use that date from the stored quiz ID.

Answers from all three quiz modes and retries are included.

### Review intervals

The interval is measured from the most recent day
on which you answered the card.

| Consecutive successful practice days | Next suggested review |
| ---: | ---: |
| 0 (at least one mistake) | 1 day |
| 1 | 1 day |
| 2 | 3 days |
| 3 | 7 days |
| 4 | 14 days |
| 5 | 30 days |
| 6 | 60 days |
| 7 or more | 90 days |

The suggested interval increases as you accumulate
successful practice days.

### A practical example

Suppose you practise `study` on these three days only.

| Date | Answers | Successful streak | Next review |
| --- | --- | ---: | --- |
| 1 Dec | Correct on your first attempt | 1 | 2 Dec |
| 4 Dec | Correct again | 2 | 7 Dec |
| 7 Dec | Incorrect, then correct on a retry | 0 | 8 Dec |

This card has four attempts across three practice days.

Although you missed the suggested review on 2 December,
4 December still counts as your second successful practice day.

On 7 December, the earlier mistake affects the next review
even though you answered correctly on a retry.

### How is today's quiz arranged?

Flashcards are divided into three groups.

| Group | Description |
| --- | --- |
| Due | The suggested review date has arrived or passed. |
| Never answered | You have never submitted an answer for this card. |
| Not yet due | The suggested review date is still in the future. |

Eng-Track selects cards in the following order.

1. Reserve approximately 20% of the quiz for randomly selected, never-answered cards.
2. Fill the remaining places with cards due for review.
3. If there is room, select additional never-answered cards.
4. Finally, use cards that are not yet due to complete the quiz.

The initial reservation is calculated by dividing the quiz size
by five and rounding to the nearest whole number.

Here are three possible quizzes containing 20 questions each.

| Available cards | Due | Never answered | Not yet due |
| --- | ---: | ---: | ---: |
| Plenty of due and never-answered cards | 16 | 4 | 0 |
| Only 10 due, plenty never answered | 10 | 10 | 0 |
| Only 10 due and 3 never answered | 10 | 3 | 7 |

The 20% reservation can grow when fewer cards are due.

You can still practise when nothing is due today.

### Why reserve places for new words?

Reviewing only previously studied words may delay
the introduction of newly created flashcards.

Practising only new words may allow earlier material
to be forgotten.

The 20% reservation provides a practical starting point
for balancing new learning and long-term retention.

### Which cards receive priority?

Among cards due for review

- More overdue cards receive higher priority.
- Cards missed on their latest practice day receive one additional day of priority.
- Cards with equal priority are selected randomly.

For example, a card due yesterday that you missed last time
has the same priority as a card due two days ago
that you answered correctly.

If only one place remains, Eng-Track selects one at random.

When cards that are not yet due are needed,
those closest to their review dates are selected first.

Your difficulty ratings do not affect automatic review intervals
or selection priority.

### Why hide the word list by default?

Active recall involves retrieving information from memory
without first looking at the answer.

Previewing every spelling immediately before a quiz
may influence your results.

Automatic review therefore hides the word list by default.

You can still press `V` to preview the selected words.

---

## 3. Choose by criteria

### Purpose

Allow learners to control the direction of their practice
without selecting every flashcard individually.

For example, you might want to

- Practise more difficult words.
- Revisit flashcards created a long time ago.
- Find words that have rarely been practised.
- Focus on recently added and unfamiliar words.

### Selection criteria

| Criterion | When it appears |
| --- | --- |
| Quiz size | Always required |
| Difficulty quotas | When selecting a subset from a collection with multiple levels |
| Creation date | Optional when selecting a subset |
| Answer count | Optional when selecting a subset and quiz history contains at least one question |

Even an unanswered question makes the answer count
preference available.

When you select all cards, Eng-Track skips difficulty quotas
and both preferences, shuffles the questions and goes
straight to the quiz preview.

### Difficulty quotas

Only the Easy and Medium quotas need to be entered.

The remaining questions are assigned to Hard.

Entering `0` for both quotas requests an all-Hard quiz.

Suppose you want a ten-question quiz.

| Difficulty | Requested questions |
| --- | ---: |
| Level 1 (Easy) | 1 |
| Level 2 (Medium) | 2 |
| Level 3 (Hard) | 7 |

### Insufficient cards at a difficulty level

Eng-Track reserves as many cards as possible
for each requested quota before filling shortages.

| Insufficient level | First choice | Second choice |
| --- | --- | --- |
| Easy | Medium | Hard |
| Medium | Hard | Easy |
| Hard | Medium | Easy |

Suppose your collection contains only three Hard cards.

| Difficulty | Available | Requested | Adjusted |
| --- | ---: | ---: | ---: |
| Easy | 12 | 1 | 4 |
| Medium | 3 | 2 | 3 |
| Hard | 3 | 7 | 3 |
| Total | 18 | 10 | 10 |

Four Hard places need filling.

Medium has one spare card,
so Easy supplies the remaining three.

A level initially assigned zero questions may still
be used to fill shortages at other levels.

All adjustments are displayed before the quiz begins.

### Creation date

- `F` prioritises older flashcards.
- `N` prioritises newer flashcards.
- Enter skips this preference.

### Answer count

- `M` prioritises cards with more attempts.
- `L` prioritises cards with fewer attempts.
- Enter skips this preference.

Both correct and incorrect answers count as attempts.

Answers from all three quiz modes and retries are included,
even when several attempts occur on the same day.

Unanswered questions are excluded.

### How are preferences combined?

Eng-Track ranks creation times and answer counts separately
across the entire collection.

Identical values share the same rank.

When both preferences are specified,
Eng-Track puts the two rankings on the same scale
and combines them with equal weight.

The combined ranking determines which cards
fill each difficulty quota.

### When is selection random?

Suppose your entire collection consists of three Medium cards.

You want two questions and prefer

- More recently created cards.
- Cards with fewer attempts.

| Word | Date added | Attempts | Recency rank | Attempt rank |
| --- | --- | ---: | ---: | ---: |
| apple | Newest | 0 | 1 | 1 |
| pear | Second newest | 4 | 2 | 3 |
| plum | Oldest | 1 | 3 | 2 |

`apple` ranks first on both measures,
so it always gets a place.

`pear` is newer, but `plum` has fewer attempts.

They share the same combined ranking,
so Eng-Track selects one of them at random.

The selection rules can be summarised as follows.

- With neither preference, cards are selected randomly within each difficulty quota.
- With one preference, cards sharing the same rank are selected randomly.
- With both preferences, cards sharing the same combined rank are selected randomly.

**Selection determines which words appear.
Shuffling determines when they appear.**

Even though `apple` always gets a place,
it may be the second question.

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
| Preview words by default | When you can still add cards | — | ✓ |
| Shuffle question order | ✓ | ✓ | ✓ |

---

## Further reading

The following studies provide background on spaced practice
and retrieval-based learning.

- [Distributed Practice in Verbal Recall Tasks (Cepeda et al., 2006)](https://doi.org/10.1037/0033-2909.132.3.354)
- [Test-Enhanced Learning (Roediger & Karpicke, 2006)](https://doi.org/10.1111/j.1467-9280.2006.01693.x)
- [The Critical Importance of Retrieval for Learning (Karpicke & Roediger, 2008)](https://doi.org/10.1126/science.1152408)

Eng-Track's review intervals, 20% reservation and priority
calculations are design choices informed by these principles.

Their effectiveness remains open to evaluation and improvement
through regular use and testing.

---

[Back to the User Guide](UserGuide.md#5-spelling-quizzes)