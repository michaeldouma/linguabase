#!/usr/bin/env python3
"""Write <table>/sample.tsv for each of the thirteen Linguabase tables.

Usage:  python3 make_samples.py RELEASE_FOLDER [OUTPUT_FOLDER]

RELEASE_FOLDER is a Linguabase release: the folder that holds vocabulary/,
associations/ and the other table folders, each with its .parquet files.
OUTPUT_FOLDER is the repository root; it defaults to the folder this script
is in. Needs pyarrow. The parquet files are read in batches, so the large
tables are never loaded whole.

How rows are chosen:
  - Tables keyed on a word (or headword): the rows for WORDS, in list order.
    topics holds many rows per headword; it keeps the best HEADWORD_ROWS.
  - vocabulary: the rows for WORDS, then the TOP_FAMILIAR most familiar
    terms by familiarity_score.
  - Tables keyed on a name (category_antonyms, opposite_pairs, categories):
    up to NAME_ROWS rows whose name is one of WORDS, or, if there are too
    few of those, contains one of WORDS as a whole word; spread across the
    words.
  - The core file is used where a table has one.
  - List cells are joined with " | " and cut to their first MAX_ITEMS items.
    In categories, the comma-separated member strings are cut the same way.
  - A row is left out if any of its words or phrases is rated X in
    scores_labels, has sensitivity 1 there, or is rated R with sensitivity 2
    (the release's own content labels; see Screen below), or is one of the
    few terms in EXTRA_FLAGGED.
"""
import csv
import heapq
import os
import re
import sys

import pyarrow.parquet as pq

WORDS = [
    'elephant', 'bridge', 'crane', 'hammer', 'mother', 'key', 'honey', 'dog',
    'cat', 'river', 'music', 'sugar', 'peace', 'remind', 'alarm', 'shiver',
    'calendar', 'forgive', 'moment', 'anniversary', 'cloud', 'garden',
    'mirror', 'piano', 'thunder', 'whisper', 'anchor', 'candle', 'compass',
    'harvest', 'island', 'journey', 'lantern', 'meadow', 'orchard', 'puzzle',
    'quilt', 'rainbow', 'saddle', 'telescope', 'umbrella', 'village',
    'window', 'yarn', 'zebra', 'night sky', 'boiling water', 'comfort food',
    'road trip', 'rain check', 'ice cream', 'high school', 'post office',
    'living room', 'thank you',
]

MAX_ITEMS = 40          # list cells keep their first 40 items
NAME_ROWS = 60          # rows kept for the tables keyed on a name
TOP_FAMILIAR = 200      # extra vocabulary rows, most familiar first
HEADWORD_ROWS = 3       # topics rows kept per headword, best first
MAX_BYTES = 500_000     # no sample may be larger than this
BATCH = 10_000          # rows read at a time

# table -> how its rows are chosen: the key column, or the name columns
WORD_KEYED = {
    'vocabulary': 'word', 'scores_labels': 'word', 'associations': 'word',
    'senses': 'word', 'sense_associations': 'word', 'word_families': 'word',
    'antonyms': 'word', 'definitions': 'word', 'clues': 'word',
    'topics': 'headword',
}
NAME_KEYED = {
    'category_antonyms': ['category'],
    'opposite_pairs': ['topic_a', 'topic_b'],
    'categories': ['category'],
}
# string columns that hold comma-separated lists
COMMA_LISTS = {
    'categories': ['members', 'members_core', 'members_loose',
                   'familiarity', 'relatedness', 'alt_names'],
}
# terms a review of the samples found that the labels rate too mildly
# (swearing in other languages); screened as if flagged
EXTRA_FLAGGED = {'cazzo', 'merde', 'scheisse', 'scheiße'}
ORDER = ['vocabulary', 'scores_labels', 'associations', 'senses',
         'sense_associations', 'word_families', 'antonyms',
         'category_antonyms', 'opposite_pairs', 'definitions', 'clues',
         'categories', 'topics']


def parquet_path(release, table):
    """The table's core file if it has one, else its full file."""
    for tier in ('core', 'full'):
        p = os.path.join(release, table, f'{table}.{tier}.parquet')
        if os.path.exists(p):
            return p
    sys.exit(f'no parquet file for {table} under {release}')


def batches(path, columns=None):
    """Yield the file as record batches of BATCH rows, one at a time."""
    pf = pq.ParquetFile(path)
    for b in pf.iter_batches(batch_size=BATCH, columns=columns,
                             use_threads=False):
        yield b


# ---- the content screen ---------------------------------------------------
class Screen:
    """The release's own content labels, from scores_labels (full tier, so
    the screen also covers words outside the core). A term is flagged when
    it is rated X, has sensitivity 1, or is rated R with sensitivity 2.
    Case matters ("Saw" the film is flagged, "saw" is not), except that a
    capitalised form of a flagged lowercase term is flagged too. Single
    words inside longer text are checked against the lowercase terms only,
    so a clue that opens with "Colored" is not read as the flagged name."""

    def __init__(self, release):
        p = os.path.join(release, 'scores_labels',
                         'scores_labels.full.parquet')
        if not os.path.exists(p):
            p = parquet_path(release, 'scores_labels')
        self.flagged, self.phrases = set(), set()
        for b in batches(p, ['word', 'content_rating', 'sensitivity']):
            d = b.to_pydict()
            for w, r, s in zip(d['word'], d['content_rating'],
                               d['sensitivity']):
                if r == 'X' or s == 1 or (r == 'R' and s == 2):
                    self.flagged.add(w)
                if ' ' in w:
                    self.phrases.add(w)      # rated phrases, flagged or not
        self.flagged |= EXTRA_FLAGGED
        self.lower = {w for w in self.flagged if w == w.lower()}

    def bad(self, term):
        return term in self.flagged or term.lower() in self.lower

    def unsafe(self, text):
        """Check the text, its list pieces (split on , ; | = with any
        ':rating' removed), and the words of each piece. A phrase the
        release rates itself is judged by its own rating ("cum laude")."""
        for piece in [text] + re.split(r'[,;|=]', text):
            piece = strip(re.sub(r':\d+$', '', piece.strip()))
            if not piece:
                continue
            if self.bad(piece):
                return True
            if piece in self.phrases:
                continue
            if any(strip(t).lower() in self.lower for t in piece.split()):
                return True
        return False

    def clean(self, row):
        """True if no text in the row is flagged."""
        for v in row.values():
            for x in (v if isinstance(v, list) else [v]):
                if isinstance(x, str) and self.unsafe(x):
                    return False
        return True


def strip(s):
    """Remove punctuation from both ends."""
    return re.sub(r'^\W+|\W+$', '', s)


# ---- cells ------------------------------------------------------------------
def cut(table, row):
    """Cut long list cells to MAX_ITEMS items. Returns (row, n_cut)."""
    out, n = {}, 0
    for k, v in row.items():
        if isinstance(v, list) and len(v) > MAX_ITEMS:
            v, n = v[:MAX_ITEMS], n + 1
        elif k in COMMA_LISTS.get(table, ()) and isinstance(v, str):
            parts = v.split(',')
            if len(parts) > MAX_ITEMS:
                v, n = ','.join(parts[:MAX_ITEMS]), n + 1
        out[k] = v
    return out, n


def cell(v):
    """One value as the release's TSV files write it; lists join with ' | '."""
    if v is None:
        return ''
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, list):
        return ' | '.join('' if x is None else str(x) for x in v)
    return str(v)


# ---- choosing rows ------------------------------------------------------------
def word_rows(path, key):
    """The rows whose key is one of WORDS: {word: [rows in file order]}."""
    want, found = set(WORDS), {}
    for b in batches(path):
        keys = b.column(key).to_pylist()
        hits = [i for i, k in enumerate(keys) if k in want]
        if hits:
            for r in b.take(hits).to_pylist():
                found.setdefault(r[key], []).append(r)
    return found


def most_familiar(path, n):
    """The n rows with the highest familiarity_score (ties: better rank)."""
    def rank_key(r):
        score = r['familiarity_score']
        rank = r['familiarity_rank']
        return (-1 if score is None else score,
                -(rank if rank is not None else float('inf')))
    top = []
    for b in batches(path):
        top = heapq.nlargest(n, top + b.to_pylist(), key=rank_key)
    return top


def name_matches(path, cols):
    """Rows whose name column equals a word (kind 0) or contains one as a
    whole word (kind 1): a list of (kind, word, row) in file order."""
    want = {w.lower(): w for w in WORDS}
    rx = re.compile(r'\b(' + '|'.join(
        re.escape(w) for w in sorted(WORDS, key=len, reverse=True)) + r')\b',
        re.I)
    out = []
    for b in batches(path):
        names = [b.column(c).to_pylist() for c in cols]
        hits = []
        for i, vals in enumerate(zip(*names)):
            exact = [want[v.lower()] for v in vals if v and v.lower() in want]
            if exact:
                hits.append((i, 0, exact[0]))
                continue
            for v in vals:
                m = rx.search(v or '')
                if m:
                    hits.append((i, 1, want[m.group(1).lower()]))
                    break
        if hits:
            rows = b.take([i for i, _, _ in hits]).to_pylist()
            out += [(k, w, r) for (_, k, w), r in zip(hits, rows)]
    return out


def spread(matches, n):
    """Up to n matches: exact names first, then names that contain a word;
    within each kind, one row per word in turn. Returned in WORDS order."""
    seen, keyed = {}, []
    for pos, (kind, word, row) in enumerate(matches):
        nth = seen.get((kind, word), 0)
        seen[(kind, word)] = nth + 1
        keyed.append(((kind, nth, WORDS.index(word), pos), word, row))
    keyed.sort(key=lambda t: t[0])
    chosen = keyed[:n]
    chosen.sort(key=lambda t: (WORDS.index(t[1]), t[0][0], t[0][3]))
    return [row for _, _, row in chosen]


def sample(release, table, screen):
    """-> (file name, columns, rows, cells cut in those rows,
    candidate rows left out by the content screen)"""
    path = parquet_path(release, table)
    columns = pq.ParquetFile(path).schema_arrow.names
    cuts, n_out = {}, 0

    def keep(row):
        nonlocal n_out
        row, n = cut(table, row)
        if not screen.clean(row):
            n_out += 1
            return None
        cuts[id(row)] = n
        return row

    rows = []
    if table in WORD_KEYED:
        key = WORD_KEYED[table]
        found = word_rows(path, key)
        for w in WORDS:
            group = found.get(w, [])
            if table == 'topics':
                group = sorted(group, key=lambda r: (
                    r['verdict'] != 'good', -(r['quality_score'] or 0),
                    -(r['member_count'] or 0)))
            kept = [r for r in map(keep, group) if r]
            if table == 'topics':
                kept = kept[:HEADWORD_ROWS]
            rows += kept
        if table == 'vocabulary':
            have = {r['word'] for r in rows}
            extra = most_familiar(path, TOP_FAMILIAR + 100)
            extra = [r for r in extra if r['word'] not in have]
            extra = [r for r in map(keep, extra) if r][:TOP_FAMILIAR]
            rows += extra
    else:
        matches = []
        for kind, word, row in name_matches(path, NAME_KEYED[table]):
            row = keep(row)
            if row:
                matches.append((kind, word, row))
        rows = spread(matches, NAME_ROWS)
    n_cut = sum(cuts[id(r)] for r in rows)
    return os.path.basename(path), columns, rows, n_cut, n_out


def write_tsv(path, columns, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(columns)
        for r in rows:
            w.writerow([cell(r[c]) for c in columns])
    return os.path.getsize(path)


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__.split('\n\n')[1])
    release = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) == 3 else \
        os.path.dirname(os.path.abspath(__file__))
    vocab = word_rows(parquet_path(release, 'vocabulary'), 'word')
    missing = [w for w in WORDS if w not in vocab]
    if missing:
        print('not in vocabulary, dropped:', ', '.join(missing))
        WORDS[:] = [w for w in WORDS if w in vocab]
    screen = Screen(release)
    for table in ORDER:
        name, columns, rows, n_cut, n_out = sample(release, table, screen)
        size = write_tsv(os.path.join(out, table, 'sample.tsv'),
                         columns, rows)
        print(f'{name:32s} {len(rows):5d} rows {size:9,d} bytes  '
              f'{n_cut} cells cut, {n_out} candidates screened out')
        if size > MAX_BYTES:
            sys.exit(f'{table} sample is over {MAX_BYTES:,} bytes')


if __name__ == '__main__':
    main()
