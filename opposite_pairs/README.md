# Opposite pairs

Pairs of opposing topics, each with a pool of words. Where [`antonyms`](../antonyms/README.md) gives the opposites of one word, a row here gives two sets of words that mean opposite things.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `opposite_pairs.full.*` | 162,942 | 47 MB | 42 MB |

There is one tier; the file is named `.full`.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `score` | double | Overall quality of the pairing; higher is better. |
| `topic_a` | string | The first topic. |
| `topic_b` | string | The opposing topic. |
| `axis` | string | The dimension along which the two are opposed. |
| `topic_a_members` | list (`\|`-separated in TSV) | Words for topic A. |
| `topic_b_members` | list (`\|`-separated in TSV) | Words for topic B. |
| `differentiation` | string | A phrase saying how the two topics differ. |
| `member_strength` | string | How strongly the members typify their topics: a whole number, stored as text. |

## Example

`miniature` / `giant`, axis `SIZE/SCALE`:

- `topic_a_members`: `tiny | minuscule | wee | miniature | diminutive`
- `topic_b_members`: `mammoth | enormous | massive | colossal | gigantic`
- `differentiation`: Small/diminutive versus large/massive
