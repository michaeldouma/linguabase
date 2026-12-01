# Sense associations

Related words for each sense of a word, one row per sense. `elephant` has one list for `circus` and another for `anatomy`.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `sense_associations.core.*` | 1,613,541 | 155 MB | 133 MB |
| `sense_associations.full.*` | 6,123,433 | 593 MB | 513 MB |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `word` | string | The headword. Joins to `vocabulary`. |
| `sense` | string | The sense. In 99% of rows it is one of the word's `sense_labels` in [`senses`](../senses/README.md). |
| `associates` | list (`\|`-separated in TSV) | Related words for this sense. |

## Example

`elephant`, sense `circus`: `trainer | Dumbo | parade | performance | tricks | act`
