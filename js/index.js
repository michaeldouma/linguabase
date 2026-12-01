'use strict'
// Related words and familiarity ranks for 100,000 English words and phrases,
// from Linguabase 1.1 (public domain). The data loads on first use.
const fs = require('fs')
const path = require('path')

let lists = null // word -> array of related words, strongest first
let ranks = null // word -> familiarity rank (1 is the most familiar)
let reverse = null // word -> headwords whose lists contain it

function dataFile (name) {
  const packed = path.join(__dirname, 'data', name)
  if (fs.existsSync(packed)) return packed
  return path.join(__dirname, '..', 'thesaurus', name) // a checkout of the repository
}

// Reads a thesaurus file: a headword, then its related words, commas between; .txt or .txt.gz.
function read (file) {
  const raw = fs.readFileSync(file)
  return (file.endsWith('.gz') ? require('zlib').gunzipSync(raw) : raw).toString('utf8')
}

// Use another thesaurus file for related(). Larger cuts are attached to the releases at
// github.com/michaeldouma/linguabase. Call with no argument to go back to the one in the package.
// Returns the number of headwords.
function use (file) {
  lists = null
  reverse = null
  load(file)
  return lists.size
}

function load (file) {
  if (lists) return
  lists = new Map()
  const text = read(file || dataFile('related-words.txt'))
  let start = 0
  while (start < text.length) {
    let end = text.indexOf('\n', start)
    if (end === -1) end = text.length
    if (end > start) {
      const parts = text.slice(start, end).split(',')
      lists.set(parts[0], parts.slice(1))
    }
    start = end + 1
  }
}

function loadRanks () {
  if (ranks) return
  ranks = new Map()
  for (const line of fs.readFileSync(dataFile('familiarity.txt'), 'utf8').split('\n')) {
    const tab = line.indexOf('\t')
    if (tab > 0) ranks.set(line.slice(0, tab), Number(line.slice(tab + 1)))
  }
}

function find (map, word) {
  if (typeof word !== 'string') return undefined
  if (map.has(word)) return map.get(word)
  const lower = word.toLowerCase()
  return lower !== word ? map.get(lower) : undefined
}

// Related words and phrases for a word, strongest first. An empty array if the word is not in the list.
function related (word, n) {
  load()
  const found = find(lists, word) || []
  return n ? found.slice(0, n) : found.slice()
}

// The words whose lists contain this word.
function reverseSearch (word) {
  load()
  if (!reverse) {
    reverse = new Map()
    for (const [head, items] of lists) {
      for (const item of items) {
        const hit = reverse.get(item)
        if (hit) hit.push(head)
        else reverse.set(item, [head])
      }
    }
  }
  return (find(reverse, word) || []).slice()
}

// Familiarity rank among all English terms: 1 is the most familiar. Null if the word is not in the list.
function familiarity (word) {
  loadRanks()
  const rank = find(ranks, word)
  return rank === undefined ? null : rank
}

function has (word) {
  load()
  return find(lists, word) !== undefined
}

// Every headword, in alphabetical order.
function words () {
  load()
  return Array.from(lists.keys())
}

module.exports = { related, search: related, reverseSearch, rank: familiarity, familiarity, has, words, load: use }
