# Related words in one file

`related-words.txt` has about 100,000 of the most familiar English words and phrases, each followed by up to 30 related words, strongest first. One line per word, with commas between the items:

```
cold,snow,ice cold,frostbite,winter,cold snap,chill,shiver,ice,frigid,cold front,hypothermia,distant,...
```

It has 99,555 lines and 2,984,902 related words, in 32 MB. 57,933 of the headwords are phrases, such as "night sky" and "rain check". The layout is that of the Moby thesaurus file, so a program that reads one can read the other.

`familiarity.txt` gives each headword's familiarity rank: the word, a tab, the rank. 1 is the most familiar, and the file is in that order.

Two larger cuts in the same layout are attached to the [release](https://github.com/michaeldouma/linguabase/releases/tag/v1.1.0):

| File | Headwords | Related words each | Size |
|---|--:|--:|--:|
| `related-words.txt` | 99,555 | up to 30 | 32 MB |
| `related-words-400k.txt.gz` | 397,130 | up to 30 | 47 MB |
| `related-words-deep.txt.gz` | 99,555 | up to 100 | 29 MB |

All are cut from Linguabase 1.1 by `make_thesaurus.py`. The headwords of the first are the core words among the 100,000 most familiar terms; the second has every core word. The related words come from each word's list in [`associations`](../associations/README.md). Words rated R or X in [`scores_labels`](../scores_labels/README.md) are left out, as headwords and as related words. The full tables have everything.

Public domain (CC0).
