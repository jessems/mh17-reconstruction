import fs from 'node:fs'
import {gzipSync} from 'node:zlib'
import {transformSync} from 'esbuild'
const base='evidence/sites/'
const get=file=>fs.readFileSync(base+file,'utf8')
const obj=file=>JSON.parse(get(file+'.json'))
const rows=file=>get(file+'.csv').trim().split('\n').slice(1).map(row=>row.split(','))
const geo=obj('ground'),photos=obj('cameras'),points=rows('points')
const observations=rows('observations')
const surface=rows('surface').map(r=>Math.round(+r[4]*100))
const template=fs.readFileSync('src/ground.html','utf8')
const src=fs.readFileSync('src/ground.js','utf8')
function ground(compact){
  const url=name=>'data:image/webp;base64,'+fs.readFileSync(base+name+'.webp').toString('base64')
  const pics={wv1:url('wv1'),'jul20':url(compact?'jul20-920':'jul20-2200'),'jul21':url('jul21'),'oct12':url('oct12')}
  const data={geo,surface,nov:rows('november').map(r=>Math.round(+r[4]*10))}
  for(const [k,m] of Object.entries(photos)){
    const cloud=points.filter(r=>r[0]===k && +r[9]>=3 && +r[10]<=2)
    if(cloud.length!==m.counts.kept)throw Error(k+' count mismatch')
    const mask=new Map(cloud.map(r=>[r[1],0]))
    for(const [name,id,photo] of observations)if(name===k&&mask.has(id)&&m.views.includes(photo)){
      mask.set(id,mask.get(id)|(1<<m.views.indexOf(photo)))
    }
    data[k]={camera:m.camera,counts:m.counts,registered:Object.keys(m.frames).length,
      frames:m.views.map(v=>[v,m.frames[v]]),
      cloud:cloud.map(r=>[...r.slice(2,5).map(x=>Math.round(+x*1e4)),+r[8],mask.get(r[1])])}
    for(const v of m.views)pics[v]=url(v+(compact?'-336':'-1024'))
  }
  const block=gzipSync(JSON.stringify(data),{level:9}).toString('base64')
  const js=transformSync('(async()=>{const bytes=Uint8Array.from(atob("'+block+'"),c=>c.charCodeAt(0));const data=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).json();const pics='+JSON.stringify(pics)+';\n'+src+'\n})()', {minify:true,charset:'utf8',target:'es2022'}).code
  return template.replace('/*GROUND*/',()=>js)
}
export function withGround(html){
  const page=ground(true)
  if(page.length>512000)throw Error('Site preview too large '+page.length)
  fs.writeFileSync('sites.html',page)
  // Keep the full evidence viewer self-contained. Defer loading the second canvas.
  const embedded=ground(false).replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;')
  const button='<button id="siteOpen">Wreckage sites</button>'
  const panel=`<!--GROUND_START--><dialog id="siteModal" style="width:min(1100px,97%);max-height:95dvh">
  <div class="row"><h3>Wreckage sites</h3><button id="siteClose">Aircraft ×</button></div>
  <iframe id="siteFrame" title="Terrain and ground photographs" style="display:block;width:100%;height:min(850px,84dvh);border:0" data-page="${embedded}"></iframe>
  </dialog>
  <script>{
    const modal=document.getElementById('siteModal'),frame=document.getElementById('siteFrame')
    document.getElementById('siteClose').onclick=()=>modal.close()
    const show=()=>{if(!frame.srcdoc)frame.srcdoc=frame.dataset.page;modal.showModal()}
    document.getElementById('siteOpen').onclick=show
    if(location.hash==='#sites')show()
  }</script><!--GROUND_END-->`
  return html.replace('<button id="issues">',button+'<button id="issues">').replace('</body>',()=>panel+'</body>')
}
