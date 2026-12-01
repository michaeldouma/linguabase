"""Look up English words in Linguabase.

    import linguabase as lb
    lb.related("cold")       # ['snow', 'ice cold', 'frostbite', ...]
    lb.opposites("cold")     # {'temperature': [('hot', 7), ('warm', 7), ...], ...}
    lb.familiarity("cold")   # {'score': 0.99..., 'rank': ..., 'in_core': True}

The data is Linguabase 1.1 (CC0). Each table is fetched from Hugging Face the
first time it is needed and kept in a cache folder. To use a copy you have
already downloaded, set LINGUABASE_DATA to the folder that holds vocabulary/,
associations/ and the other table folders.
"""
from __future__ import annotations

import os
import ssl
import sys
import urllib.request
from pathlib import Path

import duckdb

__version__ = "1.1.0"
DATA_VERSION = "1.1"

# The Hugging Face revision of Linguabase 1.1, so every install reads the same data.
_REVISION = "c07b767cd80fb8203ed5016ef721c15459f7ad8a"
_BASE = "https://huggingface.co/datasets/linguabase/linguabase/resolve/" + _REVISION

_TIERED = {
    "vocabulary", "associations", "senses", "sense_associations", "word_families",
    "antonyms", "definitions", "clues", "scores_labels",
}
_SINGLE = {"opposite_pairs", "category_antonyms", "categories", "topics"}
TABLES = sorted(_TIERED | _SINGLE)

_con = None


def _connection():
    global _con
    if _con is None:
        _con = duckdb.connect()
    return _con


def cache_dir() -> Path:
    """The folder downloaded tables are kept in."""
    root = os.environ.get("LINGUABASE_CACHE")
    if root:
        return Path(root)
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return Path(base) / "linguabase" / DATA_VERSION


def _open(url: str):
    # Some Python installs (python.org builds on macOS, for one) have no root
    # certificates of their own, so use certifi's.
    try:
        import certifi
        context = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        context = None
    return urllib.request.urlopen(url, context=context)


def path(table: str, tier: str = "core") -> str:
    """The local Parquet file for a table, downloading it first if needed.

    tier is "core" (400,000 curated headwords) or "full" (about 2 million terms).
    The four tables keyed on a topic or category have one tier.
    """
    if table not in _TIERED and table not in _SINGLE:
        raise ValueError(f"unknown table {table!r}; the tables are: {', '.join(TABLES)}")
    if table in _SINGLE:
        tier = "full"
    elif tier not in ("core", "full"):
        raise ValueError('tier must be "core" or "full"')
    name = f"{table}.{tier}.parquet"

    local = os.environ.get("LINGUABASE_DATA")
    if local:
        p = Path(local) / table / name
        if not p.exists():
            raise FileNotFoundError(f"{p} not found (LINGUABASE_DATA is set to {local})")
        return str(p)

    p = cache_dir() / table / name
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        url = f"{_BASE}/{table}/{name}"
        print(f"linguabase: downloading {name} to {p.parent} (once)", file=sys.stderr)
        tmp = p.with_suffix(".part")
        with _open(url) as r, open(tmp, "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
        tmp.replace(p)
    return str(p)


def _rows(table: str, word: str, columns: str = "*", tier: str = "core", key: str = "word"):
    file = path(table, tier)
    con = _connection()
    sql = f"SELECT {columns} FROM read_parquet(?) WHERE {key} = ?"
    rows = con.execute(sql, [file, word]).fetchall()
    if not rows and word != word.lower():
        rows = con.execute(sql, [file, word.lower()]).fetchall()
    return rows


def related(word: str, n: int | None = None, tier: str = "core") -> list[str]:
    """Related words and phrases, strongest first."""
    rows = _rows("associations", word, "associates", tier)
    items = list(rows[0][0]) if rows else []
    return items[:n] if n else items


def familiarity(word: str) -> dict | None:
    """How familiar the word is: a score from 0 to 1, and a rank (1 is the most familiar)."""
    rows = _rows("vocabulary", word, "familiarity_score, familiarity_rank, in_core", "full")
    if not rows:
        return None
    score, rank, in_core = rows[0]
    return {"score": score, "rank": rank, "in_core": in_core}


def opposites(word: str, tier: str = "core") -> dict[str, list[tuple[str, int]]]:
    """Opposites grouped by axis, each with a strength from 1 to 7."""
    out: dict[str, list[tuple[str, int]]] = {}
    for axis, items in _rows("antonyms", word, "axis, opposites", tier):
        pairs = []
        for item in items:
            term, _, rating = item.rpartition(":")
            pairs.append((term, int(rating)) if rating.isdigit() else (item, 0))
        out[axis] = pairs
    return out


def senses(word: str, tier: str = "core") -> list[str]:
    """Short labels for the word's senses."""
    rows = _rows("senses", word, "sense_labels", tier)
    return list(rows[0][0]) if rows else []


def related_by_sense(word: str, tier: str = "core") -> dict[str, list[str]]:
    """Related words for each sense of the word."""
    return {sense: list(items) for sense, items in _rows("sense_associations", word, "sense, associates", tier)}


def family(word: str, tier: str = "core") -> list[str]:
    """Words that share the word's root."""
    rows = _rows("word_families", word, "relatives", tier)
    return list(rows[0][0]) if rows else []


def definition(word: str, tier: str = "core") -> str | None:
    """A one-paragraph definition. Text in {braces} is meant to be italic."""
    rows = _rows("definitions", word, "definition", tier)
    return rows[0][0] if rows else None


def clues(word: str, tier: str = "core") -> dict[str, str]:
    """The word's clues by style (W1, SYN, DEF, FIG ...), without the 'n/a' cells or the stars."""
    file = path("clues", tier)
    con = _connection()
    cur = con.execute("SELECT * FROM read_parquet(?) WHERE word = ? AND meaning = 'main'", [file, word])
    row = cur.fetchone()
    if row is None and word != word.lower():
        cur = con.execute("SELECT * FROM read_parquet(?) WHERE word = ? AND meaning = 'main'", [file, word.lower()])
        row = cur.fetchone()
    if row is None:
        return {}
    names = [d[0] for d in cur.description]
    out = {}
    for name, value in zip(names, row):
        if name.startswith("clue_") and value and value != "n/a":
            out[name[5:]] = value.rstrip("* ").rstrip()
    return out


def scores(word: str, tier: str = "core") -> dict:
    """The word's scores and labels: content rating, sensitivity, drawability and the rest."""
    file = path("scores_labels", tier)
    con = _connection()
    cur = con.execute("SELECT * FROM read_parquet(?) WHERE word = ?", [file, word])
    row = cur.fetchone()
    if row is None:
        return {}
    return {d[0]: v for d, v in zip(cur.description, row) if d[0] != "word" and v is not None}


__all__ = [
    "related", "familiarity", "opposites", "senses", "related_by_sense", "family",
    "definition", "clues", "scores", "path", "cache_dir", "TABLES", "DATA_VERSION",
]
