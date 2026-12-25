import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
const {checks,models,section,lerp,landmarks,axes,angle,station,plate,pane}=vm.runInNewContext(
  'const twoView='+fs.readFileSync('src/estimate.json','utf8')+';\nconst profile='+fs.readFileSync('src/profile.json','utf8')+';\n'+fs.readFileSync('src/model.js','utf8')+
  ';({checks,models,section,lerp,landmarks,axes:rulerAxes,angle,station,plate:panelPixels,pane:panePixels})')
assert(Math.abs(station(655)-station(236.5)-10.6299)<1e-8)
assert.equal(landmarks.length,plate.length+pane.length)
const csv=['source_figure,pixel_x,pixel_y,approx_model_x_m,approx_model_y_m,approx_model_z_m']
landmarks.forEach(([x,y,z],i)=>{
 const [c,r]=section(x)
 assert(Math.abs(Math.hypot(y,z-c)-r)<1e-7)
 csv.push([i<plate.length?12:11,...[...plate,...pane][i],...[x,y,z].map(n=>n.toFixed(3))].join(','))
})
fs.writeFileSync('landmarks.csv',csv.join('\n')+'\n')
function clear(p,s,factor,steps){
  for(let i=1;i<steps;i++){
    const [x,y,z]=lerp(p,s,i/steps)
    if(x<=0)break
    const [c,r]=section(x)
    if(Math.hypot(y/factor,z-c)<r-1e-7)return false
  }
  return true
}
for(let i=0;i<models.length;i++){
 const [name,[x,y,z]]=models[i]
 const sites=[[x,y,z],[x,-y,z],[x,y,-z]]
 const tests=[1,.9,1.1].map(f=>sites.map((s,j)=>landmarks.filter(([a,b,c],k)=>{
   const result=clear([a,b*f,c],s,f,1024)
   if(f===1)assert.equal(result,checks[i][j][k])
   return result
 }).length))
 console.log(name,'estimate / mirror Y / mirror Z. Width 100%, 90%, 110%',tests)
}
const ranges=axes.map(([p,q])=>{
 const list=Array.from({length:16},(_,i)=>angle([[p[0]+(i&1?4:-4),p[1]+(i&2?4:-4)],[q[0]+(i&4?4:-4),q[1]+(i&8?4:-4)]]))
 return [Math.min(...list),Math.max(...list)]
})
console.log('Image angle spread, four-pixel endpoint perturbation, degrees',ranges[0][0]-ranges[1][1],ranges[0][1]-ranges[1][0])
const raw=fs.readFileSync('MH17.glb')
assert.equal(raw.readUInt32LE(8),raw.length)
const g=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)))
console.log('GLB meshes',g.meshes.length)
assert.equal(g.buffers[0].byteLength+28+raw.readUInt32LE(12),raw.length)
// Compare every viewer correspondence, location, residual and spread with NumPy.
const fits=vm.runInNewContext(
  'const twoView='+fs.readFileSync('src/estimate.json','utf8')+';\nconst profile='+fs.readFileSync('src/profile.json','utf8')+
  ';\nconst tracks='+fs.readFileSync('src/tracks.json','utf8')+';\n'+fs.readFileSync('src/model.js','utf8')+'\n'+fs.readFileSync('src/lines.js','utf8')+'\ncombinations')
const records=fs.readFileSync('assignments.csv','utf8').trim().split(/\r?\n/).slice(1)
assert.equal(records.length,720)
assert.equal(fits.length,720)
for(const [i,f] of fits.entries()){
  const row=records[i].split(',')
  assert.equal(f.order.map(j=>'S'+(j+1)).join(','),row.slice(1,7).join(','))
  const numbers=[f.rowRMS,...f.point,f.rms,...f.axes.map(a=>a.miss),...f.widths]
  assert.equal(numbers.length,row.length-7)
  numbers.forEach((n,k)=>assert(Math.abs(n-Number(row[7+k]))<1e-5))
  assert(f.axes.every(a=>a.t>0))
}
console.log('Verified all 720 trajectory fits against Python')

// Validate the published image inputs, geometry sweep, and live order test.
const rec=JSON.parse(fs.readFileSync('src/recorder.json','utf8'))
const {createHash}=await import('node:crypto')
const source=name=>fs.readFileSync('src/'+name,'utf8')
const probe=vm.runInNewContext(
 'const twoView='+source('estimate.json')+';\nconst profile='+source('profile.json')+';\n'+source('model.js')+
 '\nconst tracks='+source('tracks.json')+';\n'+source('lines.js')+
 '\nconst link=()=>"";\n'+source('recorder.js')+'\narrivalTest')
const recordsOf=path=>fs.readFileSync(path,'utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(','))
const markers=recordsOf('recorder-markers.csv')
assert.equal(markers.length,180)
assert.equal(markers.filter(r=>r.at(-1)==='1').length,118)
assert.equal(markers.filter(r=>r.at(-1)==='').length,12)
const grid=recordsOf('recorder-geometry.csv')
assert.equal(grid.length,2835)
const html=fs.readFileSync('photo-archive.html','utf8')
for(const image of rec.images){
 const jpg=fs.readFileSync('evidence/cvr/dsb'+image.channel+'.jpg')
 assert.equal(createHash('sha256').update(jpg).digest('hex'),image.sha256)
 assert(html.includes(jpg.toString('base64')))
}
assert.deepEqual(rec.images.map(x=>x.mark-x.ref),[-18.5,-18,-16.5,-14.5])
assert.deepEqual(rec.sources.six,JSON.parse(source('tracks.json')).point)
assert.deepEqual(rec.sources.nlr,Array.from(models.find(([name])=>name==='NLR')[1]))
for(const [key,...tail] of grid){
 const [b,a,h,x,z,...v]=tail.map(Number)
 const point=rec.sources[key]
 const mic=[[x,0,z+h],[x,-a,z],[x,a,z],[x+b,0,z]]
 const d=mic.map(p=>Math.hypot(...p.map((q,i)=>q-point[i])))
 d.forEach((q,i)=>assert(Math.abs(q-v[i])<1e-7))
 const margin=Math.min(d[2]-Math.max(d[0],d[1]),d[3]-d[2])
 assert.equal(margin>1e-9,Boolean(v[6]))
 assert(Math.abs(margin-v[4])<1e-7)
 assert(Math.abs(Math.abs(d[0]-d[1])-v[5])<1e-7)
 if(a===.6&&h===.6&&x===3&&z===1.2){
  const result=probe(point,b,0)
  assert.equal(result.robust,Boolean(v[6]))
  assert.equal(result.possible,result.robust)
  assert(Math.abs(result.margin*.34-margin)<1e-8)
 }
}
assert(probe(rec.sources.six,1,.29).robust&&!probe(rec.sources.six,1,.30).robust)
assert(probe(rec.sources.nlr,1,.46).robust&&!probe(rec.sources.nlr,1,.47).robust)
assert(!probe(rec.sources.right,1,0).possible)
assert(probe(rec.sources.inside,1,0).robust)
const cases=JSON.parse(source('issues.json'))
const log=fs.readFileSync('INCONSISTENCIES.md','utf8')
assert(cases.every(row=>log.includes(row.id)&&html.includes(row.title)))
console.log('Verified recorder plots, 180 marker settings, 2835 geometry trials and '+cases.length+' discrepancy entries')

// Recompute every photograph prediction directly from the saved matrix.
const photo=JSON.parse(source('photo.json'))
assert.deepEqual(photo.images.map(im=>im.id),['010','dsb33'])
for(const {id,sha256} of photo.images){
 const bytes=fs.readFileSync('evidence/'+id+'.jpg')
 assert.equal(createHash('sha256').update(bytes).digest('hex'),sha256)
 assert(html.includes(bytes.toString('base64')))
}
const rowsPhoto=recordsOf('photo-matches.csv'),countsPhoto=recordsOf('photo-contrast.csv')
assert.equal(photo.controls.length,13)
assert.equal(photo.checks.length,14)
assert.equal(rowsPhoto.length,27)
assert.equal(countsPhoto.length,126)
const errors=[]
const xyproj=(matrix,[x,y])=>{
 const [u,v,d]=matrix.map(([a,b,c])=>a*x+b*y+c)
 return [u/d,v/d]
}
for(const [i,record] of [...photo.controls,...photo.checks].entries()){
 const {a,b,id}=record
 const row=rowsPhoto[i],p=xyproj(photo.h,a)
 assert.equal(row[0],id)
 assert.deepEqual(row.slice(2,6).map(Number),[...a,...b])
 const dist=q=>Math.hypot(q[0]-b[0],q[1]-b[1])
 for(const [val,ix] of [[p[0],6],[p[1],7],[dist(p),8],[dist(xyproj(photo.affine,a)),9]])
  assert(Math.abs(val-Number(row[ix]))<.000051)
 if(id.startsWith('P')){
   errors.push(dist(p))
   const readings=countsPhoto.filter(r=>r[0]===id)
   assert.equal(readings.length,9)
   assert.deepEqual(readings.find(r=>r[1]==='12'&&r[2]==='55').slice(3).map(Number),record.dark)
 }
}
errors.sort((a,b)=>a-b)
assert(Math.abs((errors[6]+errors[7])/2-photo.test.median)<1e-8)
assert(Math.abs(errors.at(-1)-photo.test.worst)<1e-8)
assert(countsPhoto.filter(r=>r[0]==='P11').every(row=>Number(row[3])>0&&Number(row[4])===0))
assert(!/twoView|tracks\.|recorder\.|sourcePosition|fitNow|models\[/.test(source('photographs.js')))
console.log('Verified both original photograph hashes, 27 reprojections, 126 contrast checks and figure isolation')

const studies=JSON.parse(source('layers.json'))
assert.deepEqual(studies.verifiedPaths,[])
assert.equal(recordsOf('layer-tests.csv').length,24)
assert.equal(recordsOf('layer-field.csv').length,54)
assert.equal(recordsOf('layer-points.csv').length,23)
for(const f of ['nlr-020-70.jpg','frame-g.png','field.jpg','dsb-122-602.jpg','nlr-017-50.jpg']){
 assert(html.includes(fs.readFileSync('evidence/layers/'+f).toString('base64')))
}
assert(html.includes(source('layers.json'))&&html.includes(source('layer-readings.json')))
assert(!/twoView|tracks\.|recorder\.|sourcePosition|fitNow|models\[/.test(source('layers.js')))
console.log('Verified photo layers, all 12 frame combinations, third-view records and empty physical path list')

for(const f of ['frame-15904','donetsk-110-copy','donetsk-115-copy','sky-3569611']){
  assert(html.includes(fs.readFileSync('evidence/outside/'+f+'.jpg').toString('base64')))
}
const outsideRows=recordsOf('outside-matches.csv')
for(const [pair,total,accepted] of [['HF',57,32],['HG',51,16],['JA',90,67],['JC',99,25],['SA',101,67],['SC',100,63],['KA',14,4],['KC',22,5],['KJ',18,4]]){
  const rows=outsideRows.filter(r=>r[0]+r[1]===pair)
  assert.equal(rows.length,total)
  const kept=rows.filter(r=>Number(r[7]))
  assert.equal(kept.length,accepted)
  assert(kept.every(r=>Number(r[6])<=4))
}
console.log('Verified the four outside images and nine correspondence checks')

const pathData=JSON.parse(source('paths.json'))
for(const id of [...Object.keys(pathData.ids),'registered']){
  const picture=fs.readFileSync('evidence/paths/'+id+'.jpg')
  assert(html.includes(picture.toString('base64')))
}
assert(html.includes(source('path-readings.json')))
for(const file of ['reverse-readings.json','reverse.json'])assert(html.includes(source(file).trim()))
assert(html.includes(source('row-test.json').trim()))
assert(html.includes(source('streak.json').trim()))
assert(html.includes('value="streak"')&&html.includes('value="gaps"'))
for(const id of Object.keys(JSON.parse(source('streak.json')))){
  assert(html.includes(fs.readFileSync('evidence/paths/'+id+'-streak.png').toString('base64')))
}
for(const [table,count] of Object.entries({peaks:401,profiles:516,lines:51,slack:612,search:540,alignment:10,height:405,runs:10})){
  assert.equal(recordsOf('streak-'+table+'.csv').length,count)
}
assert(html.includes('value="rows"'))
for(const [table,count] of Object.entries({checks:120,offsets:2904,omissions:20,rear:12,search:96,sites:68,withheld:456})){
  assert.equal(recordsOf('row-'+table+'.csv').length,count)
}
assert.equal(Object.keys(pathData.ids).length,14)
for(const file of ['native.json','fourth.json'])assert(html.includes(source(file).trim()))
assert(html.includes('value="native"')&&html.includes('id="nativeRow"'))
for(const id of ['J007','J008','J012','J015','gap']){
  assert(html.includes(fs.readFileSync('evidence/native/'+id+'-detail.png').toString('base64')))
}
for(const [table,count] of Object.entries({sources:4,resize:24,profiles:42,peaks:194,triples:300,pairs:10,fits:24,fourth:10,matches:512})){
  assert.equal(recordsOf('native-'+table+'.csv').length,count)
}
assert(html.includes(source('relief.json').trim()))
assert(html.includes('value="relief"')&&html.includes('id="reliefMode"'))
for(const [table,count] of Object.entries({planes:272,checks:232,edges:480,dark:1352})){
  assert.equal(recordsOf('relief-'+table+'.csv').length,count)
}
assert(html.includes(source('three.json').trim()))
assert(html.includes('value="three"')&&html.includes('id="threeTarget"'))
for(const [table,count] of Object.entries({detections:216,cameras:24,training:414,checks:480,shifts:162,lines:96,extension:72,triples:992})){
  assert.equal(recordsOf('three-'+table+'.csv').length,count)
}
assert(html.includes(source('gap.json').trim()))
assert(html.includes('value="gap"')&&html.includes('id="gapRow"'))
assert(html.includes(fs.readFileSync('evidence/paths/J015-gap.png').toString('base64')))
for(const [table,count] of Object.entries({pixels:140,models:15,matches:1582,locations:48,controls:90,bounds:39,fits:36})){
  assert.equal(recordsOf('gap-'+table+'.csv').length,count)
}
assert.equal(recordsOf('reverse-screen.csv').length,620)
assert.equal(recordsOf('reverse-controls.csv').length,434)
assert.equal(recordsOf('reverse-light.csv').length,56)
assert.equal(recordsOf('reverse-fits.csv').length,31)
for(const [name,fit] of Object.entries(pathData.fits)){
  const rows=recordsOf('path-matches.csv').filter(r=>r[0]===name)
  assert.equal(rows.length,fit.pairs)
  assert.equal(rows.filter(r=>r[5]==='1').length,fit.kept)
}
assert.equal(recordsOf('path-strip.csv').length,12)
assert.equal(recordsOf('path-screen.csv').length,1936)
assert.equal(recordsOf('path-grid.csv').length,180)
assert(!/twoView|tracks\.|recorder\.|sourcePosition|fitNow|models\[/.test(source('paths.js')+source('streak.js')+source('gap.js')+source('three.js')+source('relief.js')+source('native.js')))
console.log('Verified new Flickr photographs, comparisons and viewer inputs')
