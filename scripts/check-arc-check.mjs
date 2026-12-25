import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
const read=f=>fs.readFileSync(f,'utf8')
const html=read('arc-check.html')
if(!process.argv.includes('--standalone')){
 const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
 const embed=s=>decode(s.match(/id="arcView" hidden data-content="([^"]+)"/)[1])
 assert(embed(read('aircraft.html'))===html)
 assert(embed(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1]))===html)
}
const nodes={},finite=(...v)=>assert(v.every(Number.isFinite))
const document={getElementById:id=>{
 if(nodes[id])return nodes[id]
 const ctx={scale:finite,moveTo:finite,lineTo:finite,fillRect:finite,arc:finite,fillText:(s,...v)=>finite(...v),drawImage:(img,...v)=>finite(...v),closePath(){},beginPath(){},fill(){},stroke(){}}
 return nodes[id]={clientWidth:330,clientHeight:260,getContext:()=>ctx,setAttribute(k,v){this[k]=v},setPointerCapture(){}}
}}
const el=id=>document.getElementById(id)
el('camera').value='J014';el('station').value='34';el('shift').value='0';el('range').value='wide'
el('stretch').checked=el('marks').checked=true
const ctx=vm.createContext({document,window:{devicePixelRatio:2,addEventListener(){}},Image:class {complete=true;naturalWidth=1}})
const run=s=>vm.runInContext(s,ctx)
run(html.split('<script>')[1].split('</script>')[0])
assert(el('result').textContent.includes('15 of 15'))
const {photos,joint,wide,limited,model}=run('({photos,joint,wide,limited,model})')
for(const [n,p] of Object.entries(photos)){
 const wh=execFileSync('identify',['-format','%wx%h','webp:-'],{input:Buffer.from(p.src.split(',')[1],'base64')}).toString()
 assert.equal(wh,p.w+'x'+p.h)
 el('camera').value=n; el('camera').oninput()
 for(const z of ['wide','limited']){
  el('range').value=z
  for(const i of ['24','34','38']){
   el('station').value=i
   el('marks').checked=i!=='24'
   el('station').oninput()
   assert.equal(el('number').textContent,+i)
  }
 }
}
for(const delta of Object.keys(joint)){
 el('shift').value=delta;el('shift').oninput()
 const passed=joint[delta][1].filter(s=>s>=40).length
 if(Math.abs(+delta)<=2)assert.equal(passed,15)
 if(Math.abs(+delta)>=8)assert.equal(passed,0)
 for(const i of [24,34,38]){
  const uv=run('project("J007",point("'+delta+'",'+i+',0.25))'),base=run('project("J007",point("0",'+i+',0.25))')
  assert(Math.abs(Math.hypot(uv[0]-base[0],uv[1]-base[1])-Math.abs(+delta))<.001)
 }
}
for(const [data,count] of [[wide,3],[limited,6]]){
 let passes=0
 for(let i=33;i<=38;i++){
  const z=data['0'].map(r=>r[i])
  if(Math.max(...z)-Math.min(...z)<=.06)passes++
 }
 assert.equal(passes,count)
}
el('chart').onclick({offsetX:40});assert.equal(+el('station').value,24)
el('scene').onpointerdown({pointerId:1,clientX:44,clientY:25})
el('scene').onpointermove({clientX:180,clientY:252});el('scene').onlostpointercapture()
el('scene').onkeydown({key:'ArrowUp',preventDefault(){}});el('reset').onclick()
assert.equal(run('tilt'),.86)
assert.equal(el('shift').value,'0')
console.log('Verified 5 photos, 11 trace offsets, 2 depth ranges, 3D controls and shared contrast counts.')
