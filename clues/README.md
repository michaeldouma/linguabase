# Clues

For each word, clues in 26 styles, from a one-word hint to a figurative riddle to versions graded for learners and experts.

A word with more than one meaning also has a row for each of its other meanings; 30,653 words do. See [Clues by meaning](#clues-by-meaning).

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `clues.core.*` | 435,622 | 109 MB | 110 MB |
| `clues.full.*` | 1,694,311 | 433 MB | 433 MB |

## Columns

`word` (joins to `vocabulary`), then 26 clue columns, all strings, in this order:

| # | Column | Clue type |
|---|---|---|
| 1 | `clue_W1` | 1-word clue |
| 2 | `clue_W2` | 2-word clue |
| 3 | `clue_W3` | 3-word clue |
| 4 | `clue_W4` | 4-word clue |
| 5 | `clue_W5` | 5-word clue |
| 6 | `clue_SYN` | Synonym |
| 7 | `clue_DEF` | Definitional |
| 8 | `clue_CAT` | Category |
| 9 | `clue_FUN` | Function: what it does |
| 10 | `clue_ASS` | Association |
| 11 | `clue_PRO` | Property |
| 12 | `clue_CON` | Contrast: what it is not, or its opposite |
| 13 | `clue_FIG` | Figurative |
| 14 | `clue_EX` | Illustrative comparison |
| 15 | `clue_ACT` | Action |
| 16 | `clue_NEG` | What happens without it |
| 17 | `clue_SIT` | Situation |
| 18 | `clue_LOC` | Location |
| 19 | `clue_SND` | Sound |
| 20 | `clue_OBV` | Obvious |
| 21 | `clue_L1` | Learner level 1 |
| 22 | `clue_L2` | Learner level 2 |
| 23 | `clue_L3` | Learner level 3 |
| 24 | `clue_E1` | Expert level 1 |
| 25 | `clue_E2` | Expert level 2 |
| 26 | `clue_E3` | Expert level 3 |

Then three columns that tell a word's meanings apart:

| Column | Type | Meaning |
|---|---|---|
| `meaning` | string | `main` for the word's own row; otherwise a short name for another meaning of the word (`tree`, `ship`). |
| `senses` | list (`\|`-separated in TSV) | The word's senses (`sense` in `sense_associations`) that belong to this meaning. |
| `sense_words` | list (`\|`-separated in TSV) | Words and short phrases that a list using the word in this meaning is likely to contain. |

The key is `(word, meaning)`. Every word has one `main` row, and it comes first. For one row per word, keep the rows where `meaning` is `main`.

## Cells

- A cell holds a clue or `n/a`.
- No clue contains its answer.
- Trailing stars mark the clues the model rated best: `*`, `**` or `***`. Strip them for the plain clue.

## Example

`key`: `clue_W1` "Crucial", `clue_SYN` "Essential", `clue_CAT` "Hardware or music term", `clue_FIG` "What unlocks understanding ***"

```python
import pandas as pd
clues = pd.read_parquet("clues.core.parquet")
main = clues[clues.meaning == "main"]        # one row per word
```

## Clues by meaning

The 26 clues are one set per word, written for its main meaning. Beside a word used in another meaning, such a clue is wrong: in a list of where lichens grow, `bark` would read "Sharp canine vocalization". So `bark` has a row for each of its meanings (the dog's, the tree's, the ship, the shouted order, the chocolate candy), each with a short label and a list of words that tells the meanings apart.

| word | meaning | senses | clue_DEF |
|---|---|---|---|
| bark | main | alarm, dog | Sharp canine vocalization |
| bark | tree | inclusion, tree | Tree's outer covering |
| bark | ship | vessel | Sailing ship |
| bark | command | voice | Shout a command |
| bark | candy | | Sheet of chocolate candy |

`sense_words` for `bark` / `tree` begins: tree, trunk, wood, forest, timber, branch, oak, birch, cork, cinnamon, sap, rough.

### The rows

- The `main` row has all 26 clues. Its short label is `clue_DEF` (`clue_W3` where it has no `clue_DEF`).
- A row for another meaning has that meaning's label in `clue_DEF`: 2 to 4 words in the style of the other `clue_DEF` entries, without stars. Its other clue cells are `n/a`.
- `senses` and `sense_words` are filled for the 47,360 words whose meanings were sorted. Every other word has its `main` row only, with both lists empty.

### Meanings and senses

The senses in `senses` and `sense_associations` are fine-grained. "cleaning" has senses for household, professional, sanitizing and dental cleaning, and one label, "Removing dirt and mess", is true of all of them. A meaning groups the senses that one label describes. Each sense of a sorted word belongs to exactly one of its meanings, and most belong to `main`. A meaning that the sense tables do not have has an empty `senses` list.

### Choosing a label

To label a word where it stands in a list of words, score each of its meanings against the list. Three things count.

1. **The company the word keeps.** Each word of the list, with the list's headword and sense name if it has them, counts 3. Each of the first 12 `associates` of those words (from `associations`) counts 1; leave out the associates of the word being labeled. A meaning's key is its `sense_words`, the names in `senses`, and the `associates` of those senses in `sense_associations`. Add up the counts of the words in the key. A key word that only shares a root with a list word counts 1.2.
2. **The kind of thing the list holds.** Take the words of the other list members' `clue_CAT` and `clue_DEF` (their `main` rows). Each member whose clue shares a word or root with the meaning's label, sense words or sense names adds 0.5.
3. **Part of speech.** Add 4 times the share of the other members whose own labels have the same part of speech as the meaning's label.

Use the label of the highest-scoring meaning, but keep the `main` label unless another meaning scores more than 3 points higher. Compare in lowercase, with hyphens read as spaces.

### Which words have them

47,360 words have their meanings sorted: the 30,000 that most often stand among the first four words of a sense list; 17,201 of the next 100,000, the ones found to have more than one meaning; and 159 others found in use in a meaning their label did not cover. 30,653 of the 47,360 have more than one meaning, which adds 55,648 rows.

## How it was made

A language model wrote the 26 clues for each word and starred the ones it rated best. Later, a language model sorted each word's senses into meanings and wrote the labels, working from the word's senses, its existing clues and a sample of the lists the word stands in. 7,838 of the added rows reuse one of the word's own clues as the label; the rest were written new. Labels were checked for containing their own word.
