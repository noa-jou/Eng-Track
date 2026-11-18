# Eng-Track: Desktop and Terminal Editions Compared

The original Eng-Track let me turn a whole article into a vocabulary list. I still like that idea. What kept me from using it regularly was the work between finishing an article and starting a spelling quiz. The terminal edition changes where I spend that effort.

The desktop edition is preserved under the `legacy-desktop` tag. The terminal edition is being developed on `terminal-app`. Its column below describes the planned design.

| When I want to… | Original desktop edition | Planned terminal edition |
| --- | --- | --- |
| Collect words from an article | I could import the whole text at once. That was convenient, although the parser could split `don't` into `don` and `t`. | I choose which words to keep and type them individually or prepare a list with one word per line. This takes more effort up front. |
| Start a spelling quiz | Imported words had to go through a separate five-level rating step before I could practise them. | I choose one of three levels while creating a card. Once saved, it is ready for a quiz. I can adjust the level after trying to spell it. |
| Remember a difficult word form | Reducing words to their base forms helped remove duplicates, but could also remove the spelling that had caught my attention. | I keep the exact spelling and decide which other words to link to it. I can edit those connections later. |
| Review my progress | Charts made patterns easier to see at a glance. They also brought plotting libraries into the desktop package. | A text summary will show what I answered correctly, what I missed, and what I left unanswered. I give up the visual overview, but I can take the missed words straight into another quiz. |
| Set up the app | The Windows desktop version required external CSV files and a first-use database setup. Dictionary lookup depended on the layout of a third-party webpage. | Manual study will use Python and a local SQLite database. Automatic translation will be optional and require my own API key. The target platforms are Linux, macOS, and Windows. |

## Why the trade-off works for me

The biggest improvement for me is being able to keep both a word and the connection I made while learning it. If I misspell `studying`, I want that exact spelling on my card. I can add `study` as a related word, even before it has a card of its own. I can also link `confidence` and `confident` simply because I keep mixing them up. Both connections are useful to me for different reasons.

Typing more by hand is a deliberate choice. When I write a clue and recall a related word, I've already reviewed the spelling once. The old edition made it easy to collect a lot of words in one sitting. These days, I'd rather finish reading with five cards I've thought about and can practise tomorrow.