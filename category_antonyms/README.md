# Category antonyms

For a category, the categories opposed to it and their words, grouped by axis. Where [`antonyms`](../antonyms/README.md) gives the opposites of the word `cold`, a row here gives the category Cold its opposing categories and the words in them. One row per category and axis.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `category_antonyms.full.*` | 197,447 | 33 MB | 29 MB |

There is one tier; the file is named `.full`.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `category` | string | The category. |
| `axis` | string | The dimension of opposition, as free text. |
| `opposite_names` | list (`\|`-separated in TSV) | Opposing category names, each as `name:rating`. |
| `opposite_members` | list (`\|`-separated in TSV) | Words of the opposing categories, each as `term:rating`. |

Ratings run from 1 to 7; 7 is the strongest. To parse an item, split it on the last `:`.

## Example

Category `Cold`, axis `temperature`:

- `opposite_names`: `Hot:7 | Warm:5 | Scorching:6`
- `opposite_members`: `hot:7 | boiling:7 | scorching:7 | burning:7 | sweltering:7 | blazing:6`

The table is unfiltered: some categories are noisy or purely grammatical.
