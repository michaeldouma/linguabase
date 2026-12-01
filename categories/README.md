# Categories

A category and its member words: ask what belongs to `cardinal directions` and get the list. Each category has scores for how well it works in a game and how sensitive it is.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `categories.full.*` | 72,802 | 84 MB | 50 MB |

There is one tier; the file is named `.full`.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `category` | string | The category name. |
| `n_members` | int | Number of member words. |
| `members` | string | The member words, comma-separated. |
| `members_core` | string | The members that clearly belong. |
| `members_loose` | string | The members that belong more loosely. |
| `game_suitability` | int | How well the category works in a game, 1 to 5. |
| `category_strength` | int | How cohesive the category is, 1 to 5. |
| `sensitivity_topic` | string | How sensitive the topic is. |
| `sensitivity_innuendo` | string | Whether it invites innuendo or double meaning. |
| `cultural_scope` | string | How universal or culture-specific it is (`universal`, for one). |
| `alt_names` | string | Other names for the category. |
| `familiarity` | string | The members sorted by familiarity: `familiar=…; medium=…; hard=…; very_hard=…`. |
| `relatedness` | string | The members sorted by closeness to the category: `close=…; medium=…; oblique=…`. |

The three member columns are single strings with commas between the members, in Parquet as well as TSV. Split on commas, with care: a member can contain a comma.

## Example

`cardinal directions`: 8 members (`north, south, east, west, northeast, northwest, southeast, southwest`); `cultural_scope` universal; `game_suitability` 5.
