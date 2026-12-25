// Reproject saved geometry independently. Re-read the native PNGs to check
// brightness, endpoint errors and the displaced paths without the route finder.
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
const dir='evidence/joins/',read=p=>fs.readFileSync(p,'utf8'),json=p=>JSON.parse(read(p+'.json'))
const csv=k=>read(dir+k+'.csv').trim().split('\n').slice(1).map(x=>x.split(','))
const d=json('src/joins'),geo=json(dir+'geometry'),cams=json('evidence/aircraft/cameras').panel
const old=json('src/repeat').areas,edge=json('src/edge-depth').front
const html=read('joins.html')
const decode=v=>v.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const embedded=v=>decode(v.match(/id="joinView" hidden data-content="([^"]+)"/)[1])
assert.equal(embedded(read('aircraft.html')),html)
assert.equal(embedded(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1])),html)
assert(Buffer.byteLength(html)<512000)
const gray={},boxes={}
for(const [g,n,path,x,y,right,bottom,sha,src,orig] of csv('sources')){
 assert.equal(createHash('sha256').update(fs.readFileSync(path)).digest('hex'),sha)
 assert.equal(cams[n].sourceHash,orig)
 assert.equal(cams[n].source,src)
 const rgb=execFileSync('convert',[path,'-depth','8','rgb:-'],{maxBuffer:6e6})
 const a=gray[g+n]=new Uint8Array(rgb.length/3)
 assert.equal(a.length,(right-x)*(bottom-y))
 for(let j=0,i=0;j<a.length;j++,i+=3)a[j]=(rgb[i]*19595+rgb[i+1]*38470+rgb[i+2]*7471+32768)>>16
 boxes[g+n]=[+x,+y,right-x,bottom-y]
}
function close(x,y,e=2e-5){assert(Math.abs(x-y)<e,x+' vs '+y)}
const dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0)
const diff=(p,q)=>p.map((v,i)=>v-q[i])
const obs=(g,n,k)=>(old[g].controls[k]||old[g].targets[k]||edge[k])[n]
function project(g,n,p){
 const {M,focal,k}=cams[n],a=geo.areas[g]
 const x=a.center.map((v,i)=>v+geo.unit*dot(a.basis[i],p))
 const [u,v,z]=M.map(r=>dot(r,[...x,1]))
 assert(z>0)
 const m=focal*2.25*(1+k*(u*u+v*v)/(z*z))/z
 return [u*m+2303.5,v*m+1295.5]
}
function sample(g,n,point){
 const [l,t,w,h]=boxes[g+n],im=gray[g+n]
 const [u,v]=project(g,n,point),x=u-l,y=v-t,i=Math.floor(x),j=Math.floor(y)
 assert(i>=0&&j>=0&&i<w-1&&j<h-1)
 const r=i+j*w,s=r+w
 return ((i+1-x)*im[r]+(x-i)*im[r+1])*(j+1-y)+((i+1-x)*im[s]+(x-i)*im[s+1])*(y-j)
}
const examples={}
for(const [g,num,w,tag,k,a,b,c,z,x,y,h,v,err] of csv('witnesses')){
 const pt=[+x,+y,+h]
 const dev=Math.max(...d.views.slice(0,+num).flatMap(n=>diff(project(g,n,pt),obs(g,n,k)).map(Math.abs)))
 close(dev,+err,.0001)
 assert(dev<+w+.003)
 close(dot(pt,[+a,+b,+c])-z,+v)
 if(!d.areas[g].ends.includes(k))close(+v,0)
 ;(examples[[g,num,w,tag]]??={})[k]=+v
}
for(const [g,n,w,frame,a,b,total,missing,f,l,flat,lo,hi,equal] of csv('planes')){
 if(missing)continue
 for(const [key,value] of [['min',lo],['max',hi],['equal',0]]){
  const p=examples[[g,n,w,key]]
  if(key==='equal'&&equal!=='possible'){assert(!p);continue}
  close(p[a]-p[b],+value)
  if(key==='equal'&&flat==='possible')close(p[a],0)
 }
}
const choices=csv('choices').filter(r=>r[0]==='high'&&r[2]==='5'&&r[10]==='ok')
for(const [w,count] of [[4,0],[6,9],[8,28]]){
 const good=choices.filter(r=>+r[1]===w)
 assert.equal(good.length,count)
 assert(good.every(r=>+r[11]>0&&r[13]==='excluded'))
}
const oc=csv('omissions').filter(r=>r[0]==='gap')
assert.equal(oc.length,16)
assert(oc.every(r=>r[5]==='excluded'&&r[8]==='possible'))
const paths=json(dir+'paths'),changes=json(dir+'alternates')
let checks=0,curves=0
function remeasure(g,path){
 const names=[...d.views,d.areas[g].extra]
 const levels=names.map(()=>255)
 for(let i=0;i<path.length-1;i++){
  const p=path[i],q=path[i+1]
  const steps=Math.ceil(4*Math.max(...names.map(n=>Math.hypot(...diff(project(g,n,p),project(g,n,q))))))
  for(let j=0;j<=steps;j++){
   const v=p.map((x,h)=>x+(q[h]-x)*j/steps)
   names.forEach((n,l)=>{levels[l]=Math.min(levels[l],sample(g,n,v));checks++})
  }
 }
 return levels
}
for(const [g,group] of Object.entries(paths))for(const [k,routes] of Object.entries(group)){
 for(const [count,t] of Object.entries(routes)){
  const ends=d.areas[g].routes[k][1].split(' ')
  for(const j of [0,-1])for(const n of d.views){
   const p=project(g,n,t.points.at(j))
   assert(Math.max(...diff(p,obs(g,n,ends.at(j))).map(Math.abs))<=6.0001)
  }
  remeasure(g,t.points).forEach((v,i)=>close(v,t.low[i],.003))
  const a=changes[g][k]
  if(count==='5'&&a){
   const alt=structuredClone(t.points)
   for(const [i,j] of a.portion.entries())alt[j][2]+=a.offsets[i]
   close(Math.abs(alt[a.idx][2]-t.points[a.idx][2]),.25)
   const limit=Math.min(...remeasure(g,alt))
   close(limit,a.limit,.003)
   assert(limit>=a.base-.003)
   curves++
  }
 }
}
const ctx=new Proxy({},{get:()=> (...args)=>{for(const t of args)if(typeof t==='number')assert(Number.isFinite(t))}})
class El{
 constructor(){this.children=[];this.value='';this.complete=true;this.naturalWidth=480;this.clientWidth=600}
 setPointerCapture(){}
 getContext(){return ctx}
 setAttribute(k,v){this[k]=v}
 replaceChildren(){this.children=[]}
 append(x){this.children.push(x)}
 add(x){this.append(x)}
}
const nodes={},document={getElementById:id=>nodes[id]??=new El(),createElement:()=>new El()}
for(const k of ['bend','marks'])document.getElementById(k).checked=true
const scope=vm.createContext({document,Image:El,atob,Option:class{constructor(n,v){this.value=v}}})
const run=js=>vm.runInContext(js,scope)
run(html.split('<script>')[1].split('</script>')[0])
let cases=0
for(const b of nodes.sites.children){
 b.onclick()
 for(const pad of ['2.5','4','6','8']){
  nodes.pad.value=pad;nodes.pad.onchange()
  if(!nodes.example.disabled){nodes.example.checked=true;nodes.example.onchange();nodes.profile.onclick()}
  nodes.reset.onclick()
 }
 nodes.pad.value='6';nodes.pad.onchange()
 for(const route of nodes.route.children)for(const n of ['4','5']){
  nodes.route.value=route.value;nodes.fit.value=n;nodes.fit.onchange()
  for(const view of nodes.photo.children){
   nodes.photo.value=view.value;nodes.zoom.checked=cases%2===1;nodes.photo.onchange()
   for(const field of ['answer','detail','legend','caption','stats','note']){
    const element=nodes[field],text=element.textContent||element.innerHTML
    assert(text&&!/NaN|undefined/.test(text))
   }
   cases++
  }
  nodes.dark.onclick();nodes.fifthSpot.onclick()
  if(!nodes.different.disabled)nodes.different.onclick()
 }
}
nodes.trace.onclick({offsetX:212});nodes.space.onpointerdown({clientX:5,clientY:2});nodes.space.onpointermove({clientX:24,clientY:9});nodes.space.onpointerup()
console.log('Verified both embeds,',Object.keys(gray).length,'crop assignments,',Object.keys(examples).length,'geometric examples,',checks,'brightness samples,',curves,'displaced paths and',cases,'photo settings')
