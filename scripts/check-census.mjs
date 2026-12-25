import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {closest} from '../src/line-fit.mjs'
const {createCanvas}=createRequire(import.meta.url)('@napi-rs/canvas')
const read=p=>fs.readFileSync(p,'utf8')
const data=JSON.parse(read('evidence/census/data.json'))
const fit=JSON.parse(read('evidence/census/convergence.json'))
const html=read('expanded.html')
const scene=JSON.parse(html.split('const DATA=')[1].split(';\n')[0])
assert.equal(scene.openings.length,17)
assert.equal(scene.extra.length,23)
assert.equal(fit.placed.length,40)
const tiles=[]
for(const r of data.rows)for(const [v,m] of Object.entries(r.measure)){
 const q=data.sources[v]
 const [x,y,w]=m.box
 assert(x>=0&&y>=0&&x+w<=q.width&&y+w<=q.height)
 assert(fs.existsSync('evidence/census/'+v+'.webp'))
 tiles.push(m.tile)
}
assert.deepEqual(tiles.sort((a,b)=>a-b),Array.from({length:644},(_,i)=>i))
assert.deepEqual([...new Set(data.rows.filter(r=>+r.area>0).map(r=>+r.area))].sort((a,b)=>a-b),Array.from({length:13},(_,i)=>i+1))
for(const f of fit.results){
 const sample=scene.openings.filter(o=>f.ids.includes(o.id)).flatMap((o,index)=>(f.mode==='means'?[o.vectors[3]]:o.vectors.slice(0,3)).map(a=>({p:f.mode==='beforeContact'?fit.placed.find(t=>t.id===o.id).raw:o.p,n:o.n,a,index})))
 const res=closest(sample,0,f.mode==='free')
 assert(Math.abs(res.rms-f.rms)<1e-8)
 for(const l of res.lines)assert(Math.abs(l.v.reduce((sum,x,i)=>sum+x*(res.point[i]-l.foot[i]),0))<1e-8)
}
class El{
 constructor(){this.children=[];this.style={setProperty(){}}}
 append(...s){this.children.push(...s)}
 replaceChildren(...s){this.children=s}
 prepend(...s){this.children.unshift(...s)}
 setAttribute(k,v){this[k]=v}
}
function run(page){
 const nodes=Object.fromEntries([...page.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],new El()]))
 const queue=[],c=createCanvas(810,485)
 if(nodes.plane){
  nodes.sample.value='all';nodes.tilt.value=0;nodes.hiddenLines.checked=true
  nodes.plane=c;Object.assign(c,{clientWidth:810,clientHeight:485,setPointerCapture(){},addEventListener(){}})
 }
 const document={getElementById:k=>nodes[k],createElement:n=>n==='canvas'?createCanvas(1,1):new El(),createElementNS:()=>new El()}
 const ctx=vm.createContext({window:{devicePixelRatio:1},document,atob,location:{hash:'',href:'file:'},Option:class{},requestAnimationFrame:f=>queue.push(f),ResizeObserver:class{observe(){}}})
 new vm.Script(page.split('<script>')[1].split('</script>')[0]).runInContext(ctx)
 function draw(){while(queue.length)queue.shift()()}
 draw()
 if(nodes.plane){
  assert.equal(nodes.rms.textContent,'20.0 cm')
  if(process.env.STAGE_OUT)fs.writeFileSync(process.env.STAGE_OUT+'/expanded.png',c.toBuffer('image/png'))
  for(const [i,expected] of ['10.2 cm','11.3 cm','20.9 cm','15.0 cm'].entries()){
   nodes.presets.children[i].onclick();draw();assert.equal(nodes.rms.textContent,expected)
  }
  nodes.others.checked=true;nodes.others.onchange();nodes.groups.children[0].onclick()
  nodes.free.checked=true;nodes.free.onchange();draw();assert.equal(nodes.rms.textContent,'19.6 cm')
  for(const b of nodes.views.children){b.onclick();draw()}
 }else{
  for(const r of data.rows){
   ctx.location.hash='#'+r.id;ctx.window.onhashchange()
   assert(nodes.id.textContent.startsWith(r.id+' ·'))
   for(const b of nodes.film.children)b.onclick()
   assert.equal(nodes.film.children.length,Object.keys(r.pts).length)
  }
  nodes.kind.value='axis';nodes.kind.onchange();assert.equal(nodes.pick.children.length,17)
  nodes.toggle.onclick();nodes.zoom.onclick();nodes.next.onclick();nodes.prev.onclick()
  nodes.query.value='nonexistent';nodes.query.oninput();assert.equal(nodes.pick.children.length,0)
 }
}
run(html);run(read('census.html'))
console.log('Passed 325 records, 644 crops, 13 prior areas, 20 fit scenarios, 5 views and interactive controls.')
