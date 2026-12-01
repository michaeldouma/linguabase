# Scores and labels

Per-word scores for filtering the other tables for an audience: content rating, sensitivity, how American a word is, how much it depends on pop culture, how easily it is drawn, and others.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `scores_labels.core.*` | 399,984 | 3 MB | 4 MB |
| `scores_labels.full.*` | 1,521,318 | 12 MB | 13 MB |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `word` | string | The headword. Joins to `vocabulary`. |
| `iconability` | double | How well the word can be drawn as a small icon, from 0 to 1. |
| `game_suitability` | int | How well the word works in a game, 1 to 7. |
| `morph_type` | string | `simple`, `derived`, `fused compound` or `multi-word`. |
| `content_rating` | string | `G`, `PG`, `PG-13`, `R` or `X`. |

Thirteen scales, each from 1 to 5:

| Column | A higher score means |
|---|---|
| `kid_appropriate` | More appropriate for children |
| `kid_familiar` | More familiar to children |
| `cultural_scope` | More culturally universal |
| `americana` | Less American (1 is strongly American, 5 universal) |
| `time_stability` | More timeless |
| `sensitivity` | Less sensitive |
| `concreteness` | More concrete |
| `register` | More formal (1 is slang, 3 neutral, 5 formal) |
| `domain_specificity` | More general, less jargon |
| `emotional_valence` | More positive |
| `geographic_english` | More globally standard English |
| `pop_culture` | Less dependent on pop culture |
| `religiosity` | Less religiously specific |

On every scale but `register`, 5 is the more accessible or universal end.

In the full tier, 1,515,316 terms have a content rating and about 1.3 million have the thirteen scales. `game_suitability` and `morph_type` are filled for about 680,000 terms and `iconability` for 598,674. The 218,682 phrases added after the scoring run have a content rating only.

## Example

`elephant`: `iconability` 0.85, `americana` 5, `content_rating` G.
