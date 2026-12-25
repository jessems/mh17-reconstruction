import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
const read=f=>fs.readFileSync(f,'utf8')
const html=read('progress.html')
assert(Buffer.byteLength(html)<=512000)
if(!process.argv.includes('--standalone')){
 const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
 const embed=s=>decode(s.match(/id="progressView" hidden data-content="([^"]+)"/)[1])
 assert(embed(read('aircraft.html'))===html)
 assert(embed(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1]))===html)
}
const {createCanvas,loadImage}=createRequire(import.meta.url)('@napi-rs/canvas')
const nodes={},events={},queue=[],msgs=[]
class Element{
 constructor(){this.children=[]}
 get lastElementChild(){return this.children.at(-1)}
 replaceChildren(...items){this.children=items}
 setAttribute(k,v){this[k]=v}
 append(...s){this.children.push(...s)}
 prepend(...s){this.children.unshift(...s)}
 showModal(){this.open=true}
 close(){this.open=false}
}
for(const [,id] of html.matchAll(/ id="(\w+)"/g))nodes[id]=new Element()
const c=nodes.scene=createCanvas(800,470)
Object.assign(c,{clientWidth:800,clientHeight:470,setPointerCapture(){},addEventListener(){}})
const parent={postMessage:m=>msgs.push(m)}
const document={getElementById:id=>nodes[id],createElement:n=>n==='canvas'?createCanvas(1,1):new Element()}
const window={parent,devicePixelRatio:1,addEventListener:(type,fn)=>events[type]=fn}
let img
const context=vm.createContext({document,window,atob,requestAnimationFrame:f=>queue.push(f),Image:class{constructor(){img=this}},ResizeObserver:class{observe(){}}})
const code=html.split('<script>')[1].split('</script>')[0]
new vm.Script(code).runInContext(context)
const tex=await loadImage(img.src)
img.width=tex.width;img.height=tex.height
const orig=document.createElement
document.createElement=n=>{
 const el=orig(n)
 if(n==='canvas'){
  const ctx=el.getContext('2d'),draw=ctx.drawImage.bind(ctx)
  ctx.drawImage=(input,...args)=>draw(input===img?tex:input,...args)
 }
 return el
}
img.onload()
events.message({source:parent,data:'progress-embedded'})
const flush=()=>{while(queue.length)queue.shift()()}
const click=id=>nodes[id].onclick()
assert.equal(nodes.steps.children.length,11)
assert(!nodes.inspect.hidden)
for(let i=0;i<11;i++){
 assert.equal(nodes.count.textContent,(i+1)+' / 11')
 flush()
 if(process.env.STAGE_OUT)fs.writeFileSync(process.env.STAGE_OUT+'/'+i+'.png',c.toBuffer('image/png'))
 const ctx=c.getContext('2d')
 const px=ctx.getImageData(0,0,c.width,c.height).data
 let lit=0;for(let j=0;j<px.length;j+=4)if(px[j]>80||px[j+1]>125)lit++
 if(i===9){
  assert(!nodes.compare.hidden&&nodes.stage.hidden)
  assert(nodes.compare.innerHTML.includes('J012'))
  nodes.options.children[1].onclick();assert(nodes.compare.innerHTML.includes('circle'))
  nodes.options.children[2].onclick();assert(nodes.compare.innerHTML.includes('J015'))
 }else assert(lit>1000,'Scene '+i+' unexpectedly empty')
 console.log(i,nodes.heading.textContent,lit)
 click('inspect');assert.equal(msgs.at(-1).study,['whole','state','wreckage','p10','sightlines','rearpath','skinmap','arc','continuity','p10','state'][i])
 click('photo');assert(nodes.lightbox.open)
 for(const b of nodes.photos.children){b.onclick();assert((await loadImage(nodes.large.src)).width>0)}
 click('close')
 for(const b of nodes.options.children){b.onclick();flush();assert.equal(b['aria-pressed'],'true')}
 if(i===5&&process.env.STAGE_OUT){nodes.options.children[2].onclick();flush();fs.writeFileSync(process.env.STAGE_OUT+'/both.png',c.toBuffer('image/png'))}
 if(i===4&&process.env.STAGE_OUT){
  for(const v of [0,1,2]){nodes.options.children[v].onclick();flush();fs.writeFileSync(process.env.STAGE_OUT+'/fit'+v+'.png',c.toBuffer('image/png'))}
 }
 click('in');flush();click('out')
 c.onpointerdown({pointerId:1,clientX:30,clientY:30});c.onpointermove({clientX:90,clientY:50});flush()
 c.onpointerup({});c.onkeydown({key:'ArrowUp',preventDefault(){}});flush()
 click('reset');flush()
 click('next')
}
assert.equal(nodes.count.textContent,'1 / 11')
click('latest');assert(nodes.latest.hidden);click('prev');assert.equal(nodes.count.textContent,'10 / 11')
click('pin10');assert(!nodes.resume.hidden);click('resume');assert.equal(nodes.count.textContent,'10 / 11')
events.keydown({key:'ArrowLeft',target:nodes.prev,preventDefault(){}})
assert.equal(nodes.count.textContent,'9 / 11')
events.keydown({key:'ArrowRight',target:nodes.prev,preventDefault(){}})
assert.equal(nodes.count.textContent,'10 / 11')
console.log('All eleven stops, sources, view variants, links and camera controls passed.')
const saveLocate=name=>{
 flush()
 if(process.env.STAGE_OUT)fs.writeFileSync(process.env.STAGE_OUT+'/'+name+'.png',c.toBuffer('image/png'))
}
for(const [i,id] of ['pin10','pinBelow','pin11'].entries()){
 click(id)
 assert.equal(nodes.count.textContent,['P10','Below P10','P11'][i])
 assert(nodes.pinSmall.innerHTML.includes('polygon'))
 click('nineStudy');assert.equal(msgs.at(-1).study,'nine');assert.equal(msgs.at(-1).opening,i)
 click('inspect');assert.equal(msgs.at(-1).study,['p10','skinmap','p11'][i])
 for(const v of [0,100,150,200]){
  nodes.range.value=String(v);nodes.range.oninput();saveLocate(['find','below','p11'][i]+v)
 }
 nodes.compareFit.checked=true;nodes.compareFit.onchange();saveLocate(id+'alt')
 nodes.compareFit.checked=false;nodes.compareFit.onchange()
 click('next');assert(nodes.lightbox.open);assert(nodes.pinLarge.innerHTML.includes('polygon'))
 nodes.photos.children[1].onclick();assert(nodes.pinLarge.innerHTML.includes('circle'))
 click('clearMark');assert.equal(nodes.pinLarge.innerHTML,'')
 click('close')
 click('reset');flush()
}
nodes.steps.children[3].onclick();flush()
assert(nodes.zoomrow.hidden);assert.equal(nodes.pinSmall.innerHTML,'')
assert.equal(nodes.prev.textContent,'← Back')
console.log('All three opening selectors, zoom presets, photo links and overlays passed.')
const standalone=read('holes.html')
assert(standalone.includes('<body data-start="p10">'))
assert.equal(standalone.split('<script>')[1].split('</script>')[0],code)
const {evidence}=JSON.parse(read('evidence/origin/locator.json'))
const {groups}=JSON.parse(read('evidence/origin/skin-placement.json'))
for(const [i,r] of evidence.entries()){
 assert.deepEqual(r.fit.position,groups[1].holes[i])
 assert.equal(r.variants.length,7)
 assert.equal(r.vertices.length,r.photo.length)
 assert(r.vertices.every(v=>Number.isInteger(v.triangle)&&Math.abs(v.t)<.01))
}
document.body={dataset:{start:'p10'}}
window.location={hash:''}
c.clientWidth=350;c.clientHeight=290;window.devicePixelRatio=2
new vm.Script(code).runInContext(context)
flush()
assert.equal(nodes.count.textContent,'P10')
function tap(x,y){
 c.onpointerdown({pointerId:1,clientX:x,clientY:y})
 c.onpointerup({offsetX:x,offsetY:y});flush()
}
tap(175,147)
assert.equal(nodes.range.value,'200')
saveLocate('mobile')
tap(175,147)
assert(nodes.lightbox.open);click('close')
window.location.hash='#p11';events.hashchange();flush()
assert.equal(nodes.count.textContent,'P11')
click('prev');flush()
assert.equal(nodes.range.value,'0')
c.onpointerdown({pointerId:1,clientX:10,clientY:30});c.onpointermove({clientX:410,clientY:30});c.onpointerup({});flush()
saveLocate('backside')
click('reset');flush()
assert.equal(nodes.range.value,'100')
console.log('Direct entry, mobile zoom, marker taps and centre positions passed.')
const {mapped}=JSON.parse(read('evidence/extra-rims/placement.json'))
assert.equal(mapped.length,6)
for(const {id,vertices,fit,images} of mapped){
 assert(vertices.every(v=>v.triangle>=0&&Math.abs(v.t)<.015))
 assert(Math.abs(fit.t)<.015)
 assert.equal(images.length,3)
 window.location.hash='#'+id.toLowerCase()
 events.hashchange()
 saveLocate(id+'group')
 assert.equal(nodes.count.textContent,id)
 assert.equal(nodes.range.value,'150')
 click('nineStudy');assert.equal(msgs.at(-1).opening,mapped.findIndex(v=>v.id===id)+3)
 click('inspect');assert.equal(msgs.at(-1).study,'repeat')
 click('photo');assert.equal(nodes.photos.children.length,3)
 for(const [i,{w,h,ring}] of images.entries()){
  nodes.photos.children[i].onclick()
  const im=await loadImage(nodes.large.src)
  assert.deepEqual([im.width,im.height],[w,h])
  assert(nodes.pinLarge.innerHTML.includes('polygon'))
  assert.equal(nodes.projectRim.hidden,i===0)
  assert(ring.every(([x,y])=>x>0&&x<w&&y>0&&y<h))
  if(i){
   click('projectRim');assert(nodes.pinLarge.innerHTML.includes('stroke-dasharray'))
   click('projectRim')
  }
  click('clearMark');assert.equal(nodes.pinLarge.innerHTML,'')
  click('clearMark')
 }
 click('close')
 click('next');saveLocate(id+'detail')
}
c.clientWidth=800;c.clientHeight=470;window.devicePixelRatio=1
click('pinH2');nodes.options.children[2].onclick();saveLocate('all-nine')
nodes.options.children[3].onclick();saveLocate('upper')
console.log('Additional six locations and all eighteen photo traces passed.')
