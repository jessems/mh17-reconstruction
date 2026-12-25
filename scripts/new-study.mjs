// node scripts/new-study.mjs <id> <theme> "Question the study asks"
import fs from 'node:fs'
const [id, theme, title] = process.argv.slice(2), file = 'project/studies.json'
const text = fs.readFileSync(file, 'utf8'), {themes, studies} = JSON.parse(text)
const stop = m => { console.error(m); process.exit(1) }
if (!id || !theme || !title) stop('Usage: node scripts/new-study.mjs <id> <theme> "Question"\nThemes: ' + themes.map(t => t.id).join(', '))
if (!/^[a-z0-9-]+$/.test(id)) stop('The id must use lowercase letters, digits and dashes.')
if (studies.some(s => s.id === id)) stop('A study called "' + id + '" already exists.')
if (!themes.some(t => t.id === theme)) stop('Unknown theme. Use one of: ' + themes.map(t => t.id).join(', '))
const doc = id.toUpperCase() + '.md'
if (fs.existsSync(doc)) stop(doc + ' already exists.')
// Insert as a line of text so the rest of the registry keeps its formatting.
const entry = '  ' + JSON.stringify({id, doc, theme, outcome: 'open'}).replace(/":"/g, '": "').replace(/","/g, '", "')
const next = text.replace(/\n \]\n\}\s*$/, ',\n' + entry + '\n ]\n}\n')
if (JSON.parse(next).studies.length !== studies.length + 1) stop('Could not add the entry to ' + file + '.')
fs.writeFileSync(doc, `# MH17 | ${title}

**Not answered yet.** Replace this sentence with the result in plain words.

## What was measured

Name the photographs, the marks and how they were read.

## The test

Say which photograph was left out, the error on it, and which control should fail.

| Case | Error |
|---|---:|

## What this does not show

List the other explanations that remain possible.
`)
fs.writeFileSync(file, next)
console.log(`Created ${doc} and added "${id}" to ${file}. Run: node scripts/hub.mjs`)
