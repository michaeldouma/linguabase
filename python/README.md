# linguabase for Python

Look up a word's related words, opposites, senses, family, definition, clues and familiarity.

```sh
pip install "git+https://github.com/michaeldouma/linguabase#subdirectory=python"
```

```python
import linguabase as lb

lb.related("cold", 5)         # ['snow', 'ice cold', 'frostbite', 'winter', 'cold snap']
lb.opposites("cold")          # {'temperature': [('hot', 7), ('warm', 7), ...], 'emotional warmth': [...], ...}
lb.senses("crane")            # ['bird', 'machine', 'neck', 'origami']
lb.related_by_sense("crane")  # {'bird': ['heron', 'stork', ...], 'machine': ['hoist', 'boom', ...], ...}
lb.family("bridge")           # ['bridges', 'bridging', 'bridged', 'drawbridge', ...]
lb.definition("elephant")     # 'An elephant is a massive land mammal ...'
lb.clues("key")               # {'W1': 'Crucial', 'SYN': 'Essential', 'CAT': 'Hardware or music term', ...}
lb.familiarity("night sky")   # {'score': 0.9968, 'rank': 5648, 'in_core': True}
lb.scores("elephant")         # {'iconability': 0.85, 'content_rating': 'G', ...}
```

From a terminal:

```sh
linguabase related cold
linguabase opposites cold
linguabase define elephant
```

Each table is fetched from Hugging Face the first time a function needs it and kept in `~/.cache/linguabase`. The largest of them, the related words, is 126 MB. The data is pinned to Linguabase 1.1.

Lookups use the 400,000-word core. Pass `tier="full"` for all 2 million terms. `lb.path("antonyms")` returns the local Parquet file, for your own queries. If you already have the download, set `LINGUABASE_DATA` to its folder and nothing is fetched.

It needs Python 3.9 or later, and installs `duckdb` and `certifi`.
