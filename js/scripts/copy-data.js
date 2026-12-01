// Copies the two data files from ../thesaurus into ./data before the package is packed.
const fs = require('fs')
const path = require('path')
const from = path.join(__dirname, '..', '..', 'thesaurus')
const to = path.join(__dirname, '..', 'data')
fs.mkdirSync(to, { recursive: true })
for (const name of ['related-words.txt', 'familiarity.txt']) {
  fs.copyFileSync(path.join(from, name), path.join(to, name))
}
