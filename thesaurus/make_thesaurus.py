#!/usr/bin/env python3
"""Write the one-file thesaurus cuts of Linguabase.

Usage:  python3 make_thesaurus.py RELEASE_FOLDER [OUTPUT_FOLDER]

RELEASE_FOLDER is a Linguabase release: the folder that holds vocabulary/,
associations/ and scores_labels/. Needs duckdb.

Files written (a headword, then its related words, commas between; one line
per headword, in alphabetical order):

  related-words.txt          core words among the 100,000 most familiar terms, up to 30 related words each
  familiarity.txt            the same headwords with their familiarity rank (word, tab, rank), most familiar first
  related-words-400k.txt.gz  every core word, up to 30 related words each
  related-words-deep.txt.gz  the headwords of related-words.txt, up to 100 related words each

Left out everywhere: words rated R or X in scores_labels, items that contain
a comma, and headwords left with fewer than 5 related words.
"""
import gzip
import os
import sys

import duckdb


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    release = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
    con = duckdb.connect()
    blocked = {w for (w,) in con.execute(
        f"select word from '{release}/scores_labels/scores_labels.full.parquet' where content_rating in ('X', 'R')").fetchall()}
    rows = con.execute(f"""
        select a.word, v.familiarity_rank, a.associates
        from '{release}/associations/associations.core.parquet' a
        join '{release}/vocabulary/vocabulary.core.parquet' v using (word)
        where v.familiarity_rank is not null""").fetchall()

    def cut(top_rank, per_word):
        lines = []
        for word, rank, associates in rows:
            if rank > top_rank or word in blocked or "," in word:
                continue
            keep = []
            for item in associates:
                if "," in item or item in blocked or item == word:
                    continue
                keep.append(item)
                if len(keep) == per_word:
                    break
            if len(keep) >= 5:
                lines.append((word, rank, keep))
        lines.sort(key=lambda t: (t[0].lower(), t[0]))
        return lines

    def write(name, lines):
        path = os.path.join(out, name)
        opener = gzip.open if name.endswith(".gz") else open
        with opener(path, "wt", encoding="utf-8", newline="\n") as f:
            for word, _, keep in lines:
                f.write(word + "," + ",".join(keep) + "\n")
        items = sum(len(k) for _, _, k in lines)
        print(f"{name}: {len(lines):,} headwords, {items:,} related words, {os.path.getsize(path) / 1e6:.1f} MB")

    base = cut(100_000, 30)
    write("related-words.txt", base)
    with open(os.path.join(out, "familiarity.txt"), "w", encoding="utf-8", newline="\n") as f:
        for word, rank, _ in sorted(base, key=lambda t: t[1]):
            f.write(f"{word}\t{rank}\n")
    write("related-words-400k.txt.gz", cut(10**9, 30))
    write("related-words-deep.txt.gz", cut(100_000, 100))


if __name__ == "__main__":
    main()
