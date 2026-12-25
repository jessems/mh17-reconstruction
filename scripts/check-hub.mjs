// Checks the built project page. The link checks need only Node.js.
// With playwright-core installed and CHROME set to a browser, it also opens every page.
import fs from 'node:fs'
import {checkStage} from './stage-test.mjs'
import {checkLater,checkLaterUI,checkOverview,checkShared,checkSharedUI} from './check-later.mjs'
import {checkSpacing,checkSpacingUI} from './check-spacing.mjs'
import {checkColour,checkColourUI} from './check-colour.mjs'
import {checkRear,checkRearUI} from './check-rear.mjs'
import path from 'node:path'
import assert from 'node:assert/strict'
import {gunzipSync} from 'node:zlib'
import {createRequire} from 'node:module'
const html = fs.readFileSync('index.html', 'utf8')
const D = JSON.parse(gunzipSync(Buffer.from(html.match(/const PACKED="([^"]+)"/)[1], 'base64')))
const registry = JSON.parse(fs.readFileSync('project/studies.json', 'utf8')).studies
const story = JSON.parse(fs.readFileSync('project/story.json', 'utf8'))
assert.equal(D.story.mission, story.mission)
assert.equal(D.story.repository, story.repository)
assert.match(story.mission, /open-source, reproducible, independently verifiable investigation/)
assert(html.slice(0,html.indexOf('<script>')).includes(story.mission), 'Missing mission before the 3D viewer loads')
const opening = D.story.chapters[0]
assert.equal(opening.id, 'question')
assert.deepEqual(opening.stage, story.chapters[0].stage)
assert.equal(opening.stage.view, 'mapped')
assert.equal(opening.stage.marks, 'all')
assert(opening.stage.parts && opening.stage.fits && opening.stage.rays)
const mapped = Object.keys(D.sites).filter(k => D.sites[k].x)
assert.deepEqual(mapped.filter(k => D.sites[k].axes).sort(), [...D.scenarios[opening.stage.trial]].sort())
const preview = fs.readFileSync('project/preview.png').toString('base64')
assert(html.slice(0,html.indexOf('<script>')).includes('data:image/png;base64,'+preview), 'Opening preview missing or out of date')
assert.equal(D.studies.length, registry.length, 'index.html is out of date. Run node scripts/hub.mjs')
for (const s of D.studies) assert.equal(s.md, fs.readFileSync(s.doc, 'utf8'), s.doc + ' changed since the last build. Run node scripts/hub.mjs')

// Every local link in every note must point at a file that exists.
const broken = []
for (const doc of [...D.studies.map(s => s.doc), 'README.md', 'GUIDE.md', 'EXTENDING.md', 'INCONSISTENCIES.md', 'NOTICE.md', 'CONTRIBUTING.md'])
  for (const [, href] of fs.readFileSync(doc, 'utf8').replace(/```[^]*?```/g, '').matchAll(/\]\(((?:[^()\s]|\([^()]*\))+)\)/g))
    if (!/^(https?:|mailto:|#)/.test(href) &&
        (path.isAbsolute(href) || /^file:|^[a-z]:[\\/]/i.test(href) ||
         !fs.existsSync(decodeURI(href.split('#')[0])))) broken.push(doc + ' -> ' + href)
const allowed = broken.filter(b => !/EXTENDING\.md -> EDGE-DIRECTION\.md/.test(b))
assert.deepEqual(allowed, [], 'Broken links')
// The per-opening scores must average to the published table.
const table = fs.readFileSync('evidence/panel-scale/scores.csv', 'utf8').split('\n').map(l => l.split(','))
for (const [family, value] of table.filter(r => r[1] === 'point').map(r => [r[0], +r[2]])) {
  const v = Object.values(D.scores).map(q => q[family])
  assert(Math.abs(v.reduce((a, b) => a + b) / v.length - value) < 1e-4, family)
}
// Check the visible lines against the published angle errors and signed side test.
const roof = D.story.chapters.find(c => c.id === 'grey-skin')
const gouges = Object.values(D.roof.marks)
const dot = (a, b) => a.reduce((sum, x, i) => sum + x * b[i], 0)
assert.equal(gouges.length, 7)
assert(D.textures[D.roof.patch.view].src.startsWith('data:image/webp;base64,'))
for (const row of roof.figure.rows) {
  const key = row.stage.gouges
  const angles = gouges.map(m => {
    assert(Math.abs(dot(m.axis, m.n)) < .001 && Math.abs(dot(m[key], m.n)) < .001)
    return Math.acos(Math.abs(dot(m.axis, m[key]))) * 180 / Math.PI
  })
  assert(Math.abs(angles.reduce((a, b) => a + b, 0) / angles.length - row.cells[0]) < .001)
  if (key !== 'parallel') {
    const away = gouges.filter(m => dot(m.n, D.near[key].map((x, i) => x - m.x[i])) < 0)
    assert.equal(away.length, key === 'first' ? 7 : 3)
  }
}
// A table cell uses the mean axis. The gold overlay uses the selected view.
const red = D.story.chapters.find(c => c.id === 'red-strip')
assert.deepEqual(Object.keys(D.red.views), ['N087', 'N088'])
assert.deepEqual(D.red.views.N087.faces, D.red.views.N088.faces)
assert.deepEqual(D.red.views.N087.vertices.map(v => v.slice(0,3)), D.red.views.N088.vertices.map(v => v.slice(0,3)))
assert(D.red.overview.faces.length && D.textures[D.red.overview.view].src.startsWith('data:image/webp;base64,'))
for (const view of Object.values(D.red.views)) {
  assert(D.textures[view.view].src.startsWith('data:image/png;base64,'))
  assert(view.faces.length > 0)
  const [x, y, w, h] = view.crop
  assert(view.vertices.every(v => v[3] >= x && v[3] < x+w && v[4] >= y && v[4] < y+h))
}
assert.deepEqual(Object.keys(D.red.outlines), ['25','30','35','40','45'])
for (const [cut, views] of Object.entries(D.red.outlines)) {
  const a = views.N087.axis, b = views.N088.axis
  assert(Math.abs(dot(D.red.n, a)) < 1e-6 && Math.abs(dot(D.red.n, b)) < 1e-6)
  const sum = a.map((v, i) => v + Math.sign(dot(a, b)) * b[i])
  const mean = sum.map(v => v / Math.hypot(...sum))
  const rotated = D.red.ring.turn.map(r => dot(r, mean))
  for (const [key, errors] of Object.entries(D.red.errors[cut])) {
    for (const [i, m] of [D.red, D.red.ring].entries()) {
      const angle = Math.acos(Math.abs(dot(i ? rotated : mean, m[key]))) * 180 / Math.PI
      assert(Math.abs(angle - errors[i]) < 1e-5, 'Photo axes disagree with table at ' + cut)
    }
  }
}
for (const row of red.figure.rows) {
  for (const [i, m] of [D.red, D.red.ring].entries()) {
    const axis = m[row.stage.red]
    assert(Math.abs(dot(m.n, axis)) < 1e-6 && Math.abs(dot(m.n, m.axis)) < 1e-6)
    assert(Math.abs(Math.acos(Math.abs(dot(m.axis, axis))) * 180 / Math.PI - row.cells[i]) < 1e-5)
  }
}
// The two reconstructed close-ups share a position and normal. Check the
// different bearings, overlays and errors against the frozen points.
const bend = D.red.bend, poses = ['field','fitted','tilt']
const bendChapter = D.story.chapters.find(c => c.id === 'nose-curve')
assert.deepEqual(bend.models.fitted.x,bend.models.tilt.x)
assert.deepEqual(bend.models.fitted.n,bend.models.tilt.n)
assert(D.textures['nose-curve'].src.startsWith('data:image/webp;base64,'))
const distance = (u,v) => Math.hypot(...u.slice(0,3).map((x,i) => x-v[i]))
const edges = new Set()
for (const face of bend.faces) face.forEach((v,i) => edges.add([v,face[(i+1)%3]].sort((a,b)=>a-b).join(',')))
const lengths = fs.readFileSync('evidence/nose-curve/lengths.csv','utf8').trim().split('\n').slice(1)
assert.equal(edges.size,lengths.length)
for (const row of lengths) {
  const [a,b,len,,,,err] = row.split(',')
  assert(edges.has(a+','+b))
  const f = bend.models.field.vertices, g = bend.models.fitted.vertices
  assert(Math.abs(1000*distance(f[a],f[b])-len)<1e-5)
  assert(Math.abs(100*(distance(g[a],g[b])/distance(f[a],f[b])-1)-err)<1e-5)
}
for (const [i,pose] of poses.entries()) {
  const m = bend.models[pose], turn = v => m.turn.map(r => dot(r,v))
  assert(distance(turn(D.red.axis),m.axis)<1e-6 && distance(turn(D.red.n),m.n)<1e-6)
  for (const row of bendChapter.figure.rows) {
    const key = row.stage.prediction
    const v = m[key]
    assert(Math.abs(dot(v,m.n))<1e-6)
    assert(Math.abs(Math.acos(Math.abs(dot(v,m.axis)))*180/Math.PI - row.cells[i])<1e-5)
    if (key==='parallel') continue
    const ray = D.near[key].map((x,j)=>x-m.x[j])
    const tangent = ray.map((x,j)=>x-dot(ray,m.n)*m.n[j])
    assert(distance(v,tangent.map(x=>x/Math.hypot(...tangent)))<1e-6)
  }
}
// Verify each plotted point and both photographed ends against the tables.
const tilt = D.tilt
const gap2 = (a,b) => Math.hypot(a[0]-b[0],a[1]-b[1])
for (const [mode,name] of [['field','neighbours'],['triples','triples']]) {
  const data = fs.readFileSync('evidence/strip-tilt/'+name+'.csv','utf8').trim().split('\n').slice(1)
  assert.equal(data.length,27)
  assert.equal(Object.keys(tilt[mode]).length,9)
  assert(!tilt[mode].R03)
  for (const line of data) {
    const [k,label,x,y,u,v,miss] = line.split(',').slice(mode==='field' ? 0 : 1)
    const pred = tilt[mode][k][label], obs = tilt.points[k].slice(2)
    assert.deepEqual(pred,[+x,+y])
    assert.deepEqual(obs,[+u,+v])
    assert(Math.abs(gap2(obs,pred)-miss)<.00001)
  }
}
const mounts = fs.readFileSync('evidence/strip-tilt/mounted.csv','utf8').trim().split('\n').filter(row=>row.startsWith('main,'))
assert.equal(mounts.length,10)
for (const row of mounts) {
  const [,id,key,len,span,lip,tear,,,,miss] = row.split(',')
  const lines = tilt.mounted[id], [p,q] = lines[key], [a,b] = lines.observed
  const expected = [+len,+span,+lip,+tear,+miss]
  const actual = [gap2(a,b),gap2(p,q),gap2(p,a),gap2(q,b),gap2([q[0]-p[0]+a[0],q[1]-p[1]+a[1]],b)]
  assert(actual.every((value,i)=>Math.abs(value-expected[i])<.00001))
}
// Every overlay has an independent row in the measurement tables.
const shift = D.shift
function shiftRows(name) {
  const [head,...rows] = fs.readFileSync('evidence/ring-shift/'+name+'.csv','utf8').trim().split('\n')
  const keys = head.split(',')
  return rows.map(row=>Object.fromEntries(row.split(',').map((v,i)=>[keys[i],v])))
}
const closeTo = (a,b) => assert(Math.abs(a-b)<.00001, a+' vs '+b)
for (const photo of Object.values(shift.photos)) assert(photo.src.startsWith('data:image/png;base64,'))
const lineRows = shiftRows('lines').filter(r=>r.trial==='main')
assert.equal(lineRows.length,8)
for (const r of lineRows) {
  const p = shift.points[r.mark][r.view], anchor = shift.lines[r.view].outer.foot
  const {foot,normal} = shift.lines[r.view][r.mark]
  closeTo(gap2(p,[+r.x,+r.y]),0)
  closeTo(gap2(foot,[+r.closest_x,+r.closest_y]),0)
  closeTo(Math.hypot(...normal),1)
  const minus = (p,q) => p.map((x,i)=>x-q[i])
  closeTo(dot(minus(p,foot),normal),r.signed_px)
  closeTo(r.signed_px-dot(minus(shift.points.outer[r.view],anchor),normal),r.aligned_px)
}
const profiles = shiftRows('depth')
assert.equal(Object.keys(shift.depth).length,34)
for (const r of profiles) {
  const trial = shift.depth[r.focal_px], obs = shift.points[r.mark][r.view]
  const pos = trial[r.view], uv = pos[r.mark]
  closeTo(trial.rms,+r.pose_rms_px)
  closeTo(gap2(uv,obs),r.miss_px)
  closeTo(gap2(uv.map((x,i)=>x+shift.points.outer[r.view][i]-pos.outer[i]),obs),r.aligned_px)
  if (r.mark==='outer') closeTo(trial.breakMiss,+r.closest_miss302_px)
}
const depthRows = profiles.filter(r=>+r.focal_px===shift.focal)
assert.equal(depthRows.length,7)
for (const r of depthRows) {
  const pos = shift.positions[r.view], uv = pos[r.mark], pick = shift.points[r.mark][r.view]
  closeTo(gap2(uv,pick),r.miss_px)
  closeTo(gap2(uv.map((x,i)=>x+shift.points.outer[r.view][i]-pos.outer[i]),pick),r.aligned_px)
  if (['lip','tear'].includes(r.mark)) closeTo(gap2(uv,tilt.mounted[r.view].upper[r.mark==='lip'?0:1]),0)
}
const rimRows = shiftRows('mounted').filter(r=>r.shown==='1')
assert.equal(rimRows.length,28)
for (const r of rimRows) {
  const point = shift.points[r.mark], uv = shift.mounted[r.method][r.mark]
  assert.equal(r.used,'0')
  assert.equal(r.omitted, r.group==='rim' && r.mark!=='outer'?r.mark:'none')
  closeTo(gap2(uv,point.H12),r.miss_px)
  closeTo(gap2(uv,[+r.pred_x,+r.pred_y]),0)
  closeTo(gap2(point.X16,[+r.x16,+r.y16]),0)
}
// Recompute the displayed picture angles from the two traced endpoints.
for (const view of Object.values(D.corner.views)) {
  const [[x,y],[u,v]] = view.paint
  assert.equal(view.series.length,50)
  for (const [i, {px,end:[a,b],angle}] of view.series.entries()) {
    assert.equal(px,35+i*5)
    assert(Math.abs(a-x-px)<.00002)
    const cos = ((x-a)*(u-x)+(y-b)*(v-y))/(Math.hypot(x-a,y-b)*Math.hypot(u-x,v-y))
    assert(Math.abs(Math.acos(cos)*180/Math.PI-angle)<.0001)
  }
}
// Verify all fourteen chart minima independently using dense samples in metres.
const [a, b, c, d, e] = D.roof.shape
const height = (x, y) => a + b * (x - 2.5) + c * (x - 2.5) ** 2 - d * y * y * (1 + e * y * y)
for (const [point, paths] of Object.entries(D.roof.paths)) {
  assert.deepEqual(Object.keys(paths), Object.keys(D.roof.marks))
  for (const [k, r] of Object.entries(paths)) {
    const [x, y] = D.roof.marks[k].x, start = [x, y, height(x, y)]
    const delta = D.near[point].map((v, i) => v - start[i]), length = Math.hypot(...delta)
    let lowest = 0, distance = 0
    for (let i = 1; i <= 5000; i++) {
      const t = (1.8 - x) / delta[0] * i / 5000
      const [u, v, w] = start.map((m, j) => m + delta[j] * t)
      const depth = 1000 * (height(u, v) - w)
      if (depth > lowest) { lowest = depth; distance = t * length }
      if (t * length <= .4) assert(depth < 40 && depth > -80, 'Chart bounds')
    }
    assert(Math.abs(lowest - r.depth) < .001 && Math.abs(distance - r.distance) < .0002 && r.distance <= .4, point + ' ' + k)
  }
}
console.log(`Links, notes and scores agree across ${D.studies.length} studies`)

// The three-photo overlay is an independent JS calculation from stored
// brightness samples. Compare every position to the exported Python grid.
const fieldTable = fs.readFileSync('evidence/field-check/translations.csv','utf8').trim().split('\n').slice(1).map(s=>s.split(',').map(Number))
const getGrid = Function(fs.readFileSync('src/hub/field-check.js','utf8')+'\nreturn fieldGrid')()
const field = D.field, rawField = JSON.parse(fs.readFileSync('evidence/field-check/viewer.json','utf8'))
const {photos,...fieldContent}=field
assert.deepEqual(fieldContent,rawField)
for (const v of ['B','C','J']) {
  assert.equal(photos[v],'data:image/png;base64,'+fs.readFileSync('evidence/field-check/'+v+'.png').toString('base64'))
  const [x0,y0,x1,y1]=field.design.viewerBoxes[v]
  for(const [id,anchor] of Object.entries(field.anchors)){
    if(!Object.values(field.fits).some(f=>f.used.includes(id))) continue
    const [x,y]=anchor.points[v]
    assert(x>=x0+10&&x<x1-10&&y>=y0+10&&y<y1-10,v+' '+id+' outside the crop')
  }
}
for (const [id,f] of Object.entries(field.fits)) {
  const grid=getGrid(field,id,field.design.dark), predicted=grid.at(0,0)
  assert.deepEqual([grid.best.x,grid.best.y],f.stats.bestShift)
  assert.equal(grid.table.filter(row=>row.score>=predicted.score).length,f.stats.atLeast)
  assert(Math.abs(predicted.score-f.stats.score)<1e-6)
  assert.equal(grid.table.length,f.stats.placements)
  assert(!f.used.includes('r5'))
  if(id!=='base')continue
  assert.equal(grid.table.length,fieldTable.length)
  for(const [dx,dy,minimum,...shares] of fieldTable){
    const r=grid.at(dx,dy)
    assert(Math.abs(r.score-minimum)<1e-6)
    assert(shares.length===6&&shares.every((v,i)=>Math.abs(r.shares[i]-v)<1e-6))
  }
}

// Recompute every membership list and width threshold used by the comparison.
const widthSummary = Function(fs.readFileSync('src/hub/width-check.js','utf8')+'\nreturn widthSummary')()
const widthRows = name => fs.readFileSync('evidence/width-check/'+name+'.csv','utf8').trim().split('\n').slice(1).map(s=>s.split(','))
assert.equal(D.widths.traces.length,612)
assert.equal(new Set(D.widths.order).size,17)
for (const [scale,,cut,n] of widthRows('thresholds')) {
  const rows = widthSummary(D.widths,scale,'prior','none',+cut)
  assert(rows.every(r => r.n===9))
  assert.equal(rows.filter(r => r.below).length,+n)
}
assert.equal(widthRows('omissions').length,168)
for (const [plane,scale,omit,n,sites] of widthRows('omissions')) {
  const rows = widthSummary(D.widths,scale,plane,omit,18.4)
  assert(rows.every(r => r.n===(omit==='none'?9:6)))
  const names=rows.filter(r=>r.below).map(r=>r.name.replace(' ','_')).sort()
  assert.deepEqual(names,sites.split(' ').sort())
  assert.equal(names.length,+n)
}
for(const [site,min,,max] of widthRows('panel-sites')) {
  const r=widthSummary(D.widths,'fitted','prior','none',18.4).find(z=>z.name===site)
  assert(Math.abs(r.min - min)<1e-6 && Math.abs(r.max - max)<1e-6)
  assert.equal(widthSummary(D.widths,'fitted','prior','none',r.max).find(z=>z.name===site).below,false)
}
checkRear(D)
checkColour(D)
checkSpacing(D)
checkLater(D)
checkShared(D)
// Compare every displayed prediction with native coordinate errors.
const layerRoot = 'evidence/layer-check/'
const layerData = JSON.parse(fs.readFileSync(layerRoot+'viewer.json','utf8'))
assert.deepEqual(D.layers.world,layerData.world)
assert.deepEqual(D.layers.outlines,JSON.parse(fs.readFileSync(layerRoot+'outlines.json','utf8')))
const layerXYZ = D.layers.world
assert(Math.abs(Math.hypot(...layerXYZ.L.map((x,i)=>x-layerXYZ.R[i]))-1)<1e-6)
assert(Math.abs(layerXYZ.U[2]-layerXYZ.G[2]-.178774976)<1e-6)
let improved=0
for(const [v,photo] of Object.entries(D.layers.frames)) {
  const {src,...meta}=photo
  assert.deepEqual(meta,layerData.frames[v])
  assert.equal(src,'data:image/jpeg;base64,'+fs.readFileSync(layerRoot+v+'.jpg').toString('base64'))
  for(const r of photo.predictions) {
    assert.equal(v,r.photo)
    assert.deepEqual(photo.observed[r.point],[r.x,r.y])
    assert(Math.abs(Math.hypot(r.x-r.pred_x,r.y-r.pred_y)-r.error)<1e-7)
    if(r.model==='flat') {
      const free=photo.predictions.find(s=>s.point===r.point&&['volume','free'].includes(s.model))
      if(r.error>free.error)improved++
    }
  }
}
assert.equal(improved,18)
for (const row of D.layers.test.filter(r=>r.point==='D')) {
  assert.equal(+row.signed_pixels>0,row.trace==='readerA')
  assert(Math.abs(+row.signed_pixels)>13)
}
// Recompute the visible triangle transfers from local pixel coordinates.
const rimTransfer = Function(fs.readFileSync('src/hub/rim-check.js','utf8')+'\nreturn rimTransfer')()
assert.equal(D.rim.pairs.length,6)
assert.equal(D.rim.other.length,9)
const rimDist = (pt,edge,seg=true) => Math.min(...edge.map(([x,y],i)=>{
  if(!seg||i===edge.length-1) return Math.hypot(pt[0]-x,pt[1]-y)
  const dx=edge[i+1][0]-x,dy=edge[i+1][1]-y
  const u=Math.min(1,Math.max(0,((pt[0]-x)*dx+(pt[1]-y)*dy)/(dx*dx+dy*dy)))
  return Math.hypot(pt[0]-x-u*dx,pt[1]-y-u*dy)
}))
for (const entry of [...D.rim.pairs,...D.rim.other]) {
  const a=D.rim.frames[entry.start],b=D.rim.frames[entry.held]
  const score=list=>list.map(p=>rimDist(p,b.edge,!!entry.match)).sort((a,b)=>a-b)[4]
  for (const [method,line] of Object.entries(entry.pred)) {
    assert.equal(line.length,9)
    assert(Math.abs(score(line)-entry[method])<1e-6,entry.held+' '+method)
  }
  if(!entry.match)continue
  assert(entry.raised<entry.highest && entry.highest<entry.plane && entry.height>D.rim.highest)
  const transferred=entry.transfer.map((r,i)=>{
    const {tri,w,target}=rimTransfer(a.marks,b.marks,r)
    assert.equal(tri.length,3)
    assert(Math.min(...w)>=0)
    assert.deepEqual([r.x,r.y],entry.samples[i])
    assert(Math.hypot(target[0]-r.pred_x,target[1]-r.pred_y)<1e-5)
    assert(Math.abs(rimDist(target,b.edge)-r.miss)<1e-6)
    return target
  })
  assert(Math.abs(score(transferred)-entry.direct.arc_px)<1e-6)
  assert(entry.direct.arc_px>entry.direct.max_control_px)
}
// Every face has its own full-size selection. Check the displayed crops and
// reconstruct all group counts independently of the stored selection table.
const axisTest = D.axis
assert.equal(axisTest.cases.length,34)
assert.equal(axisTest.components.length,408)
assert.equal(axisTest.tracings.length,36)
assert.equal(axisTest.selection.length,21)
for (const r of axisTest.components) {
  const png = Buffer.from(r.mask,'base64')
  assert.equal(png.readUInt32BE(16),r.right-r.left+1)
  assert.equal(png.readUInt32BE(20),r.bottom-r.top+1)
  assert.equal(png[24],1)
  assert(+r.left<=+r.x && +r.x<=+r.right && +r.top<=+r.y && +r.y<=+r.bottom)
  assert(Math.abs(Math.abs(+r.bearing-90)-r.from_vertical)<1e-5)
}
for (const row of axisTest.selection) {
  const tests = axisTest.cases.filter(r=>+r.tilt>1 && (row.group==='prior'?
    axisTest.tracings.some(t=>t.test===r.test):row.group==='reported'?
    !['no passage','lodged'].includes(r.outcome):r.outcome==='numeric exit'))
  const pairs=tests.map(r=>{
    const a=row.selection==='traces'?axisTest.tracings:axisTest.components.filter(k=>k.cutoff===row.selection)
    const values=a.filter(x=>x.test===r.test).map(x=>+x.from_vertical)
    assert.equal(values.length,2)
    return {id:r.test,small:Math.max(...values)<22,large:Math.min(...values)>50}
  })
  assert.equal(+row.n,tests.length)
  assert.equal(+row.both_under_22,pairs.filter(i=>i.small).length)
  assert.equal(+row.both_over_50,pairs.filter(i=>i.large).length)
  assert.equal(row.large_ids,pairs.filter(i=>i.large).map(i=>i.id).join(' '))
}
// Every displayed perspective example is projected again in JS. No fitted
// screen coordinates or tolerances are taken on trust from the table.
const flat=Function(fs.readFileSync('src/hub/perspective.js','utf8')+'\nreturn {mapFlat,squareMiss,flatEnvelope}')()
const plane=D.perspective
assert.deepEqual(plane,JSON.parse(fs.readFileSync('evidence/perspective-check/envelopes.json','utf8')))
for(const view of D.rim.main)assert.equal(D.rim.frames[view].src,'data:image/png;base64,'+fs.readFileSync('evidence/cockpit/'+view+'.png').toString('base64'))
assert.equal(plane.pairs.length,6)
let nPlanar=0
for(const r of plane.pairs){
  const {start,held}=r
  assert.equal(r.cases.length,41)
  for(const example of r.cases){
    const {level,omit,solo,base,full}=example
    assert(full>base && base>0)
    const ids=plane.names.flatMap((name,i)=>(omit||'').split(' ').includes(name)?[]:[i])
    const a=plane.controls[start],b=plane.controls[held]
    const origin=a[ids[0]],points=plane.curves[level][start].points
    const line=plane.curves[level][held].edge.map(p=>p.map(x=>x/1000))
    for(const [which,allowed] of [['plain',base],['joint',full]]){
      const {H,edge_px,control_px}=example[which]
      assert(H.every(Number.isSafeInteger))
      const project=p=>flat.mapFlat(H,origin,p)
      const controls=ids.flatMap(i=>project(a[i]).map((x,j)=>Math.abs(x-b[i][j]/1000)))
      assert(Math.abs(Math.max(...controls)-control_px)<1e-6 && 1000*Math.max(...controls)<=allowed+1e-6)
      const errors=(solo?[points[4]]:points).map(p=>flat.squareMiss(project(p),line))
      assert(Math.abs(Math.max(...errors)-edge_px)<1e-6)
      if(which==='joint')assert(Math.max(...errors)*1000<=allowed+1e-6)
      if(which==='plain' && example===r.cases[0]){
        for(const [i,q] of points.entries()){
          const [x,y]=project(q)
          const limits=r.limits[i]
          const polygon=flat.flatEnvelope(plane.directions,limits,...D.rim.frames[held].size)
          assert(polygon.length>=3)
          for(const [u,v] of [[x,y],...polygon]){
            assert(plane.directions.every(([a,b],j)=>1000*(u*a+v*b)<=limits[j]+1e-5))
            assert(1000*flat.squareMiss([u,v],line)>=r.bounds[i]-1e-6)
          }
          assert(r.bounds[i]>base)
        }
      }
      nPlanar++
    }
    if(solo)assert(full>r.cases[0].base)
  }
}
assert.equal(nPlanar,492)

// Verify the public exercise against the labelled results, including every
// repeat after converting its origin to the common photo coordinates.
const readings = Function('D', fs.readFileSync('src/reader/records.js','utf8')+'\n'+
  fs.readFileSync('src/hub/centres.js','utf8')+'\nreturn {parseCentreCSV,readingDisplacements}')(D)
const exercise = D.centres
assert.equal(exercise.tiles.length,48)
assert.deepEqual(exercise.tiles,JSON.parse(fs.readFileSync('project/centres.json','utf8')))
assert.equal(exercise.windows.filter(w=>w.repeat==='1').length,9)
assert.equal(new Set(exercise.windows.map(w=>w.view+'/'+w.mark)).size,39)
const counts=[6,5,4]
for(const [i,rows] of exercise.pairs.entries()){
  assert.equal(rows.length,6)
  assert.equal(rows.filter(row=>Number(row.extra_px)>0).length,counts[i])
  rows.forEach((r,k)=>{
    assert.equal(r.start,plane.pairs[k].start)
    assert.equal(r.held,plane.pairs[k].held)
    assert(Math.abs(+r.with_edge_px-r.centres_px-r.extra_px)<1e-6)
  })
}
for(const s of exercise.summary){
  const input = fs.readFileSync('evidence/centre-check/'+s.method+'.csv','utf8')
  const data = readings.parseCentreCSV(input,exercise.tiles)
  const {changes,repeats}=readings.readingDisplacements(exercise,data)
  assert.equal(changes.length,39)
  assert.equal(repeats.length,9)
  assert.equal(repeats.filter(r=>r===0).length,Number(s.repeat_exact))
  for(const [n,expected] of [[Math.max(...repeats),s.max_repeat_px],[Math.max(...changes),s.max_change_px],
      [changes.sort((a,b)=>a-b)[19],s.median_change_px]]){
    assert(Math.abs(n-expected)<1e-6)
  }
  if(s.method==='oval') for(const [j,o] of exercise.ovals.entries()){
    const w=exercise.windows[j],t=exercise.tiles[j]
    assert.equal(w.tile,t.tile)
    assert.equal(o.tile,t.tile)
    assert.equal(t.rgb_sha256,w.rgb_sha256)
    assert.equal(t.side,+w.side)
    assert.equal(data[j].x,+o.x)
    assert.equal(data[j].y,+o.y)
    const [x,y]=D.rim.frames[w.view].marks[w.mark]
    assert([x-w.left,y-w.top].every(n=>n>=0&&n<t.side))
  }
  assert.throws(()=>readings.parseCentreCSV(input.replace('T01','T07'),exercise.tiles))
  assert.throws(()=>readings.parseCentreCSV(input.replace(',read,',',skip,'),exercise.tiles))
}
// Reproduction links, file matching and source aliases are checked offline.
const portal = Function(fs.readFileSync('src/hub/reproduce.js','utf8')+'\nreturn {sourceList,identifyPhoto}')()
const records = portal.sourceList(D.catalogue.sources,D.catalogue.albums)
assert.deepEqual(D.catalogue.tasks,JSON.parse(fs.readFileSync('project/replications.json','utf8')))
assert.deepEqual(D.catalogue.sources,JSON.parse(fs.readFileSync('reproduction/sources.json','utf8')))
assert.equal(D.catalogue.albums.length,311)
assert.equal(new Set(records.map(r=>r.id)).size, records.length)
assert.equal(new Set(records.map(r=>r.sha256)).size, records.length)
for(const r of records) {
  assert.match(r.src,/^https:\/\//)
  assert.match(r.sha256,/^[0-9a-f]{64}$/)
  assert(r.bytes>0 && r.credit)
  if(r.album) assert(r.smallBytes>0 && /^[0-9a-f]{64}$/.test(r.small))
  if(r.local) {
    const blob=new Blob([fs.readFileSync(r.local)])
    const result=await portal.identifyPhoto(blob,records,crypto.subtle)
    assert.equal(result.id,r.id)
    assert.equal(result.hash,r.sha256)
    assert(!result.small)
  }
}
for(const [alias,id] of [['J','J012'],['K','J006']]){
  assert.equal(records.find(r=>r.id===alias).src,records.find(r=>r.id===id).src)
}
const bPhoto=fs.readFileSync('evidence/dsb33.jpg')
assert.equal((await portal.identifyPhoto(new Blob([bPhoto]),records,null)).status,'unavailable')
assert.equal((await portal.identifyPhoto({size:3},records,crypto.subtle)).status,'size')
const alternate=[{id:'copy',smallBytes:bPhoto.length,small:D.catalogue.sources.B.sha256}]
assert((await portal.identifyPhoto(new Blob([bPhoto]),alternate,crypto.subtle)).small)
let chromium
try { chromium = createRequire(import.meta.url)('playwright-core').chromium } catch {}
if (!chromium || !process.env.CHROME) { console.log('Browser check skipped. Set CHROME and install playwright-core to run it.'); process.exit() }
const browser = await chromium.launch({executablePath: process.env.CHROME, args: ['--no-sandbox', '--disable-gpu-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']})
try {
  await checkStage(browser)
  const page = await browser.newPage({viewport: {width: 1280, height: 800}, reducedMotion: 'reduce'}), errors = []
  page.on('pageerror', e => errors.push(e.message))
  const visit = async (hash, wait = 60) => { await page.evaluate(h => { location.hash = h }, hash); await page.waitForTimeout(wait) }
  const heading = () => page.locator('#column h1').innerText()
  await page.goto('file://' + path.resolve('index.html')); await page.waitForSelector('#column h1')
  await page.waitForSelector('.story .mission')
  assert((await page.locator('.story .mission').innerText()).includes(story.mission))
  assert.equal(await page.locator('.mission a').getAttribute('href'), story.repository)
  assert(await page.locator('.steps .main').evaluate(b=>b.getBoundingClientRect().bottom<=innerHeight))
  assert(await page.evaluate(() => stage.ok), 'The 3D stage is unavailable in this browser')
  await checkOverview(page,visit,browser)
  for (const c of D.story.chapters) {
    await visit('#/story/' + c.id); assert.equal(await heading(), c.title)
    for (const b of await page.locator('[data-row]').all()) { await b.click(); assert.equal(await b.getAttribute('aria-pressed'), 'true') }
    if(c.id==='centres'){
      const shown=page.locator('[data-centre-result]')
      const feedback=page.locator('[data-centre-feedback]')
      const labels=()=>page.locator('[data-rim-plot] .rim-image > div').allTextContents()
      assert.deepEqual(await labels(),['First · T20','Repeat · T38'])
      assert.match(await shown.innerText(),/24\.74 pixels/)
      await page.click('[data-centre-layer=middle]')
      assert.equal(await page.locator('[data-point=middle]').count(),4)
      await page.click('[data-centre-wide]')
      assert.equal(await page.locator('[data-rim-plot] image').count(),1)
      await page.click('[data-centre-hide]')
      assert.equal(await page.locator('[data-rim-plot] [data-point]').count(),0)
      await page.click('[data-centre-wide]')
      await page.click('[data-centre-hide]')
      await page.selectOption('[data-centre-mark]','r3')
      await page.selectOption('[data-centre-view]','J007')
      assert.deepEqual(await labels(),['First · T16','Repeat · T46'])
      assert.match(await shown.innerText(),/13\.40 pixels/)
      await page.selectOption('[data-centre-mark]','r1')
      assert.equal((await labels()).length,1)
      await page.click('.centres-compare summary')
      await page.setInputFiles('[data-centre-file]','evidence/centre-check/oval.csv')
      await page.waitForFunction(()=>document.querySelector('[data-centre-feedback]').textContent.includes('39/39'))
      assert.match(await feedback.innerText(),/9\/9 repeats.*24\.74/)
      const sessions=fs.readFileSync('evidence/centre-check/oval.csv','utf8').split('\n')
      sessions[16]=sessions[16].split(',').slice(0,2).join(',')+',skip,,'
      sessions[21]=sessions[21].replace(',read,',',uncertain,')
      const load=buffer=>page.setInputFiles('[data-centre-file]',{name:'session.csv',mimeType:'text/csv',buffer:Buffer.from(buffer)})
      await load(sessions.join('\n'))
      await page.waitForFunction(()=>document.querySelector('[data-centre-feedback]').textContent.includes('38/39'))
      assert.match(await feedback.innerText(),/8\/9 repeats.*1 unsure/)
      assert.match((await labels())[0],/Unsure/)
      await page.selectOption('[data-centre-mark]','r3')
      assert.match((await labels())[0],/Skipped/)
      assert.equal(await page.locator('[data-point=mine]').count(),2)
      await load(sessions.join('\n').replace('T01','T02'))
      await page.waitForFunction(()=>document.querySelector('[data-centre-feedback]').textContent.includes('Unexpected'))
      assert.match(await feedback.innerText(),/previous file/)
      await page.click('.centres-tools details:last-child summary')
      assert.deepEqual(await page.locator('[data-centre-runs] tfoot td').allTextContents(),['6/6','5/6','4/6'])
    }
    if(c.id==='perspective'){
      assert.equal(await page.locator('[data-flat-pair]').inputValue(),'3')
      assert.match(await page.locator('[data-flat-reading]').innerText(),/12\.609/)
      assert.equal(await page.locator('[data-envelope]').count(),1)
      await page.click('[data-flat-mode=joint]')
      assert.match(await page.locator('[data-flat-reading]').innerText(),/7\.10/)
      await page.click('[data-flat-wide]')
      assert.equal(await page.locator('.flat-photo text').count(),13)
      await page.click('[data-flat-hide]')
      assert.equal(await page.locator('.flat-photo circle').count(),0)
      await page.click('[data-flat-mode=start]')
      await page.click('[data-flat-wide]')
      await page.selectOption('[data-flat-case]','20')
      assert(await page.locator('#flat-station').isDisabled())
      await page.click('[data-flat-fit=plain]')
      assert.match(await page.locator('[data-flat-score]').innerText(),/replaces r1/)
      await page.selectOption('[data-flat-case]','34')
      assert.match(await page.locator('[data-flat-score]').innerText(),/1\.3/)
      await page.selectOption('[data-flat-case]','1')
      assert(!(await page.locator('#flat-station').isDisabled()))
      await page.selectOption('[data-flat-case]','0')
      for(let i=0;i<6;i++){
        await page.selectOption('[data-flat-pair]',String(i))
        assert.equal(await page.locator('[data-envelope]').count(),1)
        assert.match(await page.locator('[data-flat-reading]').innerText(),/misses/)
        assert.equal(await page.locator('.flat-photo image').count(),1)
      }
    }
    if(c.id==='later')await checkLaterUI(page,visit)
    if(c.id==='shared')await checkSharedUI(page)
    if(c.id==='spacing')await checkSpacingUI(page,D)
    if(c.id==='colour')await checkColourUI(page,visit,D)
    if(c.id==='rear')await checkRearUI(page,visit,heading,D)
    if(c.id==='layer-check'){
      assert.equal(await page.locator('[data-layer-plot] svg text').count(),3)
      for(const v of Object.keys(D.layers.frames)) {
        await page.click('[data-layer-photo='+v+']')
        assert.equal(await page.locator('[data-layer-values] .least').count(),3)
        assert.equal(await page.locator('[data-layer-model=shared]').isHidden(),v==='C')
        await page.click('[data-layer-model=flat]')
        const u=D.layers.frames[v].predictions.find(r=>r.model==='flat'&&r.point==='U')
        assert.equal(await page.locator('[data-layer-values] .least').first().textContent(),u.error.toFixed(2))
        await page.click('[data-layer-model=free]')
      }
      await page.click('[data-layer-photo=C]')
      await page.click('[data-layer-auto]')
      assert((await page.locator('[data-layer-note]').innerText()).includes('8.4'))
      await page.click('[data-layer-plain]')
      assert.equal(await page.locator('[data-layer-plot] svg text').count(),0)
      await page.click('[data-layer-mode=traces]')
      assert.equal(await page.locator('[data-layer-plot] polygon').count(),4)
      for(const v of Object.keys(D.layers.outlines)) {
        await page.click('[data-layer-photo='+v+']')
        await page.click('[data-layer-trace=readerA]')
        assert.equal(await page.locator('[data-layer-plot] polygon').count(),2)
      }
      await page.click('[data-layer-wide]')
      assert.equal(await page.locator('[data-layer-plot] svg text').count(),13)
      await page.click('[data-layer-mode=scene]')
      assert.equal(await page.locator('[data-layer-plot] circle').count(),15)
      await page.click('[data-layer-view=side]')
      assert.equal(await page.locator('[data-layer-plot] circle').count(),3)
      assert.equal(await page.locator('[data-layer-tilt]').inputValue(),'90')
      await page.click('[data-layer-view=reset]')
      assert.equal(await page.locator('[data-layer-plot] circle').count(),15)
      await page.locator('[data-layer-yaw]').press('ArrowRight')
      assert.equal(await page.locator('[data-layer-yaw]').inputValue(),'-53')
    }
    if(c.id==='rim-check'){
      assert.match(await page.locator('[data-rim-station]').innerText(),/16.37 px/)
      assert.equal(await page.locator('.rim-image').count(),2)
      for (const a of D.rim.main) {
        await page.selectOption('[data-rim-from]',a)
        for (const b of D.rim.main.filter(v=>v!==a)) {
          await page.selectOption('[data-rim-to]',b)
          const pair=D.rim.pairs.find(r=>r.start===a&&r.held===b)
          await page.locator('#station').press('End')
          assert((await page.locator('[data-rim-station]').innerText()).includes(pair.transfer[8].miss.toFixed(2)+' px'))
        }
      }
      await page.click('[data-rim-mode=height]')
      for (const b of ['C','J008','J014']) {
        await page.selectOption('[data-rim-to]',b)
        const r=D.rim.other.find(x=>x.start==='J015'&&x.held===b)
        assert((await page.locator('[data-rim-height]').innerText()).includes(r.raised.toFixed(2)+' px'))
      }
      await page.click('[data-rim-zoom=wide]')
      await page.click('[data-rim-plain]')
      assert.equal(await page.locator('.rim-image circle').count(),0)
      await page.click('[data-rim-line=highest]')
      assert.equal(await page.locator('.rim-image').count(),1)
      await page.click('[data-rim-mode=flat]')
      assert.equal(await page.locator('.rim-image').count(),2)
    }
    if(c.id==='axis-check'){
      const capture = () => page.locator('[data-axis-caption]').innerText()
      assert.match(await capture(),/DB223 . left 59.0°.*right 62.6°/)
      assert.equal(await page.locator('[data-axis-plot] image').count(),3)
      assert.match(await page.locator('[data-axis-count]').innerText(),/1 of 12/)
      await page.selectOption('[data-axis-group]','prior')
      assert.match(await page.locator('[data-axis-count]').innerText(),/3 of 15/)
      await page.selectOption('[data-axis-group]','reported')
      assert.match(await page.locator('[data-axis-count]').innerText(),/2 of 14/)
      await page.click('[data-axis-jump=DB224]')
      await page.locator('#axis-cut').press('Home')
      assert.match(await capture(),/80.1°.*1.7°/)
      await page.click('[data-axis-layer=none]')
      assert.equal(await page.locator('[data-axis-plot] image').count(),1)
      await page.click('[data-axis-layer=line]')
      assert.equal(await page.locator('.axis-ink').count(),2)
      await page.selectOption('[data-axis-test]','DB200')
      assert.match(await page.locator('[data-axis-summary]').innerText(),/lodged/)
      await page.click('[data-axis-reset]')
      assert.match(await capture(),/DB223 . left 59.0°/)
    }
    if(c.id==='width-check'){
      const count=()=>page.locator('[data-count-width]').innerText()
      assert.equal(await count(),'13 of 17 below 18.4 mm')
      assert.equal(await page.locator('[data-width-site]').count(),17)
      await page.selectOption('[data-width-omit]','readerA')
      assert.equal(await count(),'14 of 17 below 18.4 mm')
      assert.equal(await page.locator('[data-width-detail] s').count(),3)
      await page.selectOption('[data-width-plane]','0.085')
      assert.equal(await count(),'14 of 17 below 18.4 mm')
      await page.click('[data-width-site=P10]')
      assert.equal(await page.locator('[data-width-detail] a').getAttribute('href'),'#/openings/P10')
      await page.click('[data-width-reset]')
      await page.selectOption('[data-width-scale]','larger')
      assert.equal(await count(),'10 of 17 below 18.4 mm')
      await page.click('[data-width-reset]')
      await page.locator('#width-cut').press('ArrowLeft')
      assert.equal(await count(),'13 of 17 below 18.3 mm')
      await page.locator('#width-cut').press('End')
      assert.equal(await count(),'17 of 17 below 42.0 mm')
      await page.click('[data-width-reset]')
    }
    if(c.id==='field-check'){
      const score=()=>page.locator('[data-minimum]').innerText()
      assert.equal(await score(),'46.0% minimum')
      await page.click('[data-enlarge=J]')
      assert.equal(await page.locator('.field-photo.large').getAttribute('data-enlarge'),'J')
      await page.click('[data-nudge]')
      assert.equal(await score(),'56.5% minimum')
      await page.locator('[data-heat]').press('ArrowLeft')
      assert.equal(await page.locator('[data-field-step]').innerText(),'Shift (+1, 0) px')
      await page.click('[data-unshift]')
      await page.selectOption('[data-field-fit]','drop-t4')
      assert.equal(await score(),'1.8% minimum')
      await page.click('[data-context]')
      assert.equal(await page.locator('[data-enlarge=B] svg text').count(),13)
      await page.click('[data-bare-field]')
      assert.equal(await page.locator('[data-enlarge=B] svg text').count(),0)
      await page.click('[data-context]')
      await page.selectOption('[data-field-fit]','sill-and-nearby')
      assert.equal(await score(),'46.8% minimum')
      await page.selectOption('[data-field-fit]','base')
      await page.selectOption('[data-field-level]','40')
      assert.equal(await score(),'30.8% minimum')
      await page.click('[data-heat]',{position:{x:2,y:2}})
      assert.equal(await score(),'0.0% minimum')
    }
    if (c.id === 'roof-curvature') {
      for (const [point, paths] of Object.entries(D.roof.paths)) {
        await page.click('[data-point="' + point + '"]')
        for (const [mark, r] of Object.entries(paths)) {
          await page.click('[data-gouge="' + mark + '"]')
          assert.deepEqual(await page.evaluate(() => [stage.state.clearance, stage.state.gouge]), [point, mark])
          assert.equal(await page.locator('.clearance [aria-pressed=true]').count(), 2)
          const text = await page.locator('[data-profile] strong').innerText()
          assert(text.startsWith(mark + ' · ' + (r.depth ? r.depth.toFixed(1) + ' mm below' : 'Above')))
        }
      }
    }
    if (c.id === 'ring-shift') {
      const cell = n => page.locator('.shift-tools tbody tr:nth-child('+n+') td:last-child').innerText()
      assert.equal(await cell(3),'30.0 px')
      await page.click('[data-shift-align]')
      assert.equal(await cell(3),'3.1 px')
      assert.equal(await cell(4),'8.0 px')
      await page.click('[data-depth] summary')
      await page.locator('[data-focal]').press('End')
      assert.equal(await cell(4),'21.4 px')
      assert.equal(await page.locator('[data-focal-value]').innerText(),'1500 px')
      await page.click('[data-reset-depth]')
      assert.equal(await cell(4),'8.0 px')
      await page.click('[data-shift-source]')
      assert((await page.locator('.corner-head').innerText()).startsWith('N087'))
      await page.click('[data-shift=lines]')
      assert.equal(await cell(1),'12.7 px')
      await page.click('[data-detail=cross]')
      assert.equal(await page.locator('[data-detail=cross]').getAttribute('aria-pressed'),'true')
      await page.click('[data-dest=H12]')
      assert.equal(await cell(2),'3.3 px')
      await page.click('[data-shift-align]')
      assert.equal(await cell(2),'0.1 px')
      await page.click('[data-shift=mounted]')
      assert.equal(await page.locator('[data-rim-detail] option').count(),14)
      await page.selectOption('[data-rim-detail]','mark3')
      await page.click('[data-zoom-shift]')
      assert.equal(await page.locator('#viewer svg').evaluate(s=>s.viewBox.baseVal.width),46)
      await page.check('[data-affine]')
      assert.equal(await page.locator('.shift-tools .readings b').first().innerText(),'1.6 px')
      await page.click('[data-shift-source]')
      assert.equal(await page.locator('#viewer svg').evaluate(s=>s.viewBox.baseVal.width),155)
      await page.click('[data-shift-hide]')
      assert(await page.locator('#viewer svg g').first().isHidden())
    }
    if (c.id === 'strip-tilt') {
      for (const k of Object.keys(tilt.mounted)) {
        await page.click('[data-mount="'+k+'"]')
        assert((await page.locator('.corner-head').innerText()).startsWith(k))
        assert.equal(await page.locator('.tilt-tools tbody tr').count(),3)
      }
      await page.click('[data-mount=X16]')
      assert.equal(await page.locator('.tilt-tools tbody tr:last-child td:last-child').innerText(),'30.0 px')
      await page.click('[data-align]')
      assert.equal(await page.locator('.tilt-tools tbody tr:last-child td:last-child').innerText(),'7.9 px')
      await page.click('[data-test=field]')
      for (const [plane,miss] of [['upper','34.6'],['middle','23.7'],['fold','4.5']]) {
        const b = page.locator('[data-plane='+plane+']')
        await b.click()
        assert.equal(await b.getAttribute('aria-pressed'),'true')
        assert.equal(await b.locator('b').innerText(),miss+' px')
      }
      await page.check('[data-triples]')
      assert.equal(await page.locator('[data-plane=fold] b').innerText(),'5.2 px')
      await page.click('[data-reference]')
      assert((await page.locator('.corner-head').innerText()).startsWith('N087'))
      await page.click('[data-bare-tilt]')
      assert(await page.locator('#viewer svg g').first().isHidden())
    }
    if (c.id === 'paint-corner') {
      assert.equal(await page.locator('[data-deg=N087]').innerText(), '109.5°')
      await page.click('[data-corner=D302]')
      await page.locator('#span').press('End')
      assert.equal(await page.locator('[data-deg=D302]').innerText(), '92.4°')
      assert.equal(await page.locator('[data-deg=N087]').innerText(), '92.3°')
      await page.click('[data-trace]')
      assert(await page.locator('#viewer svg g').first().isHidden())
      await page.click('[data-trace]')
      await page.click('[data-corner=test]')
      assert.equal(await page.locator('[data-miss=middle]').innerText(), '17.2 px')
      assert.equal(await page.locator('[data-miss=warp]').innerText(), '1.5 px')
      await page.click('[data-corner=N087]')
      assert.equal(await page.locator('#span').inputValue(), '280')
    }
    if (c.id === 'nose-curve') {
      for (const [i,pose] of poses.entries()) {
        await page.click('[data-bend="'+pose+'"]')
        assert.equal(await page.evaluate(() => stage.state.bend), pose)
        assert.equal(await page.locator('.current-angle').innerText(),c.figure.rows.at(-1).cells[i].toFixed(1))
      }
      assert.equal(await page.evaluate(() => stage.state.sheet),false)
      await page.click('[data-sheet]')
      assert.deepEqual(await page.evaluate(() => [stage.state.sheet, stage.state.bend]),[true,'fitted'])
      await page.click('[data-overlay]')
      assert.equal(await page.evaluate(() => stage.state.bare),true)
      await page.click('[data-sheet]')
      await page.click('[data-row="1"]')
      assert.deepEqual(await page.evaluate(() => [stage.state.sheet,stage.state.bare,stage.state.prediction]),[false,false,'refit'])
    }
    if (c.id === 'red-strip') {
      await page.click('[data-photo="N088"]')
      await page.click('[data-tilt="ring"]')
      for (const cut of [25, 30, 40, 45, 35]) {
        await page.click('[data-cut="' + cut + '"]')
        assert.equal(await page.evaluate(() => stage.state.redCut), cut)
        const cells = await page.locator('.choices tbody td:not(:first-child)').allTextContents()
        assert.deepEqual(cells, c.figure.rows.flatMap(r => D.red.errors[cut][r.stage.red].map(a => a.toFixed(1))))
        assert.equal(await page.locator('.current-angle').innerText(), D.red.errors[cut].parallel[1].toFixed(1))
      }
      await page.click('[data-clean]')
      assert.deepEqual(await page.evaluate(() => [stage.state.redPhoto, stage.state.redPose, stage.state.bare]), ['N088', 'ring', true])
      assert.equal(await page.locator('.red-tools [aria-pressed=true]').count(), 3)
      await page.click('[data-locate]')
      assert.equal(await page.evaluate(() => stage.state.view), 'cockpit')
      await page.click('[data-locate]')
      await page.click('[data-row="0"]')
      assert.deepEqual(await page.evaluate(() => [stage.state.view, stage.state.red, stage.state.redPose, stage.state.bare]), ['red', 'first', 'ring', false])
      await page.click('[data-photo="N087"]')
      await page.click('[data-tilt="field"]')
      assert.deepEqual(await page.evaluate(() => [stage.state.redPhoto, stage.state.redPose]), ['N087', 'field'])
    }
    if (c.id === 'grey-skin') {
      await page.click('[data-bare]')
      assert.equal(await page.evaluate(() => stage.state.gouges), null)
      await page.click('[data-row="1"]')
      assert.equal(await page.evaluate(() => stage.state.gouges), 'refit')
      await page.click('[data-roof]')
      assert.equal(await page.evaluate(() => stage.state.view), 'cockpit')
      await page.click('[data-roof]')
      assert.equal(await page.evaluate(() => stage.state.view), 'gouges')
    }
  }
  await page.selectOption('#chapter-jump','field-check')
  await page.waitForURL(/story\/field-check$/)
  await page.waitForSelector('[data-field-view], .field-tools')
  assert.equal(await page.locator('#chapter-jump').inputValue(),'field-check')
  await visit('#/reproduce/J012')
  assert.equal(await page.locator('#column a[href="'+story.repository+'/releases/latest"]').count(),1)
  const requests=[]
  const capture=r=>requests.push(r.url())
  page.on('request',capture)
  const record=page.locator('[data-record-id]')
  assert.equal(await record.inputValue(),'J012')
  assert.equal(await page.locator('[data-record-id] option').count(),records.length)
  await page.fill('#find-record','no-matching-photograph')
  assert(await record.isDisabled())
  await page.fill('#find-record',records.find(r=>r.id==='J015').member)
  assert.equal(await record.inputValue(),'J015')
  for(const t of D.catalogue.tasks) {
    await page.selectOption('#test-id',t.task)
    const code=page.locator('[data-commands]')
    assert((await code.textContent()).endsWith(t.command))
    assert.equal(await record.inputValue(),t.sources[0])
    assert.equal(await page.locator('.repro-links a').first().getAttribute('href'),'#/story/'+t.note)
    assert.equal(await page.locator('.repro-links a').last().getAttribute('href'),t.table)
    if(['field','colour','spacing','layers','rim'].includes(t.task)){
      await page.check('[data-local]')
      assert(!(await code.textContent()).includes('--fetch'))
    }
  }
  await page.click('[data-copy]')
  await page.waitForFunction(()=>!!document.querySelector('.copy-commands span').textContent)
  await page.setInputFiles('#file-check','evidence/dsb33.jpg')
  await page.waitForFunction(()=>document.querySelector('[data-file-result]').textContent.includes('Exact match for B'))
  assert.equal(await record.inputValue(),'B')
  await page.click('[data-record] [data-find-id=DSB]')
  assert.equal(await record.inputValue(),'DSB')
  const changed=Buffer.from(bPhoto)
  changed[changed.length-1]^=1
  await page.setInputFiles('#file-check',{name:'test.jpg',mimeType:'image/jpeg',buffer:changed})
  await page.waitForFunction(()=>document.querySelector('[data-file-result]').textContent.includes('No exact match'))
  await page.setInputFiles('#file-check',{name:'tiny.jpg',mimeType:'image/jpeg',buffer:changed.subarray(0,2)})
  await page.waitForFunction(()=>document.querySelector('[data-file-result]').textContent.includes('byte count'))
  page.off('request',capture)
  assert.deepEqual(requests,[],'Reproduction tests must not make network requests')
  await visit('#/story/question'); await page.keyboard.press('ArrowRight'); await page.waitForTimeout(60)
  assert.equal(await heading(), D.story.chapters[1].title)
  const placed = Object.keys(D.sites).filter(k => D.sites[k].x)
  for (const k of placed) { await visit('#/openings/' + encodeURIComponent(k), 25); assert.equal(await heading(), D.names[k] || k); assert.equal(await page.evaluate(() => stage.state.select), k) }
  // Select an opening on the model itself.
  await visit('#/story/rim')
  // Picking uses the hit list built by the next canvas draw. Wait for the
  // new view to paint even when the software renderer is busy.
  await page.waitForFunction(() => stage.state.select === 'P10')
  await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))))
  const canvas = page.locator('#stage .marks')
  await canvas.hover()
  assert.equal(await canvas.evaluate(el => el.style.cursor), 'pointer')
  await canvas.click()
  await page.waitForURL(/openings\/P10$/, {timeout: 5000})
  assert.match(page.url(), /openings\/P10$/)
  await page.locator('[data-layer=rays]').check(); await page.locator('[data-pick=trial]').selectOption('Hide Roof'); await page.locator('[data-pick=model]').selectOption('parallel')
  assert.deepEqual(await page.evaluate(() => [stage.state.rays, stage.state.trial, stage.state.model]), [true, 'Hide Roof', 'parallel'])
  // Notes only: large viewers have their own checks.
  await page.route('**/*.html', r => /index\.html$/.test(r.request().url()) ? r.continue() : r.fulfill({body: '<p>viewer</p>', contentType: 'text/html'}))
  for (const s of D.studies) {
    await visit('#/study/' + s.id, 15); assert.equal(await heading(), s.title)
    assert(!/\u0001|\u0002|>undefined</.test(await page.locator('#column').innerHTML()), s.id)
  }
  await visit('#/studies'); await page.fill('#q', 'fastener'); assert(await page.locator('.study-row').count() > 3)
  await visit('#/questions/deformation'); assert.equal(await page.locator('.issue').count(), D.issues.filter(i => i.studies.includes('deformation')).length)
  await visit('#/extend'); assert.equal(await page.locator('.next li').count(), D.story.next.length)
  for (const width of [1280, 900, 390]) {
    await page.setViewportSize({width, height: 780})
    for (const h of ['overview','story/shared','study/shared','story/later','study/later','story/spacing','study/spacing','story/colour','study/colour','story/rear','study/rear','story/centres','study/centres','story/perspective','study/perspective','reproduce', 'study/reproduce','story/question','story/rim-check','study/rim-check','story/axis-check','study/axis-check','story/layer-check','study/layer-check','story/width-check','study/width-check','story/field-check','study/field-check','story/shape', 'story/grey-skin', 'study/grey-skin', 'story/roof-curvature', 'study/roof-curvature', 'story/red-strip', 'study/red-strip', 'story/nose-curve', 'study/nose-curve', 'story/paint-corner', 'study/paint-corner', 'story/strip-tilt', 'study/strip-tilt', 'story/ring-shift', 'study/ring-shift', 'openings/P10', 'studies', 'study/deformation', 'questions', 'extend']) { await visit('#/' + h, 80); assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), h + ' overflows at ' + width) }
  }
  for(const width of [390,320]){
    await page.setViewportSize({width,height:760})
    const toggle=page.locator('#sections-toggle')
    await toggle.click()
    assert.equal(await toggle.getAttribute('aria-expanded'),'true')
    assert(await page.locator('#sections').isVisible())
    await page.keyboard.press('Escape')
    assert.equal(await toggle.getAttribute('aria-expanded'),'false')
    await toggle.click()
    await page.click('header [data-tab=reproduce]')
    await page.waitForSelector('#find-record')
    assert.equal(await toggle.getAttribute('aria-expanded'),'false')
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await visit('#/story/question')
  }
  await page.goto('file://' + path.resolve('index.html') + '#native').catch(() => {}); await page.waitForURL(/photo-archive\.html#native$/)
  assert.deepEqual(errors, [])
  console.log(`Opened ${D.story.chapters.length} chapters, ${placed.length} openings and ${D.studies.length} studies at three widths`)
} finally { await browser.close() }
