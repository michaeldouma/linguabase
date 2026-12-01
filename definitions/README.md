# Definitions

One paragraph per term, about 55 words, covering its senses in plain prose. Written to be read on screen, as an explanation or a hint.

| File | Rows | Parquet | TSV.gz |
|---|--:|--:|--:|
| `definitions.core.*` | 398,053 | 47 MB | 47 MB |
| `definitions.full.*` | 2,023,418 | 230 MB | 230 MB |

## Columns

| Column | Type | Meaning |
|---|---|---|
| `word` | string | The headword. Joins to `vocabulary`. |
| `definition` | string | The paragraph. |

Text in `{curly braces}` is meant to be set in italics: usage examples, titles, foreign words, and words cited as words. Braces are the only markup. (A few definitions of programming terms quote literal braces or tags, such as `{ }` or `<nav>`.)

## Example

`elephant`: "An elephant is a massive land mammal with thick gray skin, a long trunk, and large ears, native to Africa and Asia. …"

## How they were written

About 5,000, for common and polysemous words, were handcrafted; the rest were drafted by a language model in a format developed by a lexicographer. None is copied from a dictionary.
