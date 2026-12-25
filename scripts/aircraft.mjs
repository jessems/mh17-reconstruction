import fs from 'node:fs'
import {gzipSync} from 'node:zlib'
import {transformSync} from 'esbuild'
import {buildIntact} from './airframe.mjs'
import {buildField} from './wreckage.mjs'
import {html as behind} from './behind.mjs'
import {html as convergence} from './convergence.mjs'
import {html as nine} from './nine.mjs'
import {html as progress} from './progress.mjs'
import {html as overview} from './aircraft-status.mjs'
import {html as stripe} from './stripe.mjs'
import {html as trace} from './trace.mjs'
import {html as continuity} from './continuity.mjs'
import {html as arcCheck} from './arc-check.mjs'
import {html as skinmap} from './skin-map.mjs'
import {html as rearpath} from './rear-path.mjs'
import {html as rearline} from './rearline.mjs'
import {html as texture} from './texture.mjs'
import {html as joins} from './joins.mjs'
import {html as repeat} from './repeat.mjs'
import {html as depth} from './edge-depth.mjs'
import {html as fractures} from './fractures.mjs'
import {html as sightlines} from './sightlines.mjs'
import {html as state} from './cockpit-state.mjs'
import {html as p10} from './p10.mjs'
import {html as p11} from './p11.mjs'
const a='evidence/aircraft/',read=file=>fs.readFileSync(file,'utf8'),json=file=>JSON.parse(read(file+'.json'))
const cameras=json(a+'cameras'),images={...cameras.nose,...cameras.panel,...cameras.yard,...json(a+'comparison')}
const windows=json(a+'windows'),marks=json('src/aircraft-match')
const scenes=Object.entries(cameras).map(([name,frames],idx)=>{
 const points=json(a+name+'-points'),keys=Object.keys(frames)
 const packed=points.map(([key,x,y,z,r,g,b,angle,err,obs],i)=>[i+1,key,Math.round(x*1e6),Math.round(y*1e6),Math.round(z*1e6),r*65536+g*256+b,Math.round(angle*100),Math.round(err*100),...obs.flatMap(([id,u,v])=>[keys.indexOf(id),Math.round(u*100),Math.round(v*100)])])
 const trials={}
 for(const line of read(a+name+'-checks.csv').trim().split('\n').slice(1)){
  const [key,,,,err]=line.split(',')
  trials[key]=Math.max(trials[key]||0,+err)
 }
 const initial=['D590','J007','J046'][idx]
 const centre=[2,3,4].map(j=>packed.map(p=>p[j]).sort((x,y)=>x-y)[points.length>>1]/1e6)
 const R=frames[initial].M.map(t=>t.slice(0,3))
 return {trials,name,keys,centre,R,total:points.length,three:packed.filter(p=>p.length>14).length,packed}
})
const template=read('src/aircraft.html'),code=read('src/aircraft.js')
function page(mode){
 const small=mode==='small'
 const pics={}
 for(const [id,p] of Object.entries(images)){
  const file=mode==='full'?p.image:mode+'/'+id+'.webp'
  pics[id]='data:image/'+(mode==='full'?'jpeg':'webp')+';base64,'+fs.readFileSync(a+file).toString('base64')
 }
 const collection=scenes.map((s,i)=>{
  const checked=packed=>packed.filter(r=>s.trials[r[0]]!=null).map(r=>[r[0],Math.ceil(s.trials[r[0]]*100)])
  if(!small)return {...s,trials:checked(s.packed)}
  // Deterministic preview sample. Retain the same row numbers and every contributing view.
  let seed=13
  const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  const target=[4390,2180,400][i],rate=target/s.total
  const packed=s.packed.filter(p=>random()<rate)
  return {...s,packed,trials:checked(packed)}
 })
 const block=gzipSync(JSON.stringify({collection,images,windows,marks,mode}),{level:8}).toString('base64')
 const js=transformSync('(async()=>{const data=await new Response(new Blob([Uint8Array.from(atob("'+block+'"),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream("gzip"))).json();const pics='+JSON.stringify(pics)+';\n'+code+'\n})()', {minify:true,charset:'utf8',target:'es2022'}).code
 return template.replace('/*AIRCRAFT*/',()=>js)
}
function workspace(whole,pieces,field){
 const escape=body=>body.replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;')
 return `<!doctype html><html lang="en"><head><meta charset="utf-8">
 <meta name="viewport" content="width=device-width, initial-scale=1">
 <title>MH17 · Aircraft reconstruction</title>
 <style>
 body{margin:0;background:#0a141e;color:#d2e2ee;font:13px system-ui,sans-serif;color-scheme:dark}
 nav{display:flex;gap:6px;align-items:center;padding:6px 10px;max-width:1860px;margin:auto}
 b{margin-right:auto;font-size:12px;letter-spacing:.09em;color:#bdd0dd}
 button{font:inherit;font-size:12px;padding:7px 8px;color:#c0d5e1;border-radius:7px;border:1px solid #334b5b;background:#152936;cursor:pointer}
 button[aria-pressed=true]{color:#8beddf;background:#193c43;border-color:#428185}
 iframe{display:block;width:100%;height:calc(100dvh - 45px);border:0}
 @media(max-width:1860px){nav{padding:6px 4px;gap:4px}b{display:none}button{font-size:11px;padding:7px 5px;flex:1}iframe{height:calc(100dvh - 56px)}}
 @media(max-width:1860px){nav{display:grid;grid-template-columns:repeat(11,1fr)}iframe{height:calc(100dvh - 95px)}}
 @media(max-width:1040px){nav{grid-template-columns:repeat(8,1fr)}}
 @media(max-width:680px){nav{grid-template-columns:repeat(4,1fr)}}
 body{display:flex;flex-direction:column;height:100dvh}nav{width:100%;box-sizing:border-box;margin:0 auto}iframe{flex:1;min-height:280px;height:auto}
 header{display:flex;gap:8px;padding:6px 10px;align-items:center;border-bottom:1px solid #273e4d}
 header button{flex:none;font-size:12px;padding:7px 11px}
 #studyTitle{margin-right:auto;color:#c1d7df;font-size:12px;text-overflow:ellipsis;white-space:nowrap;overflow:hidden}
 nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(126px,1fr));align-items:stretch;max-height:40dvh;overflow:auto;flex-shrink:0}
 nav button{height:100%}
 [hidden]{display:none!important}
 </style></head><body>
 <header><button id="progress">Guided tour</button><span id="studyTitle"></span><button id="browse" aria-expanded="false" aria-controls="studies">Browse studies ▾</button></header>
 <nav id="studies" aria-label="Aircraft study" hidden><button id="overview">Aircraft</button><button id="wreckage">Crash-site meshes</button><button id="state">Cockpit damage</button><button id="continuity">Rim junction</button><button id="arc">Edge comparison</button><button id="skinmap">Sheet relief</button><button id="deform">Raised rim</button><button id="profiles">Shape and origin</button><button id="joint">Combined bearings</button><button id="roofTest">Roof predictions</button><button id="prediction">Shared point test</button><button id="assembly">Cockpit assembly</button><button id="census">Photo inventory</button><button id="expanded">51 outlines in 3D</button><button id="convergence">Original 27 lines</button><button id="nine">Nine paths</button><button id="rearpath">Rear contacts</button><button id="sightlines">Camera checks</button><button id="stripe">Stripe tests</button><button id="trace">Path tests</button><button id="texture">Surface marks</button><button id="rearline">Reverse side</button><button id="joins">Sheet continuity</button><button id="repeat">Other rims</button><button id="depth">Edge depth</button><button id="fractures">Fractures</button><button id="cockpit">Sill photos</button><button id="p10">P10 in 3D</button><button id="p11">P11 in 3D</button><button id="pieces">Photo points</button><button id="whole">Intact reference</button></nav>
 <iframe title="Guided investigation" id="progressView" hidden data-content="${escape(progress)}"></iframe>
 <iframe title="Aircraft and cockpit evidence" id="overviewView" hidden data-content="${escape(overview)}"></iframe>
 <iframe title="Checking the stripe at P11" id="stripeView" hidden data-content="${escape(stripe)}"></iframe>
 <iframe title="Possible paths through cockpit openings" id="traceView" hidden data-content="${escape(trace)}"></iframe>
 <iframe title="Rim junction" id="continuityView" hidden data-content="${escape(continuity)}"></iframe>
 <iframe title="Edge comparison" id="arcView" hidden data-content="${escape(arcCheck)}"></iframe>
 <iframe title="Sheet relief" id="skinMapView" hidden data-content="${escape(skinmap)}"></iframe>
 <iframe title="Raised rim and deformation" id="deformView" hidden data-content="${escape(fs.readFileSync("deform.html","utf8"))}"></iframe>
 <iframe title="Shape and origin" id="profilesView" hidden data-content="${escape(fs.readFileSync("profile-origin.html","utf8"))}"></iframe>
 <iframe title="Combined bearings" id="jointView" hidden data-content="${escape(fs.readFileSync("joint.html","utf8"))}"></iframe>
 <iframe title="Roof and cockpit predictions" id="roofTestView" hidden data-content="${escape(fs.readFileSync("roof-test.html","utf8"))}"></iframe>
 <iframe title="Shared point test"  id="predictionView" hidden data-content="${escape(fs.readFileSync("prediction.html","utf8"))}"></iframe>
 <iframe title="Photographic cockpit assembly"  id="assemblyView" hidden data-content="${escape(fs.readFileSync("assembly.html","utf8"))}"></iframe>
 <iframe title="Photographic inventory"  id="censusView" hidden data-content="${escape(fs.readFileSync("census.html","utf8"))}"></iframe>
 <iframe title="51 outline axes" id="expandedView" hidden data-content="${escape(fs.readFileSync("expanded.html","utf8"))}"></iframe>
 <iframe title="All traces on the aircraft" id="convergenceView" hidden data-content="${escape(convergence)}"></iframe>
 <iframe title="Nine opening path tests" id="nineView" hidden data-content="${escape(nine)}"></iframe>
 <iframe title="Rear contact checks" id="rearPathView" hidden data-content="${escape(rearpath)}"></iframe>
 <iframe title="Reverse sightlines at the lower corner" id="rearLineView" hidden data-content="${escape(rearline)}"></iframe>
 <iframe title="Surface marks near the lower corner" id="textureView" hidden data-content="${escape(texture)}"></iframe>
 <iframe title="Sheet continuity across three openings" id="joinView" hidden data-content="${escape(joins)}"></iframe>
 <iframe title="Depth comparison at nine openings" id="otherRims" hidden data-content="${escape(repeat)}"></iframe>
 <iframe title="Measured edge depth and rear search" id="edgeDepth" hidden data-content="${escape(depth)}"></iframe>
 <iframe title="Fracture sequencing from photographs" id="breaks" hidden data-content="${escape(fractures)}"></iframe>
 <iframe title="Camera checks against the sill and windscreen" id="sightlineView" hidden data-content="${escape(sightlines)}"></iframe>
 <iframe title="Independent cockpit damage study" id="cockpitState" hidden data-content="${escape(state)}"></iframe>
 <iframe title="3D wreckage from site photographs" id="field" hidden data-content="${escape(field)}"></iframe>
 <iframe title="Cockpit sill and channel photo tests" id="detail" hidden data-content="${escape(behind)}"></iframe>
 <iframe title="Depth at P10" id="reliefP10" hidden data-content="${escape(p10)}"></iframe>
 <iframe title="Camera sightlines through P11" id="aperture" hidden data-content="${escape(p11)}"></iframe>
 <iframe title="Intact aircraft reference" id="ref" hidden data-content="${escape(whole)}"></iframe>
 <iframe title="Photographic point models" id="local" hidden data-content="${escape(pieces)}"></iframe>
 <script>{
 const by=id=>document.getElementById(id),ref=by('ref'),local=by('local')
 const pages={deform:by("deformView"),profiles:by("profilesView"),joint:by("jointView"),roofTest:by("roofTestView"),prediction:by("predictionView"),assembly:by("assemblyView"),census:by("censusView"),expanded:by("expandedView"),convergence:by('convergenceView'),nine:by('nineView'),progress:by('progressView'),overview:by('overviewView'),wreckage:by('field'),state:by('cockpitState'),continuity:by('continuityView'),arc:by('arcView'),skinmap:by('skinMapView'),rearpath:by('rearPathView'),sightlines:by('sightlineView'),stripe:by('stripeView'),trace:by('traceView'),texture:by('textureView'),rearline:by('rearLineView'),joins:by('joinView'),repeat:by('otherRims'),depth:by('edgeDepth'),fractures:by('breaks'),cockpit:by('detail'),p10:by('reliefP10'),p11:by('aperture'),whole:ref,pieces:local}
 function menu(open){
   by('studies').hidden=!open
   by('browse').setAttribute('aria-expanded',String(open))
   by('browse').textContent=open?'Close studies ×':'Browse studies ▾'
 }
 by('browse').onclick=()=>menu(by('studies').hidden)
 function select(name,sample=null){
   const frame=pages[name]
   menu(false)
   by('progress').textContent=name==='progress'?'Guided tour':'← Return to tour'
   by('studyTitle').textContent=name==='progress'?'':by(name).textContent
   for(const [id,page] of Object.entries(pages)){
     page.hidden=frame!==page
     by(id).setAttribute('aria-pressed',String(frame===page))
   }
   if(frame.dataset.content){frame.srcdoc=frame.dataset.content;delete frame.dataset.content}
   if(sample!==null){
     local.dataset.sample=sample
     local.contentWindow.postMessage({openNose:sample},'*')
   }
 }
 for(const name of Object.keys(pages))by(name).onclick=()=>select(name)
 addEventListener('message',e=>{
   if(e.source===pages.census.contentWindow&&e.data==="expanded")select("expanded")
   if(e.source===pages.nine.contentWindow&&e.data==='trace-aircraft')select('convergence')
   if(e.source===pages.nine.contentWindow&&e.data==='nine-ready'&&pages.nine.dataset.opening!=null)
     e.source.postMessage({opening:Number(pages.nine.dataset.opening)},'*')
   if(e.source===pages.progress.contentWindow){
     if(e.data?.study==='nine'&&Number.isInteger(e.data.opening)){
       pages.nine.dataset.opening=e.data.opening
       select('nine')
       pages.nine.contentWindow.postMessage({opening:e.data.opening},'*')
     }
     if(e.data==='progress-ready')e.source.postMessage('progress-embedded','*')
     if(['whole','state','wreckage','sightlines','skinmap','arc','continuity','p10','p11','rearpath','repeat','convergence'].includes(e.data?.study))select(e.data.study)
   }
   if(e.source===pages.cockpit.contentWindow&&e.data==='view-wreckage')select('wreckage')
   if(e.source===ref.contentWindow&&Number.isInteger(e.data?.openNose))select('pieces',e.data.openNose)
   if(e.source===local.contentWindow&&e.data==='local-ready'&&local.dataset.sample)
     local.contentWindow.postMessage({openNose:Number(local.dataset.sample)},'*')
 })
 const initial=location.hash.slice(1)
 select(Object.hasOwn(pages,initial)?initial:'progress')
 }</script></body></html>`
}
export function withAircraft(html){
 const whole=buildIntact()
 const field=buildField()
 const small=page('small')
 console.log('Aircraft preview',small.length)
 if(small.length>512000)throw Error('Oversized aircraft preview')
 fs.writeFileSync('aircraft-preview.html',small)
 fs.writeFileSync('aircraft.html',workspace(whole,page('full'),field))
 if(!html)return
 const embedded=workspace(whole,page('medium'),field).replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;')
 const modal=`<!--AIRCRAFT_START--><dialog id="airModal" style="width:min(1280px,98%);max-height:96dvh">
 <div class="row"><h3>MH17 · Photo archive</h3><button id="airClose">Other studies ×</button></div>
 <iframe id="airFrame" style="width:100%;display:block;height:min(890px,84dvh);border:0" title="Aircraft pieces and source photographs" data-page="${embedded}"></iframe></dialog>
 <script>{
 const modal=document.getElementById('airModal'),frame=document.getElementById('airFrame')
 const show=()=>{if(!frame.srcdoc)frame.srcdoc=frame.dataset.page;modal.showModal()}
 document.getElementById('airOpen').onclick=show
 document.getElementById('airClose').onclick=()=>modal.close()
 if(!location.hash||location.hash==='#aircraft')show()
 window.addEventListener('hashchange',()=>{
   if(location.hash==='#aircraft' || !location.hash){if(!modal.open)show();return}
   if(modal.open)modal.close()
   if(location.hash==='#native'){
     document.getElementById('pathCase').value='native'
     document.getElementById('pathCase').dispatchEvent(new Event('change'))
     document.getElementById('layerOpen').click()
   }
   if(location.hash==='#sites')document.getElementById('siteOpen').click()
 })
 }</script><!--AIRCRAFT_END-->`
 return html.replace('<button id="siteOpen">','<button id="airOpen">Guided tour</button><button id="siteOpen">').replace('</body>',()=>modal+'</body>')
}
