"""Command line:  linguabase related cold   |   linguabase opposites cold   |   linguabase define elephant"""
import sys

import linguabase as lb

USAGE = """usage: linguabase COMMAND WORD

commands:
  related      related words, strongest first (from the package; nothing is downloaded)
  rank         familiarity rank, 1 is the most familiar (from the package)
  opposites    opposites by axis
  senses       the word's senses, with related words for each
  family       words that share its root
  define       a one-paragraph definition
  clues        clues by style
  familiarity  score and rank, for any of the 2 million terms

All but the first two fetch a table from Hugging Face the first time.
"""


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 2 or argv[0] in ("-h", "--help"):
        print(USAGE, end="")
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    command, word = argv[0], " ".join(argv[1:])
    if command == "related":
        print(", ".join(lb.related(word)))
    elif command == "rank":
        r = lb.rank(word)
        print("not found" if r is None else r)
    elif command == "opposites":
        for axis, pairs in lb.opposites(word).items():
            print(f"{axis}: " + ", ".join(term for term, _ in pairs))
    elif command == "senses":
        by_sense = lb.related_by_sense(word)
        for sense in lb.senses(word) or by_sense:
            print(f"{sense}: " + ", ".join(by_sense.get(sense, [])[:12]))
    elif command == "family":
        print(", ".join(lb.family(word)))
    elif command == "define":
        print(lb.definition(word) or "")
    elif command == "clues":
        for style, clue in lb.clues(word).items():
            print(f"{style}: {clue}")
    elif command == "familiarity":
        f = lb.familiarity(word)
        print("not found" if f is None else f"score {f['score']:.4f}, rank {f['rank']:,}" if f["rank"] else "no score")
    else:
        print(USAGE, end="")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
