# Word families

For each word, the words that share its root: inflections, derivatives and compounds.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `word_families.core.*` | 357,949 | 12 MB | 8 MB |
| `word_families.full.*` | 1,448,456 | 51 MB | 34 MB |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `word` | string | The headword. Joins to `vocabulary`. |
| `relatives` | list (`\|`-separated in TSV) | Words of the same family. |

## Example

`bridge`: `bridges | bridging | bridged | drawbridge | footbridge | bridgeless | bridgehead | bridgeable`

## Core and full

`full` is every candidate family. `core` was filtered further, by string similarity, so use `core` when precision matters. An etymology audit removed 288,054 false cognates, such as `dig` / `digress`, from both tiers; `full` can still hold look-alikes the audit did not reach.
