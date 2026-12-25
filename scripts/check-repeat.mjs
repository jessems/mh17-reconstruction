// Verify the stored observations, extrema, model comparisons and offline interfaces.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
import {createHash} from 'node:crypto'
const read=p=>fs.readFileSync(p,'utf8'),dir='evidence/repeat/',json=p=>JSON.parse(read(p+'.json'))
const csv=p=>read(dir+p+'.csv').trim().split('\n').slice(1).map(s=>s.split(','))
const m=json(dir+'model'),s=json('src/repeat'),geo=json(dir+'geometry'),cal=json(dir+'calibration')
const cams=json('evidence/aircraft/cameras').panel
const html=read('repeat.html'),decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const embed=page=>decode(page.match(/id="otherRims" hidden data-content="([^"]+)"/)[1])
assert.equal(embed(read('aircraft.html')),html)
assert.equal(embed(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1])),html)
assert(Buffer.byteLength(html)<512000)
assert.equal(csv('sources').length,22)
for(const [area,n,file,x,y,x1,y1,sha,src,orig] of csv('sources')){
 assert.equal(createHash('sha256').update(fs.readFileSync(file)).digest('hex'),sha)
 assert.equal(cams[n].sourceHash,orig)
 assert.equal(cams[n].source,src)
 assert.deepEqual([x,y,x1,y1].map(Number),s.areas[area].boxes[n]||s.extra[n].box)
 assert.equal(Buffer.from(m.images[area][n],'base64').subarray(8,12).toString(),'WEBP')
}
const dot=(u,v)=>u.reduce((r,x,i)=>r+x*v[i],0),sub=(u,v)=>u.map((x,i)=>x-v[i])
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
const dist=(a,b)=>Math.hypot(...sub(a,b))
function close(a,b,eps=2e-6){assert(Math.abs(a-b)<eps,a+' vs '+b)}
function project(n,p){
 const {M,focal,k}=cams[n]
 const [x,y,z]=M.map(r=>dot(r,[...p,1]))
 assert(z>0)
 const h=focal*(1+k*(x*x+y*y)/(z*z))/(2*z)
 return [(512+x*h)*4.5-.5,(288+y*h)*4.5-.5]
}
function height(g,[a,b,c,p]){
 const n=cross(sub(b,a),sub(c,a))
 return dot(sub(p,a),n)/dot(g.basis.map(a=>a[2]),n)/g.unit
}
const obs=(area,k)=>s.areas[area].targets[k]||s.areas[area].controls[k]
for(const [area,k,n,x,y,u,v,err,kind] of csv('readings')){
 assert.deepEqual(obs(area,k)[n],[+x,+y])
 assert.equal(kind==='prediction',n==='J014')
 const fit=project(n,geo[area].world[k])
 close(+u,fit[0]);close(+v,fit[1]);close(+err,dist(fit,[+x,+y]))
}
for(const [area,n,pick,k,x,y,u,v,err] of csv('extra')){
 assert.deepEqual(s.extra[n].points[pick],[+x,+y])
 const q=project(n,geo[area].world[k])
 close(q[0],+u);close(q[1],+v);close(dist(q,[+x,+y]),+err)
}
for(const [area,k,i,a,b,c,d,sum,shape,wa,wb,wc,h] of csv('triangles')){
 if(!(k in s.areas[area].targets))continue
 const g=geo[area],pts=[a,b,c,k].map(j=>g.world[j])
 close(height(g,pts),+h)
 close(+wa + +wb + +wc,1)
 assert(+shape>=.1&&Math.min(wa,wb,wc)>=.02)
 assert(![a,b,c].includes(k))
}
let extremes=0
for(const [area,k,i,a,b,c,w,count,status,l,h] of csv('bounds')){
 const g=geo[area],t=m.areas[area].tests[k],labels=[a,b,c,k],id=[k,i,w,count].join('/')
 assert.deepEqual(t.tri[i-1],[a,b,c])
 const bounds=t[+count===3?'bounds':'check'][m.widths.indexOf(+w)][i-1]
 assert.equal(bounds===null,status!=='ok')
 if(status!=='ok')continue
 close(+l,bounds[0]);close(+h,bounds[1])
 if(!(k in s.areas[area].targets))continue
 for(const [j,pts] of g.witness[id].entries()){
  close(height(g,pts),j?+h:+l)
  for(const [index,point] of pts.entries())for(const n of s.views.slice(0,+count)){
   const delta=sub(project(n,point),obs(area,labels[index])[n])
   assert(Math.max(...delta.map(Math.abs))<=+w+.003)
  }
  extremes++
 }
}
assert.equal(cal.models.length,6)
const panel=json('evidence/aircraft/panel-points')
function checkRows(c,boxes,count){
 assert.equal(new Set(c.panel_rows_1based).size,count)
 assert.equal(c.tracks.length,count)
 const seen=new Set()
 for(const [i,row] of c.panel_rows_1based.entries()){
  const sample=panel[row-1]
  assert.equal(sample[0],c.tracks[i])
  const frames=new Set()
  for(const [n,x,y] of sample.at(-1))if(s.views.includes(n)){
   const [x0,y0,x1,y1]=boxes[n],u=x*2.25-.5,v=y*2.25-.5
   assert(u<x0||u>=x1||v<y0||v>=y1)
   assert(!seen.has([n,x,y].join()))
   seen.add([n,x,y].join())
   frames.add(n)
  }
  assert.equal(frames.size,4)
 }
}
checkRows(cal,cal.excluded,76)
checkRows(json('evidence/edge-depth/calibration'),s.areas.gap.boxes,350)
const wide=csv('wide'),alt=csv('alternatives')
assert.equal(wide.length,6196)
for(const [k,w,total,behind,ahead] of [['H2b',4,20,20,0],['H2b',6,20,20,0],['V2c',4,151,0,151],['V2c',6,151,0,6]]){
 const all=wide.filter(r=>r[1]===k&&r[2]==='all'&&+r[7]===w&&r[9]==='ok')
 assert.deepEqual([all.length,all.filter(r=>+r[11]<0).length,all.filter(r=>+r[10]>0).length],[total,behind,ahead])
}
for(const [k,w,total,fit,behind] of [['H2b',4,96,0,0],['H2b',6,96,9,9],['H2b',8,96,28,18],['V2c',4,2,1,0],['V2c',6,2,1,0]]){
 const rows=alt.filter(r=>r[0]===k&&+r[7]===w)
 assert.deepEqual([new Set(rows.map(r=>r.slice(1,6).join())).size,rows.filter(r=>r[8]!=='unresolved').length,rows.filter(r=>r[8]==='behind').length],[total,fit,behind])
}
const ctx=new Proxy({},{get:(_,prop)=>(...args)=>{
 for(const x of args)if(typeof x==='number')assert(Number.isFinite(x),prop)
 return {width:70}
}})
class El{
 constructor(){this.children=[];this.style={};this.checked=true;this.value='';this.complete=true;this.naturalWidth=500;this.clientWidth=840;this.clientHeight=700}
 getContext(){return ctx}
 setPointerCapture(){}
 append(x){this.children.push(x)}
 add(x){this.append(x)}
 replaceChildren(){this.children=[]}
 setAttribute(k,v){this[k]=v}
}
const nodes={},document={getElementById:id=>nodes[id]??=new El(),createElement:()=>new El()}
const env=vm.createContext({document,Image:El,Option:class{constructor(name,value){this.value=String(value)}}})
const run=code=>vm.runInContext(code,env)
run(html.split('<script>')[1].split('</script>')[0])
assert.match(nodes.summary.textContent,/6 of 8/)
assert.match(nodes.explain.textContent,/20 put the entire range behind/)
assert.match(nodes.extra.textContent,/0 of 96/)
let settings=0
for(const mode of ['bounds','check'])for(const wi of ['0','1','2','3']){
 nodes.mode.value=mode;nodes.width.value=wi;nodes.width.onchange()
 for(const id of nodes.site.children){
  nodes.site.value=id.value;nodes.site.onchange()
  for(const b of nodes.picks.children){
   b.onclick()
   const target=run('key'),a=run('by[key]')
   const row=csv('results').find(r=>r[0]===a&&r[1]===target&&+r[3]===m.widths[wi])
   assert.equal(run('summary(key).status'),row[mode==='check'?9:6])
   for(const tri of nodes.tri.children){
    nodes.tri.value=tri.value;nodes.tri.onchange()
    for(const n of nodes.camera.children){
     nodes.camera.value=n.value;nodes.detail.checked=settings%2===0;nodes.camera.onchange()
     for(const id of ['heading','result','summary','explain','caption','controls'])assert(!/undefined|NaN/.test(nodes[id].textContent))
     settings++
    }
   }
  }
 }
}
for(const k of ['lip','profile','reset','flap','notch','gap'])nodes[k].onclick()
nodes.locate.onclick()
assert.equal(run('locations.length'),9)
const [,x,y]=run('locations.find(q=>q[0]==="R2")')
nodes.pic.onclick({offsetX:x,offsetY:y})
assert.equal(run('key'),'R2a')
for(const [k,d] of Object.entries(m.details)){
 run("choose('"+k+"','"+d.view+"')")
 nodes.detail.checked=true;nodes.detail.onchange()
 assert.match(nodes.caption.textContent,/Lossless crop/)
 assert.equal(Buffer.from(d.image,'base64').subarray(12,16).toString(),'VP8L')
}
nodes.space.onpointerdown({clientX:1,clientY:2})
nodes.space.onpointermove({clientX:24,clientY:30});nodes.space.onpointerup()
nodes.space.onkeydown({key:'ArrowLeft',preventDefault(){}})
nodes.marks.checked=false;nodes.marks.onchange()
console.log('Verified both viewer embeds, 22 crop hashes,',extremes,'extrema, camera exclusions, 98 fifth-view alternatives and',settings,'viewer settings')
