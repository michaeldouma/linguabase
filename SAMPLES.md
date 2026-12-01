# Samples

Each table's folder has a `sample.tsv`. Every sample holds the rows for the same 55 everyday words and phrases (the `WORDS` list in `make_samples.py`), so the samples join across tables.

- `vocabulary` also has the 200 most familiar terms.
- `topics` keeps up to 3 rows per headword.
- `category_antonyms`, `opposite_pairs` and `categories` have up to 60 rows whose name is one of the words or contains one.
- List cells are joined with `" | "` and cut to their first 40 items, as are the comma-separated member strings in `categories`.
- A row is left out if it contains a term that `scores_labels` rates X, R with sensitivity 2, or sensitivity 1, or a swear word in another language.

`make_samples.py` regenerates the samples from a release folder, reading the core file where a table has one.
