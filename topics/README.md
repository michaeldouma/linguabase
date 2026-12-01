# Topics

Sets of words gathered around a short headword, for word-grouping puzzles. Each row has a headword, the sense it is taken in, a one-line description, the member words, and ratings of who will find the set fair. Where [`categories`](../categories/README.md) is a plain index, the headwords here are short and often ambiguous on purpose. Part of the material comes from trivia and puzzle sources (Jeopardy, crosswords, Family Feud, Only Connect).

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `topics.full.*` | 373,382 | 84 MB | 81 MB |

There is one tier; the file is named `.full`.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `headword` | string | The headword. |
| `sense` | string | The sense the headword is taken in. |
| `description` | string | One line on the topic the headword was drawn from. |
| `members` | list (`\|`-separated in TSV) | The member words. |
| `member_count` | int | Number of members. |
| `verdict` | string | `good` or `maybe`. |
| `quality_score` | double | Quality of the set; higher is better. |
| `content_rating` | string | `G` to `X`. |
| `americana` | string | How American the topic is. |
| `obviousness` | string | How obvious the grouping is. |
| `trivia_knowledge` | string | How much trivia knowledge it assumes. |
| `age_threshold` | string | The youngest age that would reliably get it. |
| `pop_culture` | string | How much it depends on pop culture. |
| `known_us_adult` | string | Whether a typical American adult would know it. |
| `valence` | string | Emotional tone. |
| `register` | string | Formality. |

The key is `(headword, sense)`. A pair can recur where the same idea came from more than one source topic: there are 333,136 distinct pairs in the 373,382 rows.

## Example

Headword `hummingbird`, sense `tiny hovering nectar bird`:

- `description`: Iconic bird species native to or strongly associated with North America, ranging from backyard feeder visitors to national symbols and regional mascots.
- `members` (43 in all): `hover | nectar | feeder | tiny | iridescent | wings | blur | sugar water | migration`
- `verdict` good, `content_rating` G
