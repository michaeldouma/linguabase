# Vocabulary

Every term in Linguabase, with its familiarity score and rank. The other word-keyed tables join to it on `word`.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `vocabulary.core.*` | 399,996 | 6 MB | 7 MB |
| `vocabulary.full.*` | 1,983,143 | 23 MB | 27 MB |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `word` | string | The term: a word or a phrase. A capitalized form is a separate term. |
| `familiarity_score` | double | How familiar the term is to an average adult English speaker, from 0 to 1. |
| `familiarity_rank` | bigint | Rank by score. 1 is the most familiar. |
| `in_core` | boolean | True if the term is one of the 400,000 core headwords. |
| `core_rank` | bigint | Position in the curated core order, 1 to 400,000. It is not a familiarity rank. Null outside core. |
| `is_mwe` | boolean | True if the term has a space in it. |
| `n_chars` | int | Number of characters. |
| `n_words` | int | Number of words. |

Fourteen terms added by editors have no score and no rank.

Core is a curated selection, not the top 400,000 by score, so core scores run from 0.012 to 1.

## Example

`elephant`: score 0.999, rank 1,461, in core.

## How the ranking was made

The familiarity ranking was reconstructed from millions of small, overlapping comparison sorts rather than asked for directly.
