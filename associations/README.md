# Associations

For each term, its related words, strongest first. About 116 million in all.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `associations.core.*` | 399,940 | 126 MB | 104 MB |
| `associations.full.*` | 2,056,954 | 487 MB | 408 MB |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `word` | string | The headword. Joins to `vocabulary`. |
| `associates` | list (`\|`-separated in TSV) | Related words and phrases, strongest first. |

Lists average 75 items in core and 56 in full. The most familiar words have more than 100.

## Example

`elephant` has 125 associates, beginning `tusk`, `pachyderm`, `trunk`, `elephant in the room`.
