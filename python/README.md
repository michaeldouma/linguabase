# linguabase for Python

A thesaurus of about 100,000 English words and phrases, inside the package. Nothing is downloaded.

```sh
pip install "git+https://github.com/michaeldouma/linguabase#subdirectory=python"
```

```python
import linguabase as lb

lb.related("cold", 5)      # ['snow', 'ice cold', 'frostbite', 'winter', 'cold snap']
lb.related("night sky")    # ['constellation', 'stargazing', 'looking up', ...]  up to 30
lb.rank("cold")            # 517: its familiarity rank among all English terms; 1 is the most familiar
```

```sh
linguabase related cold
linguabase rank cold
```

The package is 13 MB and has no dependencies.

## More words, longer lists

Two larger files are attached to the [release](https://github.com/michaeldouma/linguabase/releases/tag/v1.1.0). Download one and load it:

```python
lb.load("related-words-400k.txt.gz")   # 397,130 words and phrases, up to 30 related words each (47 MB)
lb.load("related-words-deep.txt.gz")   # the 100,000, up to 100 related words each (29 MB)
```

## The full tables

Opposites, senses, word families, definitions, clues and scores are in the Linguabase tables, which live on Hugging Face, Zenodo and Kaggle. With the `tables` option, each table is fetched from Hugging Face the first time a function needs it and kept in `~/.cache/linguabase`:

```sh
pip install "linguabase[tables] @ git+https://github.com/michaeldouma/linguabase#subdirectory=python"
```

```python
lb.related("cold", tier="core")  # the whole list, for any of the 400,000 core words; tier="full" for all 2 million terms
lb.opposites("cold")             # {'temperature': [('hot', 7), ('warm', 7), ...], 'emotional warmth': [...], ...}
lb.senses("crane")               # ['bird', 'machine', 'neck', 'origami']
lb.related_by_sense("crane")     # {'bird': ['heron', 'stork', ...], 'machine': ['hoist', 'boom', ...], ...}
lb.family("bridge")              # ['bridges', 'bridging', 'bridged', 'drawbridge', ...]
lb.definition("elephant")        # 'An elephant is a massive land mammal ...'
lb.clues("key")                  # {'W1': 'Crucial', 'SYN': 'Essential', 'CAT': 'Hardware or music term', ...}
lb.familiarity("night sky")      # {'score': 0.9968, 'rank': 5648, 'in_core': True}
lb.scores("elephant")            # {'iconability': 0.85, 'content_rating': 'G', ...}
```

The tables are large: the related words for the core are 132 MB, and a message says so before each download. `lb.path("antonyms")` returns the local Parquet file, for your own queries. If you already have the download, set `LINGUABASE_DATA` to its folder and nothing is fetched. The option installs `duckdb` and `certifi`.

Python 3.9 or later. Data: Linguabase 1.1, public domain (CC0).
