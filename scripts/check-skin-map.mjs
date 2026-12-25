import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
const read=f=>fs.readFileSync(f,'utf8')
const html=read('skin-map.html')
if(!process.argv.includes('--standalone')){
 const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
 const embed=s=>decode(s.match(/id="skinMapView" hidden data-content="([^"]+)"/)[1])
 assert(embed(read('aircraft.html'))===html)
 assert(embed(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1]))===html)
}
const nodes={},finite=(...v)=>assert(v.every(Number.isFinite))
const document={getElementById:id=>{
 if(nodes[id])return nodes[id]
 const ctx={scale:finite,moveTo:finite,lineTo:finite,fillRect:finite,arc:finite,fillText:(s,...v)=>finite(...v),drawImage:(img,...v)=>finite(...v),beginPath(){},fill(){},stroke(){}}
 return nodes[id]={clientWidth:330,clientHeight:260,getContext:()=>ctx,setAttribute(k,v){this[k]=v},setPointerCapture(){}}
}}
const el=id=>document.getElementById(id)
el('camera').value='J008';el('factor').value='3';el('marks').checked=el('shift').checked=true
const ctx=vm.createContext({document,window:{devicePixelRatio:2,addEventListener(){}},Image:class {complete=true;naturalWidth=1}})
const run=s=>vm.runInContext(s,ctx)
run(html.split('<script>')[1].split('</script>')[0])
const {m,photos}=run('({m,photos})')
assert(JSON.stringify(m)===JSON.stringify(JSON.parse(read('evidence/skin-map/model.json'))))
assert.equal(m.cloud.length,7708)
assert(el('caption').textContent.includes('2.0 px'))
const t=JSON.parse(read('evidence/trace/model.json'))
const mult=(M,x)=>M.map(row=>row.reduce((a,v,i)=>a+v*x[i],0))
for(const [n,photo] of Object.entries(photos)){
 const wh=execFileSync('identify',['-format','%wx%h','webp:-'],{input:Buffer.from(photo.src.split(',')[1],'base64')}).toString()
 assert.equal(wh,photo.w+'x'+photo.h)
 for(const [k,r] of Object.entries(m.regions)){
  assert(Math.abs(r.median[2]-r.surface-r.residual)<1e-8)
  r.points.forEach((p,i)=>{
   const X=mult(t.basis,p).map((v,j)=>v*t.unit+t.center[j])
   const [u,v,d]=mult(t.camera[n],[...X,1])
   const f=t.f*(1+t.k*(u*u+v*v)/(d*d))
   for(const [j,a] of [u,v].entries()){
    const z=[2303.5,1295.5][j]+a/d*f-m.bounds[n][j]
    assert(z>=0&&z<[photo.w,photo.h][j]&&Math.abs(z-r.projected[n][i][j])<.001)
   }
  })
  el('camera').value=n;el(k).onclick()
  assert.equal(el(k)['aria-pressed'],'true')
  for(const b of [true,false]){
   el('shift').checked=b;el('shift').onchange()
   if(n==='J008'&&['P10','lower'].includes(k))assert(el('caption').textContent.includes((k==='P10'?(b?'2.0':'6.5'):(b?'2.4':'7.3'))+' px'))
   el('marks').checked=false;el('marks').onchange();el('marks').checked=true
   el('gray').checked=b;el('factor').value=b?'1':'3';el('factor').onchange()
  }
 }
}
el('scene').onpointerdown({pointerId:1,clientX:50,clientY:20})
el('scene').onpointermove({clientX:199,clientY:244})
el('scene').onlostpointercapture()
el('scene').onkeydown({key:'ArrowUp',preventDefault(){}})
el('reset').onclick()
assert.equal(run('tilt'),.72)
const rows=read('evidence/skin-map/registration.csv').trim().split('\n').map(s=>s.split(','))
const result=rows.find(r=>r.slice(0,3).join(',')==='1.5,estimated,mean')
assert(+result[3]===m.translation[0]&&+result[4]===m.translation[1])
assert.equal(+result[10],30)
assert.equal(+result[14],2)
assert.equal(m.lowTest.length,23)
assert.equal(m.shiftPeaks.length,9)
for(const [i,proj] of m.regions.P10.projected.J008.entries()){
 const pt=m.shiftPeaks[i]
 assert(Math.hypot(...pt.map((a,j)=>a-proj[j]-m.translation[j]))<3.51)
}
console.log('Sheet relief verified for five calibrated views, four edges, two J008 alignments, controls and numerical checks.')
