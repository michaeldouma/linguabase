# linguabase-make-wordlist.py — cut the Linguabase vocabulary down to the
# wordlist a product ships: four filters, one audience cap, one file.
# (worked example from linguabase.org: usage-3-wordlist.html)
#
# NEEDS  the three Linguabase core tables (parquet), CC0, in the working
#        directory — download from linguabase.org/download.html:
#          vocabulary.core.parquet      word, core_rank (1 = most familiar)
#          scores_labels.core.parquet   content_rating, sensitivity
#          word_families.core.parquet   word -> relatives
#        and, only if TOPIC is set, the pool table:
#          categories.full.parquet      category -> member words
#        Note: the shipped files are NOT rank-sorted; this script sorts.
# RUN    python3 linguabase-make-wordlist.py         (requires pandas)
# OUT    wordlist.txt   one word per line, most familiar first
# TUNE   the constants below. At AUDIENCE_CAP = 50,000 with no topic this
#        yields 18,627 words (measured); TOPIC = 'vegetables' keeps the 70
#        on-topic survivors. Every count moves with the dials.
import pandas as pd

AUDIENCE_CAP    = 50_000        # the deepest rank the list admits
RATINGS         = ('G', 'PG')   # content ratings allowed on the list
MIN_SENSITIVITY = 4             # keep 4-5 (5 = safest end of the 1-5 scale)
INFLECTIONS     = ('s', 'es', 'd', 'ed', 'ing')   # the repeat-inflection endings
TOPIC           = None          # e.g. 'vegetables' -> intersect with that pool
BASE_ROWS       = 200_000       # working depth; deeper than any cap above

v   = pd.read_parquet('vocabulary.core.parquet')
s   = pd.read_parquet('scores_labels.core.parquet').set_index('word')
fam = pd.read_parquet('word_families.core.parquet').set_index('word').relatives

words = v.sort_values('core_rank').head(BASE_ROWS)       # 1 · sort, take the top
words = words[~words.is_mwe                              # 2 · clean single words:
              & words.word.str.fullmatch('[a-z]+')]      #     a-z only, no spaces
words = words[words.word.map(s.content_rating)           # 3 · content rating
                   .isin(RATINGS)]                       #     (no scores row: drops)
words = words[words.word.map(s.sensitivity)              # 4 · sensitivity filter
                   >= MIN_SENSITIVITY]
rank = dict(zip(v.word, v.core_rank))                    # 5 · repeat inflections:
infl = lambda w: any(w == b + e                          #     DOGS drops (DOG ranks
                     and rank.get(b, 9e9) < rank[w]      #     better); POTATOES stays
                     for b in fam.get(w, [])             #     (it outranks POTATO) —
                     for e in INFLECTIONS)               #     the rule reads rank
words = words[[not infl(w) for w in words.word]]
words = words[words.core_rank <= AUDIENCE_CAP]           # 6 · the audience cap

if TOPIC:                                                # optional on-topic filter;
    cats = (pd.read_parquet('categories.full.parquet')   # members are one comma-
              .set_index('category'))                    # joined string per row
    pool = {m.strip() for m in str(cats.at[TOPIC, 'members']).split(',')}
    words = words[words.word.isin(pool)]

words.word.to_csv('wordlist.txt', index=False, header=False)
print(f'{len(words):,} words -> wordlist.txt')
