// Re-evaluate the native grayscale paths and camera projections without Python or OpenCV.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
import {createHash} from 'node:crypto'
const read=f=>fs.readFileSync(f,'utf8'),folder='evidence/fractures/'
const csv=id=>read(folder+id+'.csv').trimEnd().split('\n').slice(1).map(r=>r.split(','))
const load=f=>JSON.parse(read(f+'.json'))
const s=load('src/fractures'),m=load(folder+'model'),cams=load('evidence/aircraft/cameras').panel
const html=read('fractures.html'),decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const embedded=s=>decode(s.match(/id="breaks" hidden data-content="([^"]+)"/)[1])
assert.equal(embedded(read('aircraft.html')),html)
assert.equal(embedded(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1])),html)
assert(Buffer.byteLength(html)<512000)
for(const [name,path,box,digest,src,orig] of csv('sources')){
 assert.equal(createHash('sha256').update(fs.readFileSync(path)).digest('hex'),digest)
 assert.equal(s.boxes[name].join(' '),box)
 if(name.startsWith('J')){
  const camera=cams[name.split('-')[0]]
  assert.equal(camera.source,src)
  assert.equal(camera.sourceHash,orig)
 }
}
const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
function project(n,p){
 const c=cams[n]
 const [x,y,z]=c.M.map(row=>row.reduce((sum,a,i)=>sum+a*(i===3?1:p[i]),0))
 const f=c.focal*(1+c.k*(x*x+y*y)/(z*z))/z
 return [(x*f+1024)*2.25-.5,(y*f+576)*2.25-.5]
}
for(const [k,q] of Object.entries(m.points)){
 const errors=s.fit.map((n,i)=>dist(project(n,q.x),s.observations[k][i]))
 assert(Math.abs(q.err-Math.max(...errors))<.0001)
 assert(dist(project('J008',q.x),q.pred)<.0001)
}
let count=0
for(const [key,values] of Object.entries(m.common))for(const [i,t] of values.entries()){
 const errors=t.points.map((p,j)=>dist(p,project(s.fit[j],t.x)))
 assert(Math.abs(Math.max(...errors)-t.error)<.0001)
 const row=csv('alignment').find(r=>r[0]==='none'&&r[1]===key+'_'+[2,4,8,12][i])
 assert(Math.abs(dist(t.transfer.pred,t.points[1])-Number(row.at(-1)))<.0001)
 if(t.error>10)count++
}
assert.equal(count,14)
assert.equal(m.common.straight4[0].error.toFixed(2),'0.46')
assert.equal(m.common.bent8[1].transfer.error.toFixed(2),'42.09')
assert.equal(m.common.bent8[1].error.toFixed(2),'11.57')
assert.equal(m.circle[4].toFixed(1),'88.9')
assert.equal(m.angles.length,6)
assert(m.angles.every(row=>row.at(-1)>37&&row.at(-1)<54))
let tests=0
for(const [n,t] of Object.entries(m.paths)){
 const {origin,size:[w,h],data}=t.gray,px=Buffer.from(data,'base64')
 assert.equal(px.length,w*h)
 const idx=([x,y])=>(y-origin[1])*w+x-origin[0]
 const a=idx(s.bridges[n][0]),b=idx(s.bridges[n].at(-1))
 assert.deepEqual([px[a],px[b]],t.ends)
 for(const [key,levels] of Object.entries(t.scores)){
  const p=s.bridges[n],route=key.startsWith('bent')?p:[p[0],p.at(-1)]
  const distance=Float64Array.from(px,(_,j)=>{
   const x=j%w+origin[0],y=Math.floor(j/w)+origin[1]
   return Math.min(...route.slice(1).map(([u,v],k)=>{
    const [ax,ay]=route[k],dx=u-ax,dy=v-ay
    const t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
    return Math.hypot(x-ax-t*dx,y-ay-t*dy)
   }))
  })
  for(const [i,cut] of levels.entries()){
   const radius=[2,4,8,12][i]
   function joins(level,extra=-1){
    const seen=new Uint8Array(w*h),queue=[a]
    const allowed=j=>(px[j]<=level||j===extra)&&distance[j]<=radius+1e-7
    if(!allowed(a))return false
    seen[a]=1
    for(let k=0;k<queue.length;k++){
     const j=queue[k]
     if(j===b)return true
     for(let u=-1;u<=1;u++)for(let v=-1;v<=1;v++){
      if(key.endsWith('4')&&u*v)continue
      if(j%w+u<0||j%w+u>=w)continue
      const l=j+u+w*v
      if(l>=0&&l<w*h&&!seen[l]&&allowed(l)){seen[l]=1;queue.push(l)}
     }
    }
    return false
   }
   assert(joins(cut)&&!joins(cut-1),n+key+i)
   for(const q of t.crossings[key][i])assert(joins(cut-1,idx(q))&&px[idx(q)]===cut)
   tests++
  }
 }
}
assert.equal(tests,128)
const ctx=new Proxy({},{get:()=> (...args)=>{for(const x of args)if(typeof x==='number')assert(Number.isFinite(x))}})
class El{
 constructor(){this.children=[];this.style={}}
 getContext(){return ctx}
 append(...xs){this.children.push(...xs)}
 add(x){this.children.push(x);if(!this.value)this.value=x.value}
 replaceChildren(){this.children=[];this.value=''}
 setAttribute(k,v){this[k]=v}
 decode(){return new Promise(()=>{})}
 setPointerCapture(){}
}
const nodes={},document={getElementById:id=>nodes[id]??=new El(),createElement:()=>new El()}
for(const k of ['guides','diagonal'])document.getElementById(k).checked=true
for(const [k,v] of Object.entries({shape:'bent',radius:'1',percent:'50',zoom:'1.45'}))document.getElementById(k).value=v
const scope=vm.createContext({document,atob,Image:El,Option:class{constructor(n,v){this.value=v}}})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],scope)
vm.runInContext('ready=true',scope)
assert.equal(JSON.stringify(vm.runInContext('M',scope)),JSON.stringify({...m,study:s}))
nodes.exception.onclick();assert.match(nodes.result.textContent,/0\.46/)
nodes.main.onclick();assert.match(nodes.result.textContent,/11\.57/)
const bars=nodes.bars.children.filter(x=>x.onclick)
assert.equal(bars.length,16)
for(const b of bars)b.onclick()
nodes.main.onclick()
let states=0
for(const mode of ['link','cap','roof','orbit']){
 nodes[mode].onclick()
 for(const mark of mode==='orbit'?nodes.mark.children:[null])for(const opt of nodes.other.children){
  if(mark)nodes.mark.value=mark.value
  nodes.other.value=opt.value
  nodes.mask.checked=true
  nodes.other.onchange()
  nodes.guides.checked=!nodes.guides.checked;nodes.guides.onchange()
  for(const id of ['question','result','why','key','infoA','infoB'])assert(nodes[id].textContent&&!/undefined|NaN/.test(nodes[id].textContent))
  states++
 }
}
nodes.left.onpointerdown({clientX:0,clientY:0})
nodes.left.onpointermove({clientX:70,clientY:14})
nodes.left.onpointerup()
nodes.reset.onclick()
console.log('Verified both embeds, 14 source crops, 128 connectivity tests, 16 paired fits and',states,'viewer states')
