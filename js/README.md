# linguabase for JavaScript

Related words and familiarity ranks for about 100,000 English words and phrases. The data is in the package, so there is no key, no service and no network call.

```sh
npm install https://github.com/michaeldouma/linguabase/releases/download/v1.1.0/linguabase-1.1.0.tgz
```

```js
const lb = require('linguabase')

lb.related('cold', 5)         // ['snow', 'ice cold', 'frostbite', 'winter', 'cold snap']
lb.related('night sky')       // ['constellation', 'stargazing', 'looking up', ...]
lb.reverseSearch('frostbite') // the words whose lists contain it: ['cold', ...]
lb.familiarity('cold')        // its rank among all English terms; 1 is the most familiar
lb.has('rain check')          // true
```

From a terminal:

```sh
npx linguabase related mad
npx linguabase familiarity night sky
```

`search` is another name for `related`, for code written against the `moby` package.

The data is the two files in [`thesaurus`](../thesaurus/README.md): up to 30 related words for each headword, strongest first. It loads on first use, in about a third of a second, and takes about 190 MB of memory in Node. For a browser, fetch `related-words.txt` yourself and cut it down to the words you need.

The rest of Linguabase (opposites, senses, definitions, clues, 2 million terms) is in the Parquet tables; see the [main guide](../README.md).

Public domain (CC0).
