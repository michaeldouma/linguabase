"""Look up English words in Linguabase.

    import linguabase as lb
    lb.related("cold")        # ['snow', 'ice cold', 'frostbite', ...]   from data inside the package
    lb.rank("cold")           # its familiarity rank; 1 is the most familiar
    lb.opposites("cold")      # {'temperature': [('hot', 7), ...], ...}   fetches a table on first use

related() and rank() read a thesaurus that comes with the package: about
100,000 words and phrases, up to 30 related words each. Nothing is downloaded.

For more words or longer lists, load a larger thesaurus file with load(), or
install the tables option (pip install "linguabase[tables]") and pass
tier="core" (400,000 words) or tier="full" (2 million terms). The other
functions read the Linguabase tables and need that option too. Each table is
fetched from Hugging Face the first time it is needed and kept in a cache
folder; to use a copy you already have, set LINGUABASE_DATA to the folder
that holds vocabulary/, associations/ and the other table folders.

Data: Linguabase 1.1, public domain (CC0).
"""
from __future__ import annotations

import gzip
import os
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path

__version__ = "1.1.0"
DATA_VERSION = "1.1"

# The Hugging Face revision of Linguabase 1.1, so every install reads the same data.
_REVISION = "c07b767cd80fb8203ed5016ef721c15459f7ad8a"
_BASE = "https://huggingface.co/datasets/linguabase/linguabase/resolve/" + _REVISION

# Parquet sizes in MB, shown before a download.
_SIZES = {
    ("vocabulary", "core"): 6, ("vocabulary", "full"): 24,
    ("associations", "core"): 132, ("associations", "full"): 511,
    ("senses", "core"): 7, ("senses", "full"): 27,
    ("sense_associations", "core"): 162, ("sense_associations", "full"): 622,
    ("word_families", "core"): 12, ("word_families", "full"): 54,
    ("antonyms", "core"): 120, ("antonyms", "full"): 299,
    ("definitions", "core"): 50, ("definitions", "full"): 241,
    ("clues", "core"): 114, ("clues", "full"): 454,
    ("scores_labels", "core"): 4, ("scores_labels", "full"): 13,
    ("opposite_pairs", "full"): 49, ("category_antonyms", "full"): 34,
    ("categories", "full"): 88, ("topics", "full"): 88,
}
_SINGLE = {"opposite_pairs", "category_antonyms", "categories", "topics"}
TABLES = sorted({table for table, _ in _SIZES})

# ---------------------------------------------------------------- the thesaurus in the package

_DATA = Path(__file__).parent / "data"
_lists = None   # headword -> "related,related,..." (split on lookup)
_ranks = None   # headword -> familiarity rank


def _read_lines(file):
    opener = gzip.open if str(file).endswith(".gz") else open
    with opener(file, "rt", encoding="utf-8") as f:
        for line in f:
            if line.endswith("\n"):
                line = line[:-1]
            if line:
                yield line


def load(file=None) -> int:
    """Use another thesaurus file for related(): a headword, then its related
    words, commas between, one line per headword (.txt or .txt.gz). Larger
    cuts are attached to the releases at github.com/michaeldouma/linguabase.
    Call with no argument to go back to the one in the package.
    Returns the number of headwords.
    """
    global _lists
    lists = {}
    for line in _read_lines(file or _DATA / "related-words.txt.gz"):
        head, _, rest = line.partition(",")
        lists[head] = rest
    _lists = lists
    return len(lists)


def _lookup(table, word):
    if word in table:
        return table[word]
    lower = word.lower()
    return table.get(lower) if lower != word else None


def related(word: str, n: int | None = None, tier: str | None = None) -> list[str]:
    """Related words and phrases, strongest first.

    By default this reads the thesaurus in the package: about 100,000 words
    and phrases, up to 30 related words each. tier="core" reads the
    associations table for the 400,000 core words (about 75 related words
    each), and tier="full" the table for all 2 million terms; either fetches
    that table the first time.
    """
    if tier is None:
        if _lists is None:
            load()
        found = _lookup(_lists, word)
        items = found.split(",") if found else []
    else:
        rows = _rows("associations", word, "associates", tier)
        items = list(rows[0][0]) if rows else []
    return items[:n] if n else items


def rank(word: str) -> int | None:
    """Familiarity rank among all English terms; 1 is the most familiar.
    Read from the package, for the words of its thesaurus. None for other words;
    familiarity() covers all 2 million terms."""
    global _ranks
    if _ranks is None:
        ranks = {}
        for line in _read_lines(_DATA / "familiarity.txt.gz"):
            head, _, value = line.partition("\t")
            ranks[head] = int(value)
        _ranks = ranks
    return _lookup(_ranks, word)


def words() -> list[str]:
    """Every headword of the thesaurus in use, in alphabetical order."""
    if _lists is None:
        load()
    return list(_lists)


# ---------------------------------------------------------------- the tables

_con = None


def _connection():
    global _con
    if _con is None:
        try:
            import duckdb
        except ImportError:
            raise ImportError(
                'this reads the Linguabase tables, which needs the "tables" option: '
                'pip install "linguabase[tables]"') from None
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
    if table not in TABLES:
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
        size = _SIZES[(table, tier)]
        print(f"linguabase: downloading {name} ({size} MB) from Hugging Face to {p.parent}, once", file=sys.stderr)
        tmp = p.with_suffix(".part")
        try:
            response = _open(f"{_BASE}/{table}/{name}")
        except urllib.error.URLError as e:
            if isinstance(e.reason, ssl.SSLCertVerificationError):
                raise RuntimeError(
                    "this Python has no root certificates, so the download cannot be verified; "
                    'install them with: pip install "linguabase[tables]"') from None
            raise
        p.parent.mkdir(parents=True, exist_ok=True)
        with response as r, open(tmp, "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
        tmp.replace(p)
    return str(p)


def _rows(table: str, word: str, columns: str = "*", tier: str = "core"):
    con = _connection()   # first, so a missing option is reported before anything is downloaded
    file = path(table, tier)
    sql = f"SELECT {columns} FROM read_parquet(?) WHERE word = ?"
    rows = con.execute(sql, [file, word]).fetchall()
    if not rows and word != word.lower():
        rows = con.execute(sql, [file, word.lower()]).fetchall()
    return rows


def familiarity(word: str) -> dict | None:
    """Score (0 to 1), rank (1 is the most familiar) and core membership, for any of the 2 million terms.
    Reads the vocabulary table."""
    rows = _rows("vocabulary", word, "familiarity_score, familiarity_rank, in_core", "full")
    if not rows:
        return None
    score, rank_, in_core = rows[0]
    return {"score": score, "rank": rank_, "in_core": in_core}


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
    con = _connection()
    file = path("clues", tier)
    sql = "SELECT * FROM read_parquet(?) WHERE word = ? AND meaning = 'main'"
    cur = con.execute(sql, [file, word])
    row = cur.fetchone()
    if row is None and word != word.lower():
        cur = con.execute(sql, [file, word.lower()])
        row = cur.fetchone()
    if row is None:
        return {}
    out = {}
    for column, value in zip(cur.description, row):
        name = column[0]
        if name.startswith("clue_") and value and value != "n/a":
            out[name[5:]] = value.rstrip("* ").rstrip()
    return out


def scores(word: str, tier: str = "core") -> dict:
    """The word's scores and labels: content rating, sensitivity, drawability and the rest."""
    con = _connection()
    file = path("scores_labels", tier)
    cur = con.execute("SELECT * FROM read_parquet(?) WHERE word = ?", [file, word])
    row = cur.fetchone()
    if row is None:
        return {}
    return {d[0]: v for d, v in zip(cur.description, row) if d[0] != "word" and v is not None}


__all__ = [
    "related", "rank", "words", "load",
    "familiarity", "opposites", "senses", "related_by_sense", "family", "definition", "clues", "scores",
    "path", "cache_dir", "TABLES", "DATA_VERSION",
]
