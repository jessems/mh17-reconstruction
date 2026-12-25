import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
const {createCanvas,loadImage}=createRequire(import.meta.url)('@napi-rs/canvas')
const base='evidence/assembly/',read=k=>JSON.parse(fs.readFileSync(base+k+'.json','utf8'))
const features=read('features'),mesh=read('mesh'),fits=read('fits')
assert.equal(Object.keys(mesh).length,12)
assert.equal(Object.keys(features).length,61)
assert.equal(Object.values(features).filter(r=>r.shapes).length,5)
assert.equal(Object.values(features).flatMap(r=>r.axes||[]).length,51)
assert(Math.abs(Math.hypot(...fits.front.p.map((v,i)=>v-fits.fixedScale.p[i]))-.510788)<1e-5)
const b=fs.readFileSync(base+'cockpit.glb'),size=b.readUInt32LE(12),doc=JSON.parse(b.subarray(20,20+size))
assert.equal(b.readUInt32LE(8),b.length)
assert.equal(doc.nodes.length,12)
for(const node of doc.nodes){
 const m=mesh[node.name],p=doc.meshes[node.mesh].primitives[0]
 assert.equal(doc.accessors[p.attributes.POSITION].count,m.vertices.length)
 assert.equal(doc.accessors[p.indices].count,m.faces.length*3)
 assert(m.faces.flat().every(i=>i>=0&&i<m.vertices.length))
}
class El {
 children=[]
 append(...x){this.children.push(...x)}
 replaceChildren(...x){this.children=x}
 showModal(){}
 insertAdjacentHTML(){}
}
for(const page of ['assembly-preview','assembly']){
 const s=fs.readFileSync(page+'.html','utf8').split('<script>')[1].split('</script>')[0]
 const el={scene:createCanvas(1,1),source:createCanvas(1,1),dots:{checked:true},lines:{checked:true}}
 const c=el.scene;c.clientWidth=720;c.clientHeight=418
 const document={getElementById:id=>el[id]??=new El(),createElement:t=>t==='canvas'?createCanvas(1,1):new El()}
 const script=s.replace('const im=new Image();im.src=p.src;await im.decode()','const im=await loadImage(Buffer.from(p.src.split(",")[1],"base64"))').split('boot().catch')[0]+'boot()'
 await vm.runInNewContext(script,{atob,console,Buffer,document,window:{devicePixelRatio:1},loadImage,Response,Blob,DecompressionStream,Option:El,ResizeObserver:class{observe(){}}})
 const save=k=>{if(process.argv[2])fs.writeFileSync(process.argv[2]+'/'+page+k+'.jpg',c.toBuffer('image/jpeg',93))}
 function choose(id,value){el[id].onchange({target:{value}})}
 assert.equal(el.photos.children.length,3)
 save('all')
 el.origin.onclick();assert(el.lines.checked);assert(el.point.textContent.includes('2.70 m aft'));save('origin')
 choose('pose','fixedScale');assert(el.point.textContent.includes('3.20 m aft'))
 choose('pose','front');el.reset.onclick();choose('mark','open')
 el.bearing.checked=true;el.bearing.onchange();el.lines.checked=true;el.lines.onchange();save('check')
 for(const mode of ['front','fixedScale','side'])choose('pose',mode)
 el.lines.checked=false;el.bearing.checked=false
 for(const v of ['Windows','Roof','Sills','Plate','July panel','All']){choose('section',v);save(v)}
 choose('mark','P10');el.focus.onclick();save('P10')
 for(const k of Object.keys(features)){
  choose('mark',k)
  assert(el.photos.children.length>0)
  for(const p of el.photos.children)p.onclick()
 }
 console.log(page,'passed')
}
