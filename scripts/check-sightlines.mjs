import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
const load=f=>fs.readFileSync(f,'utf8'),html=load('sightlines.html')
const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const embed=s=>decode(s.match(/id="sightlineView" hidden data-content="([^"]+)"/)[1])
assert(embed(load('aircraft.html'))===html,'Stale aircraft embed')
assert(embed(decode(load('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1]))===html,'Stale index embed')
const {matrices,marks}=JSON.parse(load('evidence/sightlines/model.json'))
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
for(const m of Object.values(marks)){
 for(const [keys,{bound,xyz,prediction}] of Object.entries(m.fit)){
  const errors=[]
  for(const k of keys.split('+')){
   const [a,b,d]=matrices[k].map(r=>dot(r,[...xyz,1]))
   assert(d>0)
   for(const [i,x] of [a/d,b/d].entries()){
    assert(Math.abs(x-prediction[k][i])<1e-6)
    errors.push(Math.abs(x-m.obs[k][i]))
   }
  }
  assert(Math.abs(Math.max(...errors)-bound)<.001)
 }
 for(const [k,{line,px}] of Object.entries(m.lines)){
  assert(Math.abs(Math.hypot(...line.slice(0,2))-1)<1e-8)
  assert(Math.abs(dot(line,[...m.obs[k],1])-px)<1e-6)
 }
}
const nodes={}
class El{
 constructor(){this.checked=true;this.children=[]}
 append(e){this.children.push(e)}
 replaceChildren(){this.children=[]}
 setAttribute(k,v){this[k]=v}
}
const document={getElementById:id=>nodes[id]??=new El(),createElement:()=>new El()}
document.getElementById('target').value='P10'
document.getElementById('test').value='detail'
for(const [k,value] of Object.entries({jmode:'axes',jphoto:'nlr64',collection:'all',epsilon:6,tilt:35}))document.getElementById(k).value=value
const ctx=vm.createContext({document})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
const check=n=>{
 assert.equal(nodes.imgs.children.length,n)
 for(const el of nodes.imgs.children){
  assert(!/NaN|undefined|Infinity/.test(el.innerHTML.replace(/href="[^"]*"/g,"")))
  assert(el.innerHTML.includes('data:image/'+(nodes.imgs.className==='detail'?'png':'webp')+';base64,'))
  assert.equal(el.innerHTML.includes('<circle'),nodes.pins.checked)
 }
 assert(!/NaN|undefined/.test(nodes.stats.innerHTML))
}
for(const flag of [true,false]){
 nodes.pins.checked=flag
 nodes.sill.onclick()
 nodes.test.value='detail';nodes.test.onchange();check(3)
 assert(nodes.target.hidden && nodes.bars.innerHTML.includes('4.12 px'))
 for(const k of ['P10','below','P11']){
  nodes.target.value=k
  const m=marks[k]
  assert(m.fit['H12+H16'].bound<1)
  assert.equal(m.fit['H03+H16'].bound,m.fit['H03+H12+H16'].bound)
  for(const t of ['line','free','near','external','reference']){
   nodes.test.value=t;nodes.test.onchange();check(3)
   assert(!nodes.target.hidden)
   if(['external','reference'].includes(t)){
    const data=JSON.parse(load('evidence/side-bundle/'+t+'.json')),r=data.targets[k]
    assert(nodes.bars.innerHTML.includes(r.bound.toFixed(2)+' px'))
    let worst=0
    for(const [view,matrix] of Object.entries(data.matrices)){
     const project=xyz=>{
      const [u,v,d]=matrix.map(row=>dot(row,[...xyz,1]))
      assert(d>0);return [u/d,v/d]
     }
     const pred=r.pred[view],obs=m.obs[view]
     const [x,y]=project(pred.xyz)
     assert(Math.hypot(x-pred.uv[0],y-pred.uv[1])<1e-5)
     assert(Math.abs(Math.hypot(x-obs[0],y-obs[1])-pred.miss)<1e-5)
     const [l,top,w,h]=vm.runInContext('photos.'+view+'.box',ctx)
     assert(x>=l&&x<l+w&&y>=top&&y<top+h)
     worst=Math.max(worst,...project(r.xyz).map((v,i)=>Math.abs(v-obs[i])))
    }
    assert(Math.abs(worst-r.bound)<.001)
   }
  }
 }
 nodes.guide.value='with_ABC04'
 nodes.glass.onclick()
 for(const g of ['front_pair','with_ABC04','rim_study']){
  nodes.guide.value=g;nodes.guide.onchange();check(2)
 }
}
console.log('Verified both embeds, 48 free fits, 24 line distances, and 38 viewer states and 18 two-view predictions')
// Ensure no crop was clipped to a smaller canvas than the SVG transform assumes.
const {execFileSync}=await import('node:child_process')
for(const [k,{src,box}] of Object.entries(vm.runInContext('photos',ctx))){
 const raw=Buffer.from(src.split(',')[1],'base64')
 const dims=execFileSync('identify',['-format','%w %h',src.startsWith('data:image/png')?'png:-':'webp:-'],{input:raw}).toString().split(' ').map(Number)
 assert.deepEqual(dims,Array.from(box.slice(2),v=>Math.round(v*(k.startsWith('H16')?2.88:1))))
}
console.log('Verified all 13 embedded image dimensions against overlay coordinates')
const checkImages=(count,photos)=>{
 assert.equal(nodes.imgs.children.length,count)
 const display=nodes.imgs.children.map(c=>c.innerHTML).join('')
 assert.equal((display.match(/data:image\/png/g)??[]).length,photos)
 const copy=display.replace(/href="[^"]*"/g,'')
 assert(!/NaN|Infinity|undefined/.test(copy+nodes.stats.innerHTML+nodes.read.textContent))
}
nodes.timber.onclick()
const jig=vm.runInContext('jig',ctx)
for(const flag of [false,true]){
 nodes.pins.checked=flag
 nodes.jmode.value='axes';nodes.jmode.onchange()
 for(const [code,row] of Object.entries(jig.variants)){
  nodes.allA.onclick()
  for(let i=0;i<3;i++)if(code[i]==='B')nodes['v'+i].onclick()
  assert.equal(vm.runInContext('code',ctx),code)
  checkImages(2,1)
  assert(nodes.stats.innerHTML.includes(row.turn.toFixed(2)+'°'))
  assert.equal(nodes.imgs.children[0].innerHTML.includes('<path'),flag)
 }
 nodes.allB.onclick()
 assert.equal(vm.runInContext('code',ctx),'BBB')
 nodes.jmode.value='pics';nodes.jmode.onchange()
 checkImages(3,3)
 nodes.jmode.value='model';nodes.jmode.onchange()
 for(const [k,v] of Object.entries(jig.views)){
  nodes.jphoto.value=k;nodes.jphoto.onchange()
  for(const d of [-85,0,35,85]){
   nodes.tilt.value=d;nodes.tilt.oninput()
   checkImages(2,1)
  }
  for(const [i,p] of jig.tips.flat().entries()){
   const [u,w,z]=v.camera.map(r=>dot(r,[...p,1]))
   const [a,b]=v.spatial.flat()[i]
   assert(z>0&&Math.hypot(a-u/z,b-w/z)<1e-6)
   const [l,m,n]=v.H.map(r=>dot(r,[...p.slice(0,2),1]))
   const [x,y]=v.pred.flat()[i]
   assert(Math.hypot(x-l/n,y-m/n)<1e-6)
  }
 }
}
nodes.jmode.value='joint';nodes.jmode.onchange()
for(const key of ['all','outlines','july','both','omit_A','omit_B']){
 nodes.collection.value=key;nodes.collection.onchange()
 for(const e of [0,1,5.9,6,6.5,7.5,8,9]){
  nodes.epsilon.value=e;nodes.epsilon.oninput()
  checkImages(1,0)
  if(key==='all'&&e===6)assert(nodes.read.textContent.includes('+11.38 to +12.14')&&nodes.limit.textContent.startsWith('10 of 13'))
  if(key==='all'&&e===8)assert(nodes.read.textContent.includes('−∞'))
 }
}
console.log('Verified 82 timber-jig states, 12 spatial and 12 planar tip predictions.')
