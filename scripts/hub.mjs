// Builds index.html, the project's front page, from:
//   project/studies.json   the study registry
//   project/story.json     chapters, findings and next tests
//   project/assets.json    textures and photo crops (scripts/hub-assets.py)
//   *.md, src/issues.json  notes and discrepancies
// Run with: node scripts/hub.mjs     No packages needed.
import fs from 'node:fs'
import {gzipSync} from 'node:zlib'
import {overview} from '../src/hub/overview.mjs'
import {airframe} from '../src/airframe-model.mjs'
import {spacingData} from './spacing-data.mjs'
import {colourData} from './colour-data.mjs'
import {laterData} from './later-data.mjs'
import {rearData} from './rear-data.mjs'
import {register} from './issues.mjs'
const read = p => fs.readFileSync(p, 'utf8'), json = p => JSON.parse(read(p)), hub = f => read('src/hub/' + f)
const problems = [], need = (ok, message) => { if (!ok) problems.push(message) }
const OUTCOMES = ['holds', 'partial', 'open', 'fails', 'reference', 'archived']

function csv(path) {
  const rows = [], text = read(path)
  let row = [], cell = '', quoted = false
  for (let i = 0; i < text.length; i++) {
    const c = text[i]
    if (quoted) { if (c === '"') { if (text[i + 1] === '"') { cell += c; i++ } else quoted = false } else cell += c }
    else if (c === '"') quoted = true
    else if (c === ',') { row.push(cell); cell = '' }
    else if (c === '\n') { row.push(cell.replace(/\r$/, '')); rows.push(row); row = []; cell = '' }
    else cell += c
  }
  if (cell || row.length) { row.push(cell); rows.push(row) }
  const head = rows.shift()
  return rows.map(r => Object.fromEntries(head.map((k, i) => [k, r[i]])))
}

// ---------- studies: titles and answers come from the notes unless the registry overrides them
const {themes, studies} = json('project/studies.json'), model = json('evidence/joint/model.json'), assets = json('project/assets.json')
const themeIds = new Set(themes.map(t => t.id)), seen = new Set(), siteIds = Object.keys(model.info).filter(k => model.info[k].x)
const mention = Object.fromEntries(siteIds.map(k => [k, /[A-Z]\d|Below/.test(k) ? new RegExp('(?<![\\w-])' + k + '(?![\\w-])', 'g') : null]))
const count = text => Object.fromEntries(siteIds.flatMap(k => { let t = text; if (k === 'P10') t = t.replace(/[Bb]elow P10/g, ''); if (k === 'Below P10') t = t.replace(/below P10/g, 'Below P10'); const n = mention[k] ? (t.match(mention[k]) || []).length : 0; return n ? [[k, n]] : [] }))
for (const s of studies) {
  const where = 'project/studies.json, "' + s.id + '": '
  need(/^[a-z0-9-]+$/.test(s.id || ''), where + 'id must use lowercase letters, digits and dashes')
  need(!seen.has(s.id), where + 'id is used twice'); seen.add(s.id)
  need(themeIds.has(s.theme), where + 'unknown theme "' + s.theme + '"')
  need(OUTCOMES.includes(s.outcome), where + 'outcome must be one of ' + OUTCOMES.join(', '))
  if (!fs.existsSync(s.doc || '')) { need(false, where + 'note not found: ' + s.doc); continue }
  s.md = read(s.doc)
  s.title ||= s.md.match(/^# (.*)$/m)?.[1].replace(/^(MH17|P11|9M-MRD) \| /, '')
  s.answer ||= s.md.split('\n').find(l => /^\*\*(?!\[)/.test(l))?.match(/^\*\*(.+?)\*\*/)[1] || s.md.split('\n').find(l => /^[A-Z]/.test(l))
  need(s.title && s.answer, where + 'the note needs a "# Title" and a bold opening sentence')
  for (const link of [s.viewer, ...(s.more || []).map(m => m[1])].filter(Boolean)) need(fs.existsSync(link.split('#')[0]), where + 'file not found: ' + link)
  if (s.viewer && fs.existsSync(s.viewer.split('#')[0])) s.bytes = fs.statSync(s.viewer.split('#')[0]).size
  s.sites = count(s.md)
}
const listed = new Set([...studies.map(s => s.doc), 'README.md', 'INCONSISTENCIES.md', 'EXTENDING.md', 'GUIDE.md', 'CLAUDE.md', 'AGENTS.md', 'NOTICE.md', 'CONTRIBUTING.md'])
for (const f of fs.readdirSync('.')) if (f.endsWith('.md') && !listed.has(f)) need(false, f + ' is not in project/studies.json')

// ---------- story: figures are filled from the evidence tables so the numbers cannot drift
const story = json('project/story.json')
for (const c of story.chapters) {
  const where = 'project/story.json, "' + c.id + '": '
  for (const id of c.studies || []) need(seen.has(id), where + 'unknown study "' + id + '"')
  if (c.stage?.select) need(siteIds.includes(c.stage.select), where + 'unknown opening "' + c.stage.select + '"')
  const f = c.figure
  if (!f?.csv) continue
  const table = csv(f.csv)
  const pick = (filter, column) => {
    const hit = table.filter(r => Object.entries(filter).every(([k, v]) => r[k] === v))
    need(hit.length === 1 && Number.isFinite(parseFloat(hit[0]?.[column])), where + `${f.csv} has ${hit.length} rows for ${JSON.stringify(filter)}, column "${column}"`)
    return parseFloat(hit[0]?.[column])
  }
  for (const r of f.rows) {
    r.cells = f.series ? f.series.map(s => pick({...f.where, ...s.where, ...r.where}, s.column || f.value)) : f.values.map(v => pick({...f.where, ...r.where}, v))
    if (f.type === 'dots') for (const v of r.cells) need(v * (f.scale || 1) >= f.min && v * (f.scale || 1) <= f.max, where + `"${r.label}" falls outside the axis`)
  }
}
for (const x of [...story.findings, ...story.next]) need(seen.has(x.study), 'project/story.json: unknown study "' + x.study + '"')
for (const f of story.findings) need(OUTCOMES.includes(f.outcome), 'project/story.json: unknown outcome "' + f.outcome + '"')
if (problems.length) { console.error('Nothing was written. Fix these first:\n- ' + problems.join('\n- ')); process.exit(1) }

// ---------- pack
const issues = register.issues.map(i => {
  const refs = i.refs.map(r => register.refs[r]), files = refs.map(r => r[1])
  return {...i, refs, studies: studies.filter(s => files.includes(s.doc)).map(s => s.id), sites: Object.keys(count([i.title, i.record, i.impact].join(' ')))}
})
const omit = Object.fromEntries(csv('evidence/joint/fits.csv').filter(r => r.placement === 'measured' && r.model === 'point' && r.trial.startsWith('omit ')).map(r => [r.trial.slice(5), ['aft', 'right', 'up'].map(k => +r[k])]))
const slim = r => ({p: r.p, dir: r.dir, errors: Object.fromEntries(Object.entries(r.errors).map(([k, v]) => [k, +v.toFixed(1)]))})
const results = Object.fromEntries(Object.entries(model.results).map(([p, t]) => [p, Object.fromEntries(Object.entries(t).map(([k, m]) => [k, {point: slim(m.point), parallel: slim(m.parallel)}]))]))
const {'July panel': panel, ...others} = json('evidence/assembly/mesh.json'), {texture: stripTexture, ...strip} = json('evidence/ring-strip/mesh.json')
const mesh = {...others, 'Nose-ring strip': strip, 'July panel': panel} // the panel stays last: the 3D view treats it as movable
assets.textures[strip.view] = stripTexture
const {crop, ...patch} = json('evidence/grey-skin/mesh.json')
assets.textures[patch.view] = {crop, src: 'data:image/webp;base64,' + fs.readFileSync('evidence/grey-skin/patch.webp').toString('base64')}
const roof = {patch, marks: json('evidence/grey-skin/model.json')}
const red = json('evidence/red-strip/model.json')
red.bend = json('evidence/nose-curve/model.json')
assets.textures['nose-curve'] = {crop: red.bend.crop, src:'data:image/webp;base64,' + fs.readFileSync('evidence/nose-curve/patch.webp').toString('base64')}
const redTrials = csv('evidence/red-strip/trials.csv')
red.errors = {}
for (const cut of Object.keys(red.outlines)) {
  const names = cut === '35' ? ['main', 'normal ring'] : ['colour ' + cut/100, 'ring colour ' + cut/100]
  red.errors[cut] = Object.fromEntries(['first', 'refit', 'parallel'].map(model => [model, names.map(trial => {
    const rows = redTrials.filter(r => r.trial === trial && r.model === model)
    if (rows.length !== 1 || !Number.isFinite(parseFloat(rows[0].mean_axis_miss))) throw Error('Missing angle for ' + trial + ' / ' + model)
    return Number(rows[0].mean_axis_miss)
  })]))
}
for (const m of [...Object.values(red.views), red.overview]) {
  const format = m === red.overview ? 'webp' : 'png'
  const image = fs.readFileSync('evidence/red-strip/' + m.view + '.' + format)
  assets.textures[m.view] = {crop: m.crop, src: 'data:image/' + format + ';base64,' + image.toString('base64')}
}
const cap = csv('evidence/roof-curvature/shapes.csv').find(r => r.trial === 'main')
roof.shape = ['a', 'b', 'c', 'd', 'e'].map(k => +cap[k])
roof.paths = {first: {}, refit: {}}
for (const r of csv('evidence/roof-curvature/paths.csv')) {
  if (r.trial === 'main') roof.paths[r.model][r.mark] = {depth: +r.below_mm, distance: +r.distance_to_min_m, angle: +r.elevation_deg}
}
for (const paths of Object.values(roof.paths)) for (const k in roof.marks) {
  if (!paths[k] || ![...roof.shape, ...Object.values(paths[k])].every(Number.isFinite)) throw Error('Missing roof data for ' + k)
}
const xyz = r => ['aft', 'right', 'up'].map(k => +r[k])
const near = { // the unconfirmed point fitted to the small marks: as first published, then from good views only
  first: xyz(csv('evidence/small-marks/models.csv').find(r => r.data === 'direction' && r.model === 'point')),
  refit: xyz(csv('evidence/steep-view/refits.csv').find(r => r.readings === 'All six' && r.limit === '35'))
}
for (const m of Object.values(mesh)) m.vertices = m.vertices.map(v => v.map((x, i) => +x.toFixed(i < 3 ? 4 : 1)))
const fits = json('evidence/airframe/fits.json')
const corner = json('evidence/paint-corner/model.json')
for (const [id, view] of Object.entries(corner.views)) {
  view.src = 'data:image/webp;base64,' + fs.readFileSync('evidence/paint-corner/' + id + '.webp').toString('base64')
}
corner.raw = 'data:image/jpeg;base64,' + fs.readFileSync('evidence/paint-corner/D302.jpg').toString('base64')
const rim = json('evidence/rim-check/viewer.json')
for (const [id,f] of Object.entries(rim.frames)) {
  const native = rim.main.includes(id)
  const file = native ? 'evidence/cockpit/'+id+'.png' : 'evidence/rim-check/'+id+'.jpg'
  f.src = 'data:image/'+(native ? 'png' : 'jpeg')+';base64,' + fs.readFileSync(file).toString('base64')
}
const perspective = json('evidence/perspective-check/envelopes.json')
const centresRoot = 'evidence/centre-check/'
const centres = {
  tiles: json('project/centres.json'),
  windows: csv('reproduction/rim/windows.csv'),
  ovals: csv(centresRoot+'ellipses.csv'),
  summary: csv(centresRoot+'comparisons.csv'),
  pairs: ['evidence/perspective-check/',centresRoot+'oval/perspective/',centresRoot+'midpoint/perspective/']
    .map(root => csv(root+'pairs.csv'))
}
for(const [i,t] of centres.tiles.entries()){
  const w=centres.windows[i], e=centres.ovals[i]
  need(w.tile===t.tile && e.tile===t.tile && w.rgb_sha256===t.rgb_sha256 && +w.side===t.side,
    'Reading key, crop or estimate mismatch for '+t.tile)
}
const axisRoot = 'evidence/axis-check/'
const axis = Object.fromEntries(['tests','components','selection','tracings'].map(name =>
  [name === 'tests' ? 'cases' : name, csv(axisRoot + name + '.csv')]))
const masks = json(axisRoot + 'masks.json')
if (masks.length !== axis.components.length) throw Error('Missing axis masks')
for (const [i,r] of axis.components.entries()) r.mask = masks[i]
for (const r of axis.cases)
  r.src = 'data:image/jpeg;base64,' + fs.readFileSync(axisRoot + 'pairs/' + r.test + '.jpg').toString('base64')
const layers = json('evidence/layer-check/viewer.json')
layers.outlines = json('evidence/layer-check/outlines.json')
layers.test = csv('evidence/layer-check/trace-test.csv')
for (const [id,f] of Object.entries(layers.frames))
  f.src = 'data:image/jpeg;base64,' + fs.readFileSync('evidence/layer-check/' + id + '.jpg').toString('base64')
const widths = {
  order: csv('evidence/width-check/panel-sites.csv').sort((a,b) => a.max_mm - b.max_mm).map(r => r.site),
  scales: Object.fromEntries(csv('evidence/width-check/thresholds.csv').map(r => [r.scale, +r.metres_per_unit])),
  traces: csv('evidence/width-check/alternative-planes.csv')
}
for (const id of widths.order) need(model.info[id]?.x, 'Width study has an unplaced site ' + id)
const field = json('evidence/field-check/viewer.json')
field.photos = Object.fromEntries(['B','C','J'].map(id => [id,
  'data:image/png;base64,' + fs.readFileSync('evidence/field-check/' + id + '.png').toString('base64')]))
const shift = json('evidence/ring-shift/model.json')
for (const [id, photo] of Object.entries(shift.photos)) {
  photo.src = 'data:image/png;base64,' + fs.readFileSync('evidence/ring-shift/' + id + '.png').toString('base64')
}
shift.depth = {}
for (const r of csv('evidence/ring-shift/depth.csv')) {
  const camera = shift.depth[r.focal_px] ??= {rms:+r.pose_rms_px}
  camera[r.view] ??= {}
  camera[r.view][r.mark] = [+r.x,+r.y]
  if (r.mark==='outer') camera.breakMiss = +r.closest_miss302_px
}
const tilt = json('evidence/strip-tilt/model.json')
for (const [id, photo] of Object.entries(tilt.photos)) {
  photo.src = 'data:image/png;base64,' + fs.readFileSync('evidence/strip-tilt/' + id + '.png').toString('base64')
}
tilt.triples = {}
for (const r of csv('evidence/strip-tilt/triples.csv')) {
  tilt.triples[r.mark] ??= {}
  tilt.triples[r.mark][r.plane] = [+r.x88,+r.y88]
}
const catalogue = {albums:csv('reproduction/photos.csv'),sources:json('reproduction/sources.json'),tasks:json('project/replications.json')}
const records = new Set([...Object.keys(catalogue.sources),...catalogue.albums.map(p=>p.id)])
if (records.size!==catalogue.albums.length+Object.keys(catalogue.sources).length)
  throw Error('Duplicate ID in the source catalogue')
for(const task of catalogue.tasks) {
  if(!task.sources.every(id=>records.has(id)) || !seen.has(task.note) ||
      !story.chapters.some(c=>c.id===task.note) || !fs.existsSync(task.table)) throw Error('Check study links for '+task.task)
}
const data = {
  later: laterData(csv,json), spacing: spacingData(csv,json), colour: colourData(csv,json), rear: rearData(csv,json), catalogue, themes, studies, story, issues, rim, perspective, centres, axis, layers, widths, field, corner, tilt, shift, guide: read('EXTENDING.md').replace(/^# .*\n/, ''),
  sites: Object.fromEntries(Object.entries(model.info).map(([k, {x, region, axes, n, status, record}]) => [k, {x, region, axes, n, status, record}])),
  poses: model.poses, results, scenarios: model.scenarios, omit, mesh, near, roof, red, ...assets,
  frame: json('src/airframe.json'), registration: {N13: {registrationXZ: fits.N13.registrationXZ}, Z03: {registrationXZ: fits.Z03.registrationXZ}}
}
const packed = gzipSync(JSON.stringify(data), {level: 9}).toString('base64')
const fonts = [['Lato', 400, 'normal', 'lato-regular'], ['Lato', 700, 'normal', 'lato-bold'], ['Lato', 400, 'italic', 'lato-italic'], ['LM Sans Demi', 400, 'normal', 'lm-sans-demicond']]
  .map(([n, w, s, f]) => `@font-face{font-family:"${n}";font-weight:${w};font-style:${s};font-display:swap;src:url(data:font/woff2;base64,${fs.readFileSync('project/fonts/' + f + '.woff2').toString('base64')}) format("woff2")}`).join('\n')
const reader = name => read('src/reader/'+name)
const exercise = 'const tiles='+JSON.stringify(json('project/centres.json'))+'\n'+reader('records.js')+reader('reader.js')
const readingPage = reader('index.html')
  .replace('/*CSS*/',()=>reader('reader.css').replace('/*FONTS*/',()=>fonts))
  .replace('/*JS*/',()=>exercise.replaceAll('</script','<\\/script'))
fs.writeFileSync('read-centres.html',readingPage)
const overviewPage=`<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>What happened at the cockpit? | MH17</title>
<style>${fonts}body{margin:0;background:#eef0f1}${hub('overview.css')}</style>
</head><body>${overview(data,'index.html')}</body></html>`
fs.writeFileSync('overview.html',overviewPage)
const js = [overview.toString(), `const PACKED=${JSON.stringify(packed)}`, airframe.toString(), hub('markdown.js').replace(/\nif \(typeof module[^]*$/, ''), hub('webgl-stage.js'), hub('canvas-stage.js'), hub('stage.js'), hub('tilt.js'), hub('ring-shift.js'), hub('field-check.js'), hub('width-check.js'), hub('layers.js'), hub('axis-check.js'), hub('rim-check.js'), hub('perspective.js'), reader('records.js'), hub('centres.js'), hub('rear.js'), hub('later.js'), hub('shared.js'), hub('colour.js'), hub('spacing.js'), hub('reproduce.js'), hub('hub.js')].join('\n')
const attr = s => s.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;')
const html = hub('index.html')
  .replace('/*QUESTION*/', () => attr(story.chapters[0].title))
  .replaceAll('/*MISSION*/', () => attr(story.mission))
  .replaceAll('/*REPO*/', () => attr(story.repository))
  .replace('/*OPENING*/', () => fs.readFileSync('project/preview.png').toString('base64'))
  .replace('/*CSS*/', () => hub('hub.css').replace('/*FONTS*/', () => fonts)+'\n'+hub('overview.css'))
  .replace('/*JS*/', () => js.replaceAll('</script', '<\\/script'))
fs.writeFileSync('index.html', html)
console.log(`index.html ${(html.length / 1e6).toFixed(1)} MB: ${story.chapters.length} chapters, ${studies.length} studies, ${siteIds.length} placed openings, ${issues.length} discrepancies`)
