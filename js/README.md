# linguabase for JavaScript

A thesaurus of about 100,000 English words and phrases, inside the package. There is no key, no service and no network call.

```sh
npm install https://github.com/michaeldouma/linguabase/releases/download/v1.1.0/linguabase-1.1.0.tgz
```

```js
const lb = require('linguabase')

lb.related('cold', 5)         // ['snow', 'ice cold', 'frostbite', 'winter', 'cold snap']
lb.related('night sky')       // ['constellation', 'stargazing', 'looking up', ...]  up to 30
lb.reverseSearch('frostbite') // the words whose lists contain it: ['cold', ...]
lb.rank('cold')               // 517: its familiarity rank among all English terms; 1 is the most familiar
lb.has('rain check')          // true
```

After installing, from a terminal:

```sh
./node_modules/.bin/linguabase related mad
./node_modules/.bin/linguabase rank night sky
```

`search` is another name for `related`, for code written against the `moby` package.

The package is 13 MB to download. The data loads on first use, in about a third of a second, and takes about 190 MB of memory in Node. For a browser, fetch [`related-words.txt`](../thesaurus/README.md) yourself and cut it down to the words you need.

## More words, longer lists

Two larger files are attached to the [release](https://github.com/michaeldouma/linguabase/releases/tag/v1.1.0). Download one and load it:

```js
lb.load('related-words-400k.txt.gz')  // 397,130 words and phrases, up to 30 related words each (47 MB)
lb.load('related-words-deep.txt.gz')  // the 100,000, up to 100 related words each (29 MB)
```

## The full tables

Opposites, senses, definitions, clues and all 2 million terms are in the Linguabase tables, as Parquet and TSV, on Hugging Face, Zenodo and Kaggle. See the [main guide](../README.md).

Data: Linguabase 1.1, public domain (CC0).
