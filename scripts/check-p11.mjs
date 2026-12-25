// Cross-check 3D half-space limits against independent 2D clipping in the viewer.
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'

const read=f=>fs.readFileSync(f,'utf8')
const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const page=read('p11.html'),script=page.split('<script>')[1].split('</script>')[0]
const tab=content=>decode(content.match(/id="aperture" hidden data-content="([^"]+)"/)[1])
assert.equal(tab(read('aircraft.html')),page)
assert.equal(tab(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1])),page)
const csv=name=>read('evidence/p11/'+name+'.csv').trim().split('\n').slice(1).map(row=>row.split(','))
const nodes={}
const ctx=new Proxy({},{get:()=> (...args)=>{for(const v of args)if(typeof v==='number')assert(Number.isFinite(v))}})
class Element{
 constructor(){this.clientWidth=350;this.clientHeight=242;this.classList={toggle(){}}}
 getContext(){return ctx}
 append(){} setPointerCapture(){}
}
for(const m of page.matchAll(/id="([^"]+)"/g))nodes[m[1]]=new Element()
for(const [key,value] of Object.entries({use:'012',depth:'0.13',layer:'outlines',width:'2.5'}))nodes[key].value=value
const document={getElementById:id=>nodes[id],createElement:()=>new Element()}
const scope=vm.createContext({window:{devicePixelRatio:2},document,Image:Element,ResizeObserver:class{observe(){}}})
const run=js=>vm.runInContext(js,scope)
run(script)
for(const [name,path,,,,,hash] of csv('sources')){
 assert.equal(createHash('sha256').update(fs.readFileSync(path)).digest('hex'),hash)
 const encoded=run('photos['+JSON.stringify(name)+']').split(',')[1]
 assert(Buffer.from(encoded,'base64').equals(fs.readFileSync('evidence/p11/'+name+'.png')))
}
const distance=run(`(set,w)=>{
 const rays=set.split('+').map(n=>M.rays[w][n])
 let a=0,b=3
 for(let i=0;i<30;i++){
  const z=(a+b)/2
  if(area(rays.map(q=>section(q,z)).reduce(intersect))>1e-13)a=z
  else b=z
 }
 return a
}`)
for(const [set,w,maximum] of csv('overlap'))assert(Math.abs(distance(set,w)-maximum)<.00002,set+' @ '+w)
for(const use of ['012','01','02','12'])for(const w of ['0','2.5','3','4','10']){
 nodes.use.value=use;nodes.width.value=w;nodes.depth.value=0
 nodes.width.onchange();assert.equal(nodes.shared.textContent,'Overlap')
 nodes.beyond.onclick();assert.equal(nodes.shared.textContent,'No overlap')
 for(const layer of ['spots','green','plain','outlines']){
  nodes.layer.value=layer;nodes.layer.onchange()
  assert(!/undefined|NaN/.test(nodes.photoNote.textContent))
 }
}
const counts=csv('green')
for(const [pair,w,,total] of counts){
 const actual=csv('compatible').filter(row=>row[0]===pair&&row[1]===w&&Number(row[4])>=8)
 assert.equal(actual.length,Number(total))
}
const strip=csv('strip')
assert.equal(strip.length,99)
assert.equal(strip.filter(row=>+row[6]>0).length,6)
console.log('Verified both embedded P11 tabs, 8 photo crops, 28 limits, 20 interactive settings and 33 strip trials')
