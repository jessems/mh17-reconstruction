import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {closest} from '../src/line-fit.mjs'
const {createCanvas}=createRequire(import.meta.url)('@napi-rs/canvas')
const html=fs.readFileSync('convergence.html','utf8')
const {results,rows}=JSON.parse(fs.readFileSync('evidence/nine/convergence.json'))
const sub=(a,b)=>a.map((x,i)=>x-b[i]),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
assert.equal(rows.length,27)
for(const tilt of [0,15,-50,75,'free']){
 const r=closest(rows,tilt==='free'?0:tilt,tilt==='free')
 const gradient=[0,0,0]
 for(const l of r.lines){
  const d=sub(r.point,l.foot)
  assert(Math.abs(dot(d,l.v))<1e-8)
  assert(Math.abs(dot(l.b,l.v))<1e-8)
  if(tilt==='free')assert(Math.abs(Math.abs(dot(d,l.b))-l.miss)<1e-8)
  d.forEach((v,i)=>gradient[i]+=v)
 }
 assert(Math.hypot(...gradient)<1e-8)
}
class Element{
 constructor(){this.children=[];this.style={setProperty(){}}}
 append(...s){this.children.push(...s)}
 replaceChildren(...s){this.children=s}
 prepend(...s){this.children.unshift(...s)}
 setAttribute(k,v){this[k]=v}
}
const nodes=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],new Element()]))
const get=k=>nodes[k],queue=[]
nodes.sample.value='all';nodes.tilt.value=0;nodes.hiddenLines.checked=true
const c=nodes.plane=createCanvas(800,485)
Object.assign(c,{clientWidth:800,clientHeight:485,setPointerCapture(){},addEventListener(){}})
const document={getElementById:get,createElement:n=>n==='canvas'?createCanvas(1,1):new Element()}
const window={devicePixelRatio:1}
const ctx=vm.createContext({window,document,atob,requestAnimationFrame:f=>queue.push(f),ResizeObserver:class{observe(){}}})
new vm.Script(html.split('<script>')[1].split('</script>')[0]).runInContext(ctx)
function draw(label){
 while(queue.length)queue.shift()()
 if(label&&process.env.STAGE_OUT)fs.writeFileSync(process.env.STAGE_OUT+'/con'+label+'.png',c.toBuffer('image/png'))
}
draw('start')
assert.equal(get('point').textContent,'V1')
assert.equal(get('rms').textContent,'10.2 cm')
assert.equal(get('worst').textContent,'20.2 cm')
for(let i=0;i<5;i++){get('views').children[i].onclick();draw(i+'')}
nodes.reset.onclick()
for(const r of results){
 nodes.sample.value=r.set
 nodes.free.checked=r.tilt==='free'
 nodes.tilt.value=nodes.free.checked?0:r.tilt
 nodes.tilt.oninput()
 assert.equal(get('rms').textContent,(r.rms*100).toFixed(1)+' cm')
}
nodes.gaps.checked=true;nodes.gaps.onchange();draw('free')
nodes.reset.onclick()
nodes.gaps.checked=true;nodes.gaps.onchange();draw('gaps')
for(let i=1;i<=8;i++)nodes.groups.children[i].onclick()
assert.equal(nodes.rms.textContent,'—')
nodes.groups.children[0].onclick()
nodes.hiddenLines.checked=false;nodes.hiddenLines.onchange()
c.onpointerdown({clientX:0,clientY:0});c.onpointermove({clientX:391,clientY:0});c.onpointerup({clientX:391,clientY:0});draw('back')
nodes.reset.onclick();nodes.views.children[2].onclick();c.clientWidth=350;c.clientHeight=325;window.devicePixelRatio=1.7;draw('mobile')
console.log('Verified fit, residuals, 30 scenarios, five cameras and controls.')
