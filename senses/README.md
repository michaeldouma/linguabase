# Senses

For each word, short labels for its senses. A sense here is a context the word is used in, often finer than a dictionary sense: `elephant` has `circus`, `heraldry` and `ivory`.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `senses.core.*` | 363,842 | 7 MB | 6 MB |
| `senses.full.*` | 1,561,710 | 26 MB | 22 MB |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `word` | string | The headword. Joins to `vocabulary`. |
| `sense_labels` | list (`\|`-separated in TSV) | The word's senses. |

## Examples

- `bridge`: `anatomy | cards | computing | connection | dental | music | nautical | structure`
- `elephant`: `anatomy | behavior | circus | heraldry | ivory | megafauna | size | symbolism | wildlife`

[`sense_associations`](../sense_associations/README.md) has the related words for each sense. In 99% of its rows the `sense` is one of the labels listed here for the same word.
