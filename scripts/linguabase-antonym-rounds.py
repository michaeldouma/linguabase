#!/usr/bin/env python3
# linguabase-antonym-rounds.py -- build four-option opposites-quiz rounds
# from the Linguabase antonyms + vocabulary tables (public domain, CC0).
#
# Needs the two core files beside it, from linguabase.org/download.html:
#   antonyms.core.parquet      (word, axis, opposites as "term:rating" tokens)
#   vocabulary.core.parquet    (word, core_rank; 1 = most familiar of 400,000)
# Writes rounds.tsv (one row per round) and rounds.json (the runtime pack).
#
# The rules: a round quizzes ONE axis. The quiz axis is the word's axis with
# the top-rated opposite (tie -> the axis with more opposites rated 6+). The
# answer is that axis's best opposite that is rated 6+, a single word, and
# familiar (rank <= CAP). Each OTHER axis offers its best option rated 5+
# (single, familiar); an option is rejected when it also appears on the quiz
# axis -- there it would be a second right answer -- or repeats an option
# already taken. Three clean wrong options, or the word is thrown back.
#
# Against the June 2026 release at CAP = 20,000 this ships 7,194 rounds.

import json
import pandas as pd

CAP     = 20_000   # familiarity cap, both sides -- the dial worth turning
ANS_MIN = 6        # the answer must be rated 6+
OPT_MIN = 5        # a wrong option must be rated 5+
N_WRONG = 3        # clean wrong options required to ship

voc  = pd.read_parquet('vocabulary.core.parquet')
rank = dict(zip(voc.word, voc.core_rank))

# Group the antonym rows per word, keeping file order -- with free-text axis
# labels, ties fall back to the order the table ships in.
ant = pd.read_parquet('antonyms.core.parquet')
axes_of = {}
for w, ax, ops in zip(ant.word, ant.axis, ant.opposites):
    if rank.get(w, CAP + 1) > CAP:               # the target must be familiar
        continue
    parsed = []
    for tok in (ops if ops is not None else []):
        term, _, r = tok.rpartition(':')         # split on the LAST colon
        if term:
            parsed.append((term, int(r)))
    if parsed:
        axes_of.setdefault(w, []).append((ax, parsed))

def build(word):
    """One word -> a round dict, or None (thrown back)."""
    axes = axes_of.get(word)
    if not axes:
        return None                              # no antonym rows at all
    def axis_key(i):                             # 1 - pick the quiz axis
        ops = axes[i][1]
        return (-max(r for _, r in ops),
                -sum(1 for _, r in ops if r >= ANS_MIN), i)
    order = sorted(range(len(axes)), key=axis_key)
    quiz_axis, quiz_ops = axes[order[0]]
    on_quiz_axis = {t for t, _ in quiz_ops}
    answer = None                                # 2 - pick the answer
    for t, r in sorted(quiz_ops, key=lambda x: -x[1]):
        if r >= ANS_MIN and ' ' not in t \
           and rank.get(t, CAP + 1) <= CAP and t != word:
            answer = (t, r)
            break
    if not answer:
        return None                              # nothing strong and familiar
    wrong = []                                   # 3 - fill the wrong options
    used = {answer[0], word}
    for i in order[1:]:                          # each other axis offers one
        ax, ops = axes[i]
        for t, r in sorted(ops, key=lambda x: -x[1]):
            if r < OPT_MIN:
                break
            if ' ' in t or rank.get(t, CAP + 1) > CAP:
                continue
            if t in on_quiz_axis or t in used:   # a second right answer / dup
                continue
            wrong.append((t, ax, r))
            used.add(t)
            break
        if len(wrong) == N_WRONG:
            break
    if len(wrong) < N_WRONG:
        return None                              # thrown back
    return {'w': word, 'axis': quiz_axis, 'ans': answer[0], 'ar': answer[1],
            'wrong': [[t, ax, r] for t, ax, r in wrong]}

rounds = []
for w in sorted(axes_of, key=rank.get):          # most familiar targets first
    r = build(w)
    if r:
        rounds.append(r)

rows = [(i + 1, r['w'], rank[r['w']], r['axis'], r['ans'], r['ar'],
         '|'.join(t for t, _, _ in r['wrong']),
         '|'.join(a for _, a, _ in r['wrong']),
         '|'.join(str(x) for _, _, x in r['wrong']))
        for i, r in enumerate(rounds)]
cols = ('round_no word word_rank quiz_axis answer answer_rating '
        'wrong_options wrong_axes wrong_ratings').split()
pd.DataFrame(rows, columns=cols).to_csv('rounds.tsv', sep='\t', index=False)
json.dump(rounds, open('rounds.json', 'w'), separators=(',', ':'),
          ensure_ascii=False)
print(f'{len(rounds):,} rounds')
