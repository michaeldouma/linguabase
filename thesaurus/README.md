# Related words in one file

`related-words.txt` has about 100,000 of the most familiar English words and phrases, each followed by up to 30 related words, strongest first. One line per word, with commas between the items:

```
cold,snow,ice cold,frostbite,winter,cold snap,chill,shiver,ice,frigid,cold front,hypothermia,distant,...
```

It has 99,555 lines and 2,984,902 related words, in 32 MB. 57,933 of the headwords are phrases, such as "night sky" and "rain check". The layout is that of the Moby thesaurus file, so a program that reads one can read the other.

`familiarity.txt` gives each headword's familiarity rank: the word, a tab, the rank. 1 is the most familiar, and the file is in that order.

Both files are cut from Linguabase 1.1. The headwords are the core words among the 100,000 most familiar terms, and the related words are the first 30 in each word's list in [`associations`](../associations/README.md). Words rated R or X in [`scores_labels`](../scores_labels/README.md) are left out, as headwords and as related words. The full tables have everything.

Public domain (CC0).
