# linguabase-word-golf.py — build the hole list for word golf: two words,
# one-letter steps, every step a real word, par = the shortest line
# (worked example from linguabase.org: four-letter words, par 3-7).
#
# NEEDS  the three Linguabase core tables (parquet), CC0, in the working
#        directory — download from linguabase.org/download.html:
#          vocabulary.core.parquet       word, core_rank (1 = most familiar)
#          scores_labels.core.parquet    content_rating, sensitivity
#          word_families.core.parquet    word -> relatives
#        Note: the shipped files are NOT rank-sorted; this script sorts
#        where order matters.
# RUN    python3 linguabase-word-golf.py       (requires pandas)
# OUT    pack.txt   the play list, one packed line, rank order — the game's
#                   whole validator: a guess is a word iff it appears at an
#                   offset divisible by 4
#        holes.tsv  one row per hole: start, target, par, one everyday
#                   line, the count of distinct par lines
# TUNE   the three caps below. PLAY_CAP bounds every stroke; END_CAP bounds
#        the two ends of a hole; LINE_CAP asks that some par line cross
#        only middle words this familiar. Every downstream count moves
#        with them.
# NOTE   the usage page's counts (1,120 words in play, 74,655 holes) were
#        measured against the July 2026 core release in its internal rank
#        order; the published core files place some words differently, so
#        this script measures 1,188 words in play and 85,175 holes. Same
#        pipeline, same spec; the page's six demo holes keep their pars.
import pandas as pd
from collections import defaultdict, deque

PLAY_CAP, END_CAP, LINE_CAP = 20_000, 5_000, 10_000
PAR_LO, PAR_HI = 3, 7

v = pd.read_parquet('vocabulary.core.parquet').sort_values('core_rank')
s = pd.read_parquet('scores_labels.core.parquet').set_index('word')
fam = pd.read_parquet('word_families.core.parquet').set_index('word').relatives

play = v[v.word.str.fullmatch('[a-z]{4}')             # 1 · the play list
         & v.word.map(s.content_rating).isin(['G', 'PG'])
         & (v.word.map(s.sensitivity) > 3)
         & (v.core_rank <= PLAY_CAP)]
words = list(play.word)
rank = dict(zip(play.word, play.core_rank))

pat = defaultdict(list)                               # 2 · neighbors by
for w in words:                                       #     wildcard bucket —
    for i in range(4):                                #     never pairwise
        pat[w[:i] + '_' + w[i+1:]].append(w)
nbr = defaultdict(set)
for group in pat.values():
    for w in group:
        nbr[w] |= set(group) - {w}

def flood(seed):                                      # 3 · the main network
    seen, queue = {seed}, [seed]                      #     (a hole needs a
    for u in queue:                                   #     route, so both
        for v2 in nbr[u]:                             #     ends must sit in
            if v2 not in seen:                        #     the same one)
                seen.add(v2); queue.append(v2)
    return seen
parts, left = [], {w for w in words if nbr[w]}
while left:
    part = flood(left.pop())
    parts.append(part); left -= part
main = max(parts, key=len)

def dists(a, allowed):                                # 4 · par, by breadth-
    d = {a: 0}; q = deque([a])                        #     first search
    while q:
        u = q.popleft()
        for v2 in nbr[u]:
            if v2 not in d and v2 in allowed:
                d[v2] = d[u] + 1; q.append(v2)
    return d

def a_line(a, b, allowed):                            # one shortest line,
    d = dists(b, allowed)                             # alphabetical at ties
    path, cur = [a], a
    while cur != b:
        cur = min(v2 for v2 in nbr[cur] if d.get(v2) == d[cur] - 1)
        path.append(cur)
    return path

def line_count(a, b, par, allowed):                   # distinct par lines
    d = dists(a, allowed)
    ways = {a: 1}
    for w in sorted((w for w in d if d[w] <= par), key=d.get):
        if w != a:
            ways[w] = sum(ways.get(u, 0)
                          for u in nbr[w] if d.get(u) == d[w] - 1)
    return ways.get(b, 0)

kin = lambda a, b: b in fam.get(a, []) or a in fam.get(b, [])
easy = {w for w in main if rank[w] <= LINE_CAP}
ends = sorted((w for w in main if rank[w] <= END_CAP), key=rank.get)

holes = []
for a in ends:
    da = dists(a, main)
    dr = dists(a, easy | {a})                         # 5 · the everyday test:
    for b in ends:                                    #     some par line must
        if b <= a: continue                           #     cross only middles
        par = da.get(b)                               #     inside LINE_CAP
        if par is None or not PAR_LO <= par <= PAR_HI: continue
        if kin(a, b): continue                        # related ends: a trick
        allowed = easy | {a, b}                       # question, not a hole
        if (dr.get(b) if b in easy else
                dists(b, allowed).get(a)) != par: continue
        holes.append((a, b, par,
                      ' '.join(a_line(a, b, allowed)),
                      line_count(a, b, par, main)))

with open('pack.txt', 'w') as f:                      # the packed validator
    f.write(''.join(words) + '\n')
cols = 'start target par everyday_line par_lines'.split()
pd.DataFrame(holes, columns=cols).to_csv('holes.tsv', sep='\t', index=False)
print(f'{len(words):,} words in play, {len(holes):,} holes')
