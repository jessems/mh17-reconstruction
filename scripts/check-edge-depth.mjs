// Cross-check the signed heights, all recorded extrema, camera fits, rear transfers and viewer.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import vm from 'node:vm'
import {createHash} from 'node:crypto'
const read=p=>fs.readFileSync(p,'utf8'),dir='evidence/edge-depth/'
const json=f=>JSON.parse(read(f+'.json')),data=f=>json(dir+f)
const csv=k=>read(dir+k+'.csv').trim().split('\n').slice(1).map(line=>line.split(','))
const m=data('model'),g=data('geometry'),s=json('src/edge-depth'),cams=json('evidence/aircraft/cameras').panel
const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const embedded=s=>decode(s.match(/id="edgeDepth" hidden data-content="([^"]+)"/)[1])
const html=read('edge-depth.html')
assert.equal(embedded(read('aircraft.html')),html)
assert.equal(embedded(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1])),html)
assert(Buffer.byteLength(html)<512000)
for(const [n,p,box,sha] of csv('sources')){
 assert.equal(createHash('sha256').update(fs.readFileSync(p)).digest('hex'),sha)
 assert.ok(m.images[n])
}
const mul=(u,k)=>u.map(x=>x*k),sub=(u,v)=>u.map((x,i)=>x-v[i]),dot=(u,v)=>u.reduce((r,x,i)=>r+x*v[i],0)
const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a],dist=(u,v)=>Math.hypot(...sub(u,v))
function close(x,y,tol=1e-5){assert(Math.abs(x-y)<tol,x+' vs '+y)}
function project(q,cam,f,k){
 const [x,y,z]=cam.map(r=>dot(r,[...q,1]))
 assert(z>0)
 const a=f*(1+k*(x*x+y*y)/(z*z))/z
 return [(512+a*x)*4.5-.5,(288+a*y)*4.5-.5]
}
function height(points,k,refs,axis,unit){
 const [a,b,c]=refs.map(n=>points[n]),n=cross(sub(b,a),sub(c,a))
 return dot(sub(points[k],a),n)/dot(axis,n)/unit
}
const axis=g.basis.map(v=>v[2])
for(const k of Object.keys(m.points)){
 for(let j=0;j<3;j++)close(m.points[k][j],dot(sub(g.world[k],g.center),g.basis.map(v=>v[j]))/g.unit)
}
const witnesses=csv('witnesses')
let extremes=0
for(const [k,trials] of Object.entries(m.depths))for(const [i,t] of trials.entries()){
 close(height(g.world,k,t.refs,axis,g.unit),t.h)
 close(t.weights.reduce((a,b)=>a+b),1)
 for(const [idx,v] of t.bounds.entries()){
  if(!v)continue
  const w=m.widths[idx]
  for(const [side,limit] of v.entries()){
   const rows=witnesses.filter(r=>r[0]===k&&+r[1]===i&&+r[2]===w&&r[3]===(side?'max':'min'))
   const q=Object.fromEntries(rows.map(r=>[r[5],r.slice(6).map(Number)]))
   assert.equal(Object.keys(q).length,4)
   close(height(q,k,t.refs,axis,g.unit),limit,.00004)
   for(const [key,p] of Object.entries(q))for(const n of s.fit){
    const c=cams[n],miss=sub(project(p,c.M,c.focal/2,c.k),s.front[key][n])
    assert(Math.max(...miss.map(Math.abs))<=w+.001)
   }
   extremes++
  }
 }
}
assert.equal(extremes,136)
const alt=data('calibration')
assert.equal(alt.tracks.length,350)
for(const v of alt.models){
 for(const k of Object.keys(s.tests))close(height(v.xyz,k,s.tests[k][0].split(' '),v.axis,v.pitch),v.depths[k])
 for(const [j,x] of Object.entries(v.xyz)){
  const e=s.fit.map((n,i)=>dist(project(x,v.poses[i],v.factor*cams[n].focal/2,v.k),s.front[j][n]))
  close(Math.max(...e),v.residuals[j])
 }
}
const rear=json('src/behind').rear
const pairs=csv('pairs')
for(const [i,t] of g.poses.entries()){
 const back=q=>t.cameras.map((c,j)=>sub(project(q,c,t.focal,cams.J007.k),Object.values(rear)[j].slice(0,2)))
 for(const [j,k] of m.target_ids.entries())for(const [side,p] of back(g.world[k]).entries())close(dist(p,m.rear[i].pred[side][j]),0)
 const path=[]
 for(const [a,b] of [['A','K'],['K','B']])for(let j=0;j<=100;j++)path.push(back(sub(g.world[a],mul(sub(g.world[a],g.world[b]),j/100))))
 for(const row of pairs.filter(r=>+r[0]===i)){
  const q=s.candidates[row[2]]
  const err=p=>Math.max(...q.map((p0,side)=>dist(p0,p[side])))
  close(err(back(row.slice(4,7).map(Number))),+row[3],.001)
  close(Math.min(...path.map(err)),+row[7])
  for(const [j,k] of m.target_ids.entries())close(err(back(g.world[k])),+row[9+j])
 }
}
assert.equal(pairs.length,198)
const ctx=new Proxy({},{get:()=> (...xs)=>{for(const v of xs)if(typeof v==='number')assert(Number.isFinite(v))}})
class El{
 constructor(){this.children=[];this.style={}}
 getContext(){return ctx}
 append(...xs){this.children.push(...xs)}
 add(x){this.append(x)}
 replaceChildren(){this.children=[];this.value=''}
 setAttribute(k,v){this[k]=v}
 decode(){return new Promise(()=>{})}
 setPointerCapture(){}
}
const nodes={},document={getElementById:id=>nodes[id]??=new El(),createElement:()=>new El()}
for(const k of ['guides','scatter'])document.getElementById(k).checked=true
const scope=vm.createContext({document,Image:El,Option:class{constructor(n,v){this.value=v}}})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],scope)
vm.runInContext('ready=true',scope)
let count=0
function update(){
 nodes.guides.checked=(count++%2)===0;nodes.guides.onchange()
 for(const id of ['summary','heading','result','limit','key'])assert(nodes[id].textContent&&!/NaN|undefined/.test(nodes[id].textContent))
}
for(const mode of ['front','flat']){
 nodes[mode].onclick()
 for(const k of 'FUK'){
  nodes[k].onclick()
  for(const {value} of nodes.source.children){
   nodes.source.value=value;nodes.source.onchange()
   if(mode==='flat'){update();continue}
   for(const t of nodes.triangle.children)for(const w of nodes.width.children){
    nodes.width.value=w.value;nodes.triangle.value=t.value;nodes.stretch.checked=(count%2)===1;update()
   }
  }
 }
}
nodes.front.onclick();nodes.side.onclick()
nodes.right.onpointerdown({clientX:10,clientY:1});nodes.right.onpointermove({clientX:75,clientY:4});nodes.right.onpointerup()
nodes.reset.onclick();nodes.back.onclick()
for(const t of nodes.case.children)for(const w of nodes.candidate.children){
 nodes.case.value=t.value;nodes.candidate.value=w.value;update()
}
assert.equal(count,507)
console.log('Verified two embeds, ten crop hashes,',extremes,'depth extrema, six camera refits,',pairs.length,'rear tests and',count,'viewer settings')
