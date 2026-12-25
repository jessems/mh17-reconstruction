// Verify embedded photos, saved measurements and photo controls without a browser.
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'

const read=name=>fs.readFileSync(name,'utf8')
const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const html=read('behind.html'),script=html.split('<script>')[1].split('</script>')[0]
const tab=content=>decode(content.match(/id="detail" hidden data-content="([^"]+)"/)[1])
assert.equal(tab(read('aircraft.html')),html)
assert.equal(tab(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1])),html)
const data=JSON.parse(script.match(/const \{settings:s,results:r,poses,scores,tips,photos\}=(.*)/)[1])
for(const row of read('evidence/behind/sources.csv').trim().split('\n').slice(1)){
 const [file,hash]=row.split(','), bytes=fs.readFileSync('evidence/behind/'+file)
 assert.equal(createHash('sha256').update(bytes).digest('hex'),hash)
 if(file!=='om144.jpg')assert(bytes.equals(Buffer.from(data.photos[file.split('.')[0]].split(',')[1],'base64')))
}
for(const r of data.poses){
 assert(Math.abs(Math.hypot(r.band_x-r.J075_x,r.band_y-r.J075_y)-r.separation)<.00003)
 const before=[r.J058_fraction,r.J075_fraction].every(x=>x>0&&x<1)
 assert.equal(+before,r.between_both)
}
const {pairs}=data.settings
for(const [i,[x,y]] of data.results.surface.predicted.entries()){
 assert(Math.abs(Math.hypot(x-pairs[i][2],y-pairs[i][3])-data.results.surface.misses[i])<1e-6)
}
const nodes={}
let draws=0
const ctx=new Proxy({},{get:(_,key)=>(...args)=>{
 if(key==='drawImage')draws++
 for(const n of args)if(typeof n==='number')assert(Number.isFinite(n),key)
}})
class Element {
 constructor(){this.width=1100;this.height=790;this.selectedIndex=0;this.checked=true;this.naturalWidth=1260;this.naturalHeight=1050}
 append(){} setAttribute(){} getContext(){return ctx}
 decode(){assert(this.src.startsWith('data:image/'));return Promise.resolve()}
}
const document={getElementById:id=>nodes[id],createElement:()=>new Element(),querySelectorAll:()=>Object.values(nodes)}
for(const match of html.matchAll(/id="([^"]+)"/g))nodes[match[1]]=new Element()
nodes.other.value='six';nodes.radius.value='0';nodes.left.value='rear'
await vm.runInNewContext(script,{document,Image:Element,window:{}})
assert(nodes.readings.textContent.includes('55.9 px'))
for(const zoom of [true,false])for(const marks of [true,false]){
 nodes.detail.checked=zoom;nodes.marks.checked=marks
 for(const view of ['front','rear','fold'])for(let i=0;i<6;i++){
  nodes.left.value=view;nodes.fit.selectedIndex=i;nodes.rear.onclick()
  assert(!nodes.readings.textContent.includes('NaN'))
  if(view==='fold')assert(nodes.readings.textContent.includes('70.9 px'))
  else if(i===5)assert(nodes.explain.textContent.includes('P10 and P11'))
 }
 for(const mode of ['second_channel','six'])for(const radius of ['0','11','16','20']){
  nodes.other.value=mode;nodes.radius.value=radius;nodes.piece.onclick()
  if(radius==='20')assert(nodes.readings.textContent.includes(mode==='six'?'0.021':'0.363'))
 }
}
assert.equal(draws,210)
console.log('Verified embedded tabs, source hashes, overlays and 105 simulated photo viewer states')
