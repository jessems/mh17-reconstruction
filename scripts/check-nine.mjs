import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
const {createCanvas,loadImage}=createRequire(import.meta.url)('@napi-rs/canvas')
const read=f=>fs.readFileSync(f,'utf8')
const html=read('nine.html')
class El{
 constructor(){this.children=[];this.value='0'}
 append(...r){this.children.push(...r)}
 replaceChildren(...r){this.children=r}
 setAttribute(k,v){this[k]=v}
}
const nodes=Object.fromEntries(Array.from(html.matchAll(/ id="(\w+)"/g),m=>[m[1],new El()]))
const c=nodes.plot=createCanvas(720,380)
Object.assign(c,{clientWidth:720,clientHeight:380,setPointerCapture(){}})
const window={location:{hash:''},addEventListener(){},devicePixelRatio:1,scrollTo(){}}
const document={getElementById:id=>nodes[id],createElement:()=>new El()}
const env=vm.createContext({window,document,ResizeObserver:class{observe(){}}})
new vm.Script(html.split('<script>')[1].split('</script>')[0]).runInContext(env)
const save=name=>{if(process.env.STAGE_OUT)fs.writeFileSync(process.env.STAGE_OUT+'/'+name+'.png',c.toBuffer('image/png'))}
const pick=(id,i)=>nodes[id].children[i].onclick()
const model=JSON.parse(read('evidence/nine/model.json'))
assert.equal(nodes.rows.children.length,9)
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0)
const sub=(a,b)=>a.map((v,i)=>v-b[i])
const norm=a=>Math.hypot(...a)
for(const [i,h] of model.holes.entries()){
 pick('picks',i)
 save('nine'+i)
 for(let k=0;k<4;k++){
  pick('choices',k)
  const segment=h.sections[k]
  assert.equal(nodes.heading.textContent,segment?'Possible crossing':'This direction misses')
  if(segment)for(const pt of segment.ends){
   const a=k?h.axes[k-1]:h.d,v=sub(pt,k?h.centers[k-1]:h.c)
   assert(dot(v,h.n)<0)
   assert(Math.abs(norm(v)**2-dot(v,h.n)**2-dot(v,a)**2)<1e-6)
  }
 }
 pick('modes',1)
 assert(nodes.test.textContent.includes('J015'))
 pick('modes',2)
 for(let j=0;j<2;j++){
  pick('choices',j);assert(nodes.overlay.innerHTML.includes('circle'))
  if(!i)assert((await loadImage(nodes.photo.src)).width>0)
  pick('choices',2);assert.equal(nodes.overlay.innerHTML,'');pick('choices',2)
 }
 pick('modes',3);assert(nodes.stats.textContent.includes('Fastener'))
 save('control'+i)
 pick('modes',0);pick('choices',0)
}
for(const v of ['0','1','2']){
 nodes.sample.value=v;nodes.sample.onchange();assert(!nodes.bars.innerHTML.includes('NaN'))
}
for(const mode of ['edge','front','reset']){nodes[mode].onclick();save('nine'+mode)}
c.clientWidth=344;c.clientHeight=315;nodes.reset.onclick();save('nineMobile')
const fits=JSON.parse(read('evidence/nine/fits.json'))
for(const f of fits){
 const q=f.example
 assert(f.high-f.low<=.015)
 for(const [i,id] of f.ids.entries()){
  const h=model.holes.find(h=>h.id===id)
  const one=/^[012]$/.test(f.pick)
  const c=one?h.centers[+f.pick]:h.c
  const v=sub(q.slice(0,3),c.map(x=>x*q[3]))
  if(f.side)assert(f.side*dot(v,h.n)>0)
  const proj=sub(v,h.n.map(x=>x*dot(v,h.n)))
  const vectors=one?[h.axes[+f.pick]]:f.pick==='mean'?[h.d]:h.axes
  const e=Math.max(...vectors.map(a=>Math.acos(Math.min(1,Math.abs(dot(proj,a))/norm(proj)))*180/Math.PI))
  assert(Math.abs(e-f.errors[i])<1e-5&&e<f.high+.001)
 }
}
console.log('Nine openings, all choices, 2 rear images, 3 group comparisons and '+fits.length+' fit witnesses verified.')
