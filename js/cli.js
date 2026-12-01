#!/usr/bin/env node
'use strict'
const lb = require('./index.js')
const args = process.argv.slice(2)
const usage = 'usage: linguabase related WORD   related words, strongest first\n       linguabase rank WORD      familiarity rank among all English terms (1 is the most familiar)'
if (!args.length || args[0] === '-h' || args[0] === '--help') {
  console.log(usage)
  process.exit(args.length ? 0 : 2)
}
if ((args[0] === 'rank' || args[0] === 'familiarity') && args.length > 1) {
  const rank = lb.familiarity(args.slice(1).join(' '))
  console.log(rank === null ? 'not found' : String(rank))
} else {
  const word = (args[0] === 'related' && args.length > 1 ? args.slice(1) : args).join(' ')
  console.log(lb.related(word).join(', '))
}
