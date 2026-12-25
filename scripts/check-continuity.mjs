import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
const read=f=>fs.readFileSync(f,'utf8')
const html=read('continuity.html')
if(!process.argv.includes('--standalone')){
 const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
 const embed=s=>decode(s.match(/id="continuityView" hidden data-content="([^"]+)"/)[1])
 assert(embed(read('aircraft.html'))===html)
 assert(embed(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1]))===html)
}
const nodes={},finite=(...v)=>assert(v.every(Number.isFinite))
const document={getElementById:id=>{
 if(nodes[id])return nodes[id]
 const ctx={scale:finite,moveTo:finite,lineTo:finite,fillRect:finite,arc:finite,fillText:(s,...v)=>finite(...v),drawImage:(img,...v)=>finite(...v),setLineDash(){},closePath(){},beginPath(){},fill(){},stroke(){}}
 return nodes[id]={clientWidth:330,clientHeight:260,getContext:()=>ctx,setAttribute(k,v){this[k]=v},setPointerCapture(){}}
}}
const el=id=>document.getElementById(id)
el('camera').value='J008';el('station').value='30';el('fit').value='rim'
el('stretch').checked=el('overlay').checked=true
const ctx=vm.createContext({document,window:{devicePixelRatio:2,addEventListener(){}},Image:class {complete=true;naturalWidth=1}})
const run=s=>vm.runInContext(s,ctx)
run(html.split('<script>')[1].split('</script>')[0])
const {photos,model,marks}=run('({photos,model,marks})')
assert.equal(marks.length,3)
assert.equal(Object.keys(model.stations).length,15)
for(const [n,p] of Object.entries(photos)){
 const wh=execFileSync('identify',['-format','%wx%h','webp:-'],{input:Buffer.from(p.src.split(',')[1],'base64')}).toString()
 assert.equal(wh,p.w+'x'+p.h)
 if(n==='J007')continue
 el('camera').value=n;el('camera').oninput()
 for(const fit of ['rim','flat','free','below']){
  el('fit').value=fit;el('fit').oninput()
  for(const i of ['24','33','38']){
   el('station').value=i;el('overlay').checked=i!=='24'
   el('station').oninput()
   assert.equal(el('number').textContent,+i)
   assert(el('result').textContent.includes(model.stations[i].widths[fit].rim.toFixed(1)+' px'))
  }
 }
}
for(const [i,s] of Object.entries(model.stations)){
 const uv=run('project("J007",model.stations['+i+'].edge)')
 for(const [k,curve] of Object.entries(s.profiles)){
  for(const [j,d] of [0,12,30,32].entries()){
   const pt=run('project("J007",'+JSON.stringify(curve[j])+')')
   assert(Math.abs(Math.hypot(pt[0]-uv[0],pt[1]-uv[1])-d)<.001)
  }
 }
}
const rows=read('evidence/continuity/samples.csv').trim().split('\n').slice(1).map(s=>s.split(','))
for(const row of rows.filter(r=>r[2]==='12'||r[2]==='30')){
 const [i,k,d]=row
 const p=model.stations[i].profiles[k][d==='12'?1:2]
 const uv=run('project("J008",'+JSON.stringify(p)+')')
 assert(Math.hypot(uv[0]-row[8],uv[1]-row[9])<.001)
}
el('scene').onpointerdown({pointerId:1,clientX:44,clientY:25})
el('scene').onpointermove({clientX:180,clientY:252});el('scene').onlostpointercapture()
el('scene').onkeydown({key:'ArrowUp',preventDefault(){}})
el('chart').onclick({offsetX:40});assert.equal(+el('station').value,24)
el('reset').onclick();assert.equal(run('tilt'),.8)
assert.equal(el('fit').value,'rim')
console.log('Verified five photos, 15 strip profiles, four surface controls, rotation and projected coordinates.')
