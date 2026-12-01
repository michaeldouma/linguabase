'use strict'
const assert = require('assert')
const lb = require('./index.js')

const cold = lb.related('cold')
assert.strictEqual(cold.length, 30)
assert.deepStrictEqual(cold.slice(0, 3), ['snow', 'ice cold', 'frostbite'])
assert.deepStrictEqual(lb.related('cold', 2), ['snow', 'ice cold'])
assert.deepStrictEqual(lb.search('cold'), cold)
assert.deepStrictEqual(lb.related('Cold'), cold) // falls back to lowercase
assert.deepStrictEqual(lb.related('zzzznotaword'), [])
assert.ok(lb.related('night sky').includes('stargazing'))
assert.ok(lb.reverseSearch('frostbite').includes('cold'))
assert.strictEqual(lb.familiarity('the'), 1)
assert.strictEqual(lb.familiarity('night sky'), 5648)
assert.strictEqual(lb.familiarity('zzzznotaword'), null)
assert.ok(lb.has('crane') && !lb.has('zzzznotaword'))
assert.ok(lb.words().length > 99000)
cold.push('x') // callers get their own copy
assert.strictEqual(lb.related('cold').length, 30)
console.log('ok')
