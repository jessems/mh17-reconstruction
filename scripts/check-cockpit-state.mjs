import fs from 'node:fs'
import assert from 'node:assert/strict'
import vm from 'node:vm'
const load=p=>fs.readFileSync(p,'utf8'),folder='evidence/cockpit-state/'
const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const embedded=s=>decode(s.match(/id="cockpitState" hidden data-content="([^"]+)"/)[1])
const html=load('cockpit.html')
assert.equal(embedded(load('aircraft.html')),html)
assert.equal(embedded(decode(load('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1])),html)
assert(Buffer.byteLength(html)<512000)
const model=JSON.parse(load(folder+'model.json'))
const csv=k=>load(folder+k+'.csv').trim().split('\n').slice(1).map(r=>r.split(','))
for(const [part,count] of [['panel',13],['roof',11]]){
 const kept=Object.values(model[part]).filter(v=>v.keep)
 assert.equal(kept.length,count)
 for(const [tag,v] of Object.entries(model[part])){
  if(!v.keep)continue
  for(const [n,t] of Object.entries(v.test)){
   const pt=v.obs[n]
   assert(Math.abs(Math.hypot(t.xy[0]-pt[0],t.xy[1]-pt[1])-t.miss)<1e-5)
   const row=csv('transfer').find(a=>a[0]===part&&a[1]===n&&a[2]===(part==='panel'?'6':'3')&&a[3]==='3D affine'&&a[4]===tag)
   assert(Math.abs(+row[9]-t.miss)<1e-5)
  }
 }
}
for(const [part,n,lim,method,num,med,max] of csv('sensitivity')){
 const v=csv('transfer').filter(r=>r[0]===part&&r[1]===n&&r[2]===lim&&r[3]===method).map(r=>+r[9]).sort((a,b)=>a-b)
 assert.equal(v.length,+num);assert.equal(v.at(-1),+max)
 assert(Math.abs((v[Math.floor(v.length/2)]+v[Math.floor((v.length-1)/2)])/2-med)<.00001)
}
const trials=new Map()
for(const [p,n,m,t,c,area,,lo,mid,hi] of csv('slot')){
 const key=[p,m,t].join('/')
 if(!trials.has(key))trials.set(key,{})
 trials.get(key)[n]=+mid
 if(p==='013'&&m==='3'&&t==='10'){
  assert.equal(model.slot[n].count,+c);assert.equal(model.slot[n].area,+area)
  assert(Math.abs(model.slot[n].aligned[1]-mid)<1e-5)
 }
 assert(+lo<=+mid&&+mid<=+hi)
}
assert.equal(trials.size,36)
for(const {J007,J012,J015} of trials.values())assert(J007>J012&&J012>J015&&J007-J015>123&&J007-J015<184)
for(const r of csv('windows').filter(r=>r[2]==='0')){
 const p=model.windows[r[0]]
 const area=a=>Math.abs(a.reduce((s,[x,y],i)=>s+x*a[(i+1)%a.length][1]-y*a[(i+1)%a.length][0],0)/2)
 assert(Math.abs(area(p[r[1]+'Gap'])/area(p[r[1]+'Frame'])-r[5])<1e-5)
}
const ctx=new Proxy({},{get:()=> (...args)=>{for(const x of args)if(typeof x==='number')assert(Number.isFinite(x))}})
class El{
 constructor(){this.children=[];this.checked=true;this.attributes={};this.clientWidth=360;this.clientHeight=230}
 getContext(){return ctx}
 append(...xs){this.children.push(...xs)}
 add(x){this.children.push(x);if(!this.value)this.value=x.value}
 replaceChildren(){this.children=[];this.value=''}
 setAttribute(k,v){this.attributes[k]=v}
 decode(){return new Promise(()=>{})}
}
const nodes={}
const document={getElementById:id=>nodes[id]??=new El(),createElement:()=>new El()}
const scope=vm.createContext({document,window:{devicePixelRatio:2},atob,Image:El,Option:class{constructor(n,v){this.value=v}},ResizeObserver:class{observe(){}}})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],scope)
vm.runInContext('ready=true',scope)
let total=0
for(const [k,count] of Object.entries({windows:1,panel:2,roof:2,slot:4,oblique:2,plate:2})){
 nodes[k].onclick()
 for(const m of nodes.mark.children)for(const s of nodes.source.children){
  nodes.mark.value=m.value;nodes.source.value=s.value;nodes.pins.checked=++total%2===1
  nodes.source.onchange()
  assert.equal(nodes.pair.children.length,count)
  for(const id of ['stage','title','finding','result','note'])assert(nodes[id].textContent&&!/undefined|NaN/.test(nodes[id].textContent))
 }
 nodes.more.onclick();nodes.less.onclick();nodes.reset.onclick()
}
assert.equal(total,70)
console.log('Verified 2 embeds, 24 retained marks, all transfer summaries, window areas, 36 colour settings and 70 viewer configurations')

// Recompute residuals from the saved camera, reads and point positions.
const readJSON=name=>JSON.parse(load('evidence/'+name+'.json'))
const fit=readJSON('abc04/pose'),nose=readJSON('aircraft/cameras').nose
const cameras={...nose,ABC04:fit.camera},points=readJSON('aircraft/nose-points')
const projection=(k,p)=>{
 const cam=cameras[k],q=cam.M.map(row=>row.reduce((a,v,j)=>a+v*(j===3?1:p[j]),0))
 assert(q[2]>0&&cam.k===0)
 return cam.size.map((s,j)=>s/2+cam.focal*q[j]/q[2])
}
const near=(a,b,tol=1e-5)=>assert(Math.abs(a-b)<tol,`${a} vs ${b}`)
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
const table=name=>load('evidence/abc04/'+name+'.csv').trimEnd().split('\n').slice(1).map(row=>row.split(','))
const matches=table('pose-matches')
assert.equal(matches.length,223)
for(const [i,,,,x,y,u,v,e] of matches){
 const p=projection('ABC04',points[i-1].slice(1,4))
 near(dist(p,[u,v]),0)
 near(dist(p,[x,y]),+e)
}
for(const j of [8,13])assert.equal(matches.filter(r=>+r[j]<=4).length,197)
const extra=vm.runInContext('model.oblique',scope)
for(const [f,k,i,used,x,y,z,u,v,a,b,e] of table('window-guides')){
 const pt=(f==='prior'?model.guides.right:extra.right)[+i]
 near(dist(projection(k,pt),[u,v]),0)
 near(dist([a,b],[u,v]),+e)
 if(k==='D590'){assert.equal(used,'0');near(extra[f==='prior'?'before':'after'][i],+e)}
}
const plate=readJSON('nos-front/bulkhead')
assert.deepEqual(plate.camera,fit.camera)
assert.equal(plate.controls.length,13)
for(const k of ['ABC04','D609']){
 const bias=[0,1].map(i=>plate.controls.map(c=>c.fits[k].prediction[i]-c.obs[k][i]).sort((a,b)=>a-b)[6])
 for(const p of extra.plate){
  const d=p[k],uv=projection(k,plate.points.find(v=>v.name===p.name).fits[k].xyz)
  near(dist(uv,d.pred),0)
  near(dist(uv,d.pick),d.error)
  near(dist(uv.map((a,i)=>a-bias[i]),d.pick),d.miss)
  if(k==='ABC04'){near(dist(p.flat,d.pick),p.error);assert(p.error<6)}
 }
}
console.log('Verified ABC04 registration, frame predictions and both local offset checks')
