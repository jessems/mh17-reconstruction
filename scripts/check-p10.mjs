// Reproject both variants directly from the camera matrices and simulate the controls.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
import {createHash} from 'node:crypto'
const read=p=>fs.readFileSync(p,'utf8')
const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const tab=s=>decode(s.match(/id="reliefP10" hidden data-content="([^"]+)"/)[1])
const html=read('p10.html')
assert.equal(tab(read('aircraft.html')),html)
assert.equal(tab(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1])),html)
const script=html.split('<script>')[1].split('</script>')[0]
const {data,model,photos}=JSON.parse(script.match(/const \{data,model,photos\}=(.*)/)[1])
const table=(file)=>read('evidence/p10/'+file+'.csv').trim().split('\n').slice(1).map(s=>s.split(','))
for(const [id,,,,,hash] of table('sources')){
 const file=fs.readFileSync('evidence/p10/'+id+'.png')
 assert.equal(createHash('sha256').update(file).digest('hex'),hash)
 assert(file.equals(Buffer.from(photos[id].split(',')[1],'base64')))
}
const cams=JSON.parse(read('evidence/aircraft/cameras.json')).panel
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const norm=x=>Math.hypot(...x)
const diff=(a,b)=>a.map((v,j)=>v-b[j])
const cross=(a,b)=>a.map((_,i)=>a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3])
// Invert the first camera to recover the stored plane in the shared system.
// Local vertical is row x normal, so the reversed cross product is the front.
const T=model.context.transform,cam=cams.J007.M
const unpack=j=>[0,1,2].map(i=>cam.reduce((v,row,k)=>v+row[i]*(T[k][j]-(j===2?row[3]:0)),0))
const u=unpack(0),v=unpack(1),base=unpack(2),front=cross(v,u).map(x=>x/norm(u))
assert(Math.abs(dot(u,v))<1e-8&&Math.abs(norm(v)-norm(u))<1e-7)
const world=([x,y,z])=>base.map((a,i)=>a+x*u[i]+y*v[i]+z*front[i])
function pixel(n,xyz){
 const {M,k,focal}=cams[n]
 const [x,y,z]=M.map(row=>dot(row,[...xyz,1]))
 assert(z>0)
 const f=2.25*focal*(1+k*(x*x+y*y)/(z*z))/z
 return [x*f+2304-.5-data.crops[n][0],y*f+1296-.5-data.crops[n][1]]
}
const trial=model.example
for(const [k,p] of Object.entries(model.points)){
 const example=trial.positions[k]
 assert(Math.abs(dot(trial.axis,example)-trial.offset)<1e-7)
 for(const n of Object.keys(data.crops)){
  const pred=pixel(n,world(p.position))
  assert(norm(diff(pred,p.predicted[n]))<.0001)
  if(!data.views.includes(n))continue
  const read=data.marks[k][data.views.indexOf(n)]
  const fit=pixel(n,world(example))
  assert(norm(diff(fit,trial.pixels[k][n]))<.0001)
  assert(Math.max(...diff(fit,read).map(Math.abs))<4)
  assert(norm(diff(pred,read))<(n==='J014'?3.5:1.71))
 }
}
const assign=table('assignments'),triples=table('triples')
for(const [key,values] of Object.entries(model.counts)){
 const rows=assign.filter(r=>r[0]===key)
 assert.equal(triples.filter(r=>r[3]===key).length,125)
 assert.deepEqual([rows.length,rows.filter(r=>r[3]==='1').length,rows.filter(r=>r[4]==='1').length],values)
}
assert.equal(table('search').length,1550)
const prev=JSON.parse(read('src/cockpit-damage.json'))
for(const [j,n] of data.views.slice(0,3).entries()){
 const earlier=prev.tests.flap[j].map((v,i)=>v+prev.views[n][i]-data.crops[n][i])
 assert.deepEqual(model.overlap.flap[n],earlier)
}
const separation=(n)=>norm(diff(model.overlap.flap[n],data.marks.C[data.views.indexOf(n)]))
assert(separation('J007')>47 && separation('J015')<1.5)
assert(norm(diff(model.overlap.predicted.C,model.overlap.predicted.flap))<3)
const two=table('overlap').filter(r=>r[1]==='J007+J012'&&r[2]==='4')
assert.equal(two.length,2)
for(const r of two){
 assert(norm(diff(model.overlap.predicted[r[0]],r.slice(9,11).map(Number)))<1e-6)
 assert(r[0]==='C'?+r[4]>.18:+r[4]<0&&+r[5]>0)
}
const nodes={}
const ctx=new Proxy({},{get:()=> (...args)=>{for(const x of args)if(typeof x==='number')assert(Number.isFinite(x))}})
class El{
 constructor(){this.style={setProperty(){}};this.children=[];this.attributes={};this.parts={};this.clientWidth=380;this.clientHeight=255}
 getContext(){return ctx}
 append(...xs){this.children.push(...xs)}
 setAttribute(k,v){this.attributes[k]=v}
 querySelector(k){return this.parts[k]??=new El()}
 decode(){return new Promise(()=>{})}
}
for(const match of html.matchAll(/id="([^"]+)"/g))nodes[match[1]]=new El()
const document={getElementById:id=>nodes[id],createElement:()=>new El()}
nodes.mode.value='free';nodes.allow.value='2.5'
const scope=vm.createContext({window:{devicePixelRatio:2},document,Image:El,ResizeObserver:class{observe(){}}})
vm.runInContext(script,scope)
vm.runInContext('for(const v of views){v.im.naturalWidth=data.crops[v.n][2]-data.crops[v.n][0];v.im.naturalHeight=data.crops[v.n][3]-data.crops[v.n][1]}ready=true',scope)
let count=0
for(const mode of ['free','tilted'])for(const w of Object.keys(model.counts))for(const b of nodes.bars.children){
 nodes.mode.value=mode;nodes.allow.value=w
 for(const preset of ['angle','side','face']){
  nodes[preset].onclick();nodes.zoom.checked=!!(count%2);nodes.pins.checked=!!(count%3)
  b.onclick()
  for(const id of ['feature','bound','modelNote','photoNote'])assert(!/undefined|NaN/.test(nodes[id].textContent))
  count++
 }
}
console.log('Verified 8 P10 crops, both embedded tabs, 40 three-view predictions, 20 tilted-plane readings and '+count+' simulated viewer states')
