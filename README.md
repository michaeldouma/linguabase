# Linguabase

Linguabase is a dataset of how English words and phrases relate: which are associated, which are opposites, which share a root, what senses a word has, how to define or clue it, and how familiar it is. It has 13 tables and more than 250 million word-to-word relationships. It is in the public domain (CC0).

[IDEA.org](https://idea.org), a nonprofit, built it to make word games; the daily puzzle In Other Words runs on it.

This repository holds a one-file thesaurus cut from the data, packages for Python and JavaScript, a sample and a guide for each table, and example scripts (in `scripts/`). The full data is on [Hugging Face](https://huggingface.co/datasets/linguabase/linguabase), [Zenodo](https://doi.org/10.5281/zenodo.20788427) and [Kaggle](https://www.kaggle.com/datasets/linguabase/linguabase). To report an error in the data, open an issue here.

## Use it

- **One file.** [`thesaurus/related-words.txt`](thesaurus/README.md): about 100,000 words and phrases, each with up to 30 related words, in the layout of the Moby thesaurus file. 32 MB. Larger cuts are on the [release](https://github.com/michaeldouma/linguabase/releases/tag/v1.1.0).
- **Python.** `pip install linguabase`, then `linguabase.related("cold")`. The file is inside the package; an option adds the full tables, fetched on first use. [Guide](python/README.md).
- **JavaScript.** `npm install linguabase`, then `related('cold')`, `rank('cold')`. The file is inside the package. [Guide](js/README.md).
- **Everything.** The 13 tables below, as Parquet and TSV, from the three hosts above.

## Tables

| Table | Key | Full rows | Core rows | Contents |
|---|---|--:|--:|---|
| [`vocabulary`](vocabulary/README.md) | `word` | 1,983,143 | 399,996 | Every term, with its familiarity score and rank |
| [`associations`](associations/README.md) | `word` | 2,056,954 | 399,940 | Related words for each term, strongest first (116 million in all) |
| [`senses`](senses/README.md) | `word` | 1,561,710 | 363,842 | The senses of each word, as short labels |
| [`sense_associations`](sense_associations/README.md) | `word`, `sense` | 6,123,433 | 1,613,541 | Related words for each sense |
| [`word_families`](word_families/README.md) | `word` | 1,448,456 | 357,949 | Words that share a root |
| [`antonyms`](antonyms/README.md) | `word`, `axis` | 4,030,320 | 1,594,196 | Opposites along a named axis, each rated 1 to 7 |
| [`opposite_pairs`](opposite_pairs/README.md) | pair | 162,942 | | Pairs of opposing topics, each with its pool of words |
| [`category_antonyms`](category_antonyms/README.md) | `category`, `axis` | 197,447 | | A category's opposing categories and their words |
| [`definitions`](definitions/README.md) | `word` | 2,023,418 | 398,053 | One paragraph per term |
| [`clues`](clues/README.md) | `word`, `meaning` | 1,694,311 | 435,622 | Clues in 26 styles for each word |
| [`categories`](categories/README.md) | `category` | 72,802 | | A category and its member words |
| [`topics`](topics/README.md) | `headword`, `sense` | 373,382 | | Sets of words around a headword, rated by audience |
| [`scores_labels`](scores_labels/README.md) | `word` | 1,521,318 | 399,984 | Per-word scores for filtering: content rating, sensitivity, drawability and others |

Each table's folder has a guide with its columns and an example, and a `sample.tsv` with the rows for the same 55 words, so the samples join.

The data covers all of English, slurs and profanity included. `scores_labels` has a content rating (G to X) and a sensitivity score to filter on.

## Core and full

Tables keyed on a word come in two tiers.

`full` has every term: about 2 million, ranked by familiarity. The most familiar are common words. By rank 400,000 to 500,000 the terms are more obscure but still legitimate. Lower than that it is mostly technical terms, alternative spellings, typos and noise, kept so that you can set your own cutoff on `familiarity_score`.

`core` has the 400,000 headwords chosen for word games. It is a curated selection, not the top 400,000 by score: some less familiar words were added for their visual or topical value, and some more familiar ones were left out. Every core word is also in `full`.

The tier applies to the headword. The lists inside a row (associates, relatives, opposites) are not cut to core. To restrict them, join back to `vocabulary` and keep the rows where `in_core` is true.

The four tables keyed on a topic or category come in one tier. Their files are named `.full`.

## Formats

Each table comes as `.parquet` (typed columns, zstd) and `.tsv.gz` (tab-separated, gzip). Both hold the same rows.

A list is a `list<string>` column in Parquet. In TSV it is one string with `|` between the items. (`categories` uses commas; see its guide.) TSV fields follow RFC 4180 quoting: a field is in double quotes only if it holds a tab, a newline, a double quote or a leading `#`, and a double quote inside it is doubled.

```python
import pandas as pd
voc = pd.read_parquet("vocabulary/vocabulary.core.parquet")
voc = pd.read_csv("vocabulary/vocabulary.core.tsv.gz", sep="\t")
```

```sql
-- DuckDB reads either format in place.
-- Associations for the more familiar terms:
SELECT a.word, a.associates
FROM   'associations/associations.full.parquet' a
JOIN   'vocabulary/vocabulary.full.parquet'     v USING (word)
WHERE  v.familiarity_score > 0.5;
```

The paths are those of the full download.

## How it was made

The first layers were built with classical methods, LDA and Word2Vec among them, and 2.3 million hours of NSF supercomputer time in 2013, from sources such as WordNet, Roget's Thesaurus, the NASA Thesaurus and Library of Congress classifications. A few years ago graduate students built thousands of related-word groups.

Over the last two years, with a $295,000 grant from the U.S. National Science Foundation and $300,000 in credits from Microsoft, the work was extended to all of English using language models: more than 130 million calls, extensively post-processed and cross-referenced. The models generated much of the raw material and then checked, rated and ranked all of it.

The familiarity ranking was reconstructed from millions of small, overlapping comparison sorts rather than asked for directly. About 5,000 definitions, for common and polysemous words, were handcrafted; the rest were drafted by a language model in a format developed by a lexicographer.

## License

CC0 1.0 Universal. Public domain: no attribution required, commercial use allowed. The full text is in [LICENSE](LICENSE).

## Links

- [linguabase.org](https://www.linguabase.org): essays, demos, and the [download page](https://www.linguabase.org/download.html)
- Contact: linguabase@idea.org
