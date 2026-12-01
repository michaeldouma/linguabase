# Antonyms

For each word, its opposites, grouped by the axis of opposition. A word can have more than one axis: `cold` is opposed to `hot` on temperature and to `friendly` on emotional warmth. One row per word and axis.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `antonyms.core.*` | 1,594,196 | 115 MB | 101 MB |
| `antonyms.full.*` | 4,030,320 | 285 MB | 254 MB |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `word` | string | The headword. Joins to `vocabulary`. |
| `axis` | string | The dimension of opposition, as free text (`temperature`, `emotional warmth`). |
| `opposites` | list (`\|`-separated in TSV) | Opposites, each as `term:rating`. |

The rating is a whole number from 1 to 7; 7 is the strongest opposite. To parse an item, split it on the last `:`.

## Example

`cold` has six axes. Two of them:

- `temperature`: `hot:7 | warm:7 | boiling:6 | scorching:6`
- `emotional warmth`: `warm:7 | friendly:7 | cordial:6`

[`opposite_pairs`](../opposite_pairs/README.md) has opposing topics with a pool of words on each side.
