// Reproject independently of the Python analysis and check both aircraft embeds.
import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const read=f=>fs.readFileSync(f,'utf8'),json=f=>JSON.parse(read(f+'.json'))
const rows=id=>read('evidence/'+id+'.csv').trim().split('\n').slice(1).map(x=>x.split(','))
const m=json('evidence/rearline/model'),cam=json('evidence/aircraft/cameras').panel
const page=read('rearline.html'),js=page.split('<script>')[1].split('</script>')[0]
const decode=v=>v.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
function embed(doc){
 assert(doc.includes("rearline:by('rearLineView')")&&doc.includes('id="rearline"'))
 assert.equal(decode(doc.match(/id="rearLineView" hidden data-content="([^"]+)"/)[1]),page)
}
embed(read('aircraft.html'))
embed(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1]))
assert(Buffer.byteLength(page)<=512000)
const D=JSON.parse(js.split('const D=')[1].split('\n')[0]),imgs={},boxes={}
const back=['J058','J075'],spec=json('src/rearline'),front=json('src/texture')
for(const [n,file,x,y,r,b,sha,orig,digest] of rows('rearline/sources')){
 assert.equal(createHash('sha256').update(fs.readFileSync(file)).digest('hex'),sha)
 if(cam[n]){
  assert.equal(cam[n].source,orig);assert.equal(cam[n].sourceHash,digest)
 }else{
  const v=rows('behind/sources').find(v=>v[0]===n+'.png')
  assert.equal(v[3],orig);assert.equal(v[4],digest)
 }
 const i=['J007',...back].indexOf(n)
 if(i<0)continue
 const w=r-x,h=b-y
 boxes[n]=[+x,+y]
 const raw=execFileSync('convert',[file,'-depth','8','rgb:-'],{maxBuffer:6e6}),gray=new Uint8Array(w*h)
 assert.equal(raw.length,w*h*3)
 for(let k=0,j=0;k<gray.length;k++,j+=3)gray[k]=(19595*raw[j]+38470*raw[j+1]+7471*raw[j+2]+32768)>>16
 imgs[n]={raw,gray,w,h}
 const [l,t,u,v]=D.tiles[i],rgb=execFileSync('convert',['webp:-','-depth','8','rgb:-'],{input:Buffer.from(D.photos[i],'base64')})
 assert.equal(rgb.length,(u-l)*(v-t)*3)
 for(let j=t;j<v;j++)assert(rgb.subarray((j-t)*(u-l)*3,(j-t+1)*(u-l)*3).equals(raw.subarray((j*w+l)*3,(j*w+u)*3)))
}
function close(a,b,eps=2e-5){assert(Math.abs(a-b)<eps,a+' vs '+b)}
const check=(a,b,eps)=>a.forEach((t,i)=>close(t,b[i],eps))
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const mul=(a,k)=>a.map(x=>x*k),sub=(a,b)=>a.map((x,i)=>x-b[i]),add=(a,b)=>a.map((x,i)=>x+b[i])
const norm=v=>Math.hypot(...v),mix=(a,b,k)=>add(a,mul(sub(b,a),k))
const mv=(M,v)=>M.map(r=>dot(r,v)),T=A=>A[0].map((v,j)=>A.map(r=>r[j]))
const world=q=>add(m.center,mul(mv(m.basis,q),m.unit))
const rot=M=>M.map(r=>r.slice(0,3))
const eye=M=>mv(T(rot(M)),M.map(r=>-r[3]))
const principal=[2303.5,1295.5]
function undist(n,q,f){
 const v=mul(sub(add(q,boxes[n]),principal),1/f)
 let a=v
 for(let i=0;i<12;i++)a=mul(v,1/(1+m.radial*dot(a,a)))
 return [...a,1]
}
const plane=rows('texture/contacts').find(r=>r[0]==='4'&&r[1]==='6'&&r[2]==='0.025').slice(5,9).map(Number)
function onPlane(q){
 const M=cam.J007.M,r=undist('J007',q,2.25*cam.J007.focal)
 const o=mul(mv(T(m.basis),sub(eye(M),m.center)),1/m.unit)
 const d=mv(T(m.basis),mv(T(rot(M)),r))
 return add(o,mul(d,(plane[3]-dot(o,plane))/dot(d,plane)))
}
const seg=[front.marks.cross[0],front.marks.tip[0]]
seg.forEach((q,i)=>{check(q,m.front[i]);check(onPlane(q),m.line[i])})
check(mix(...m.line,.5),m.mid)
function project(p,j,q){
 const v=mv(p.cameras[j],[...world(q),1])
 assert(v[2]>0)
 const u=mul(v.slice(0,2),1/v[2])
 return sub(add(principal,mul(u,p.focal*4.5*(1+m.radial*dot(u,u)))),boxes[back[j]])
}
function pixel(n,[x,y],rb=false){
 const {w,h,raw,gray}=imgs[n],i=Math.floor(x),k=Math.floor(y),a=x-i,b=y-k
 assert(i>=0&&k>=0&&i+1<w&&k+1<h)
 const get=j=>rb?raw[3*j]-raw[3*j+2]:gray[j]
 const along=j=>get(j)*(1-a)+get(j+1)*a
 return along(k*w+i)*(1-b)+along(k*w+i+w)*b
}
const [dx,dy]=sub(seg[1],seg[0]),across=mul([-dy,dx],1/Math.hypot(dx,dy))
const samples=[[-4,-3],[-1,0,1],[3,4]].map(g=>g.flatMap(z=>Array.from({length:15},(_,i)=>onPlane(add(mix(...seg,(i+3)/20),mul(across,z))))))
const sections=rows('rearline/sections'),angles=rows('rearline/orientation')
const counts={},cases=[...m.poses,...m.locked]
assert.equal(m.poses.length,32);assert.equal(m.locked.length,26)
for(const [id,p] of cases.entries()){
 const locked=id>=32,shown=locked?D.locked[id-32]:D.poses[id]
 if(!locked){
  const tag=p.sight.map(s=>s.state).join(' ')
  counts[tag]=(counts[tag]||0)+1
 }
 for(const [j,n] of back.entries()){
  check(world(p.eyes[j]),eye(p.cameras[j]))
  const q=project(p,j,m.mid),v=p.sight[j]
  check(q,shown.centres[j]);check(p.eyes[j],shown.eyes[j])
  if(!locked){
   const row=sections[id*2+j]
   check(q,row.slice(2,4).map(Number));assert.equal(row[11],v.state)
   check(shown.bounds[j],angles.filter(r=>+r[0]===id&&r[1]===n).map(r=>+r[5]))
  }
  for(const k of [0,1]){
   const b=project(p,j,p.cut[k])
   check(project(p,j,m.line[k]),shown.projection[j][k])
   check(p.cut[k],shown.cut[k]);check(b,shown.edges[j][k])
   const ray=t=>undist(n,t,4.5*p.focal),e=spec.edges[j][k].map(ray),y=ray(b)
   // Each cut point must land on a traced segment in corrected coordinates.
   assert(e.slice(1).some((a,i)=>{
    const d=sub(a,e[i]),t=dot(sub(y,e[i]),d)/dot(d,d)
    return t>=0&&t<=1&&norm(sub(y,mix(e[i],a,t)))<1e-8
   }))
  }
  const ray=mix(p.eyes[j],m.mid,v.s)
  check(ray,mix(...p.cut,v.t))
  const state=v.t<0||v.t>1?'outside':v.s>0&&v.s<1?'before':'beyond'
  assert.equal(v.state,state);assert.equal(shown.sight[j].state,state)
  if(state!=='outside'){
   check(ray,v.point);check(project(p,1-j,ray),v.other)
   close(norm(sub(ray,m.mid))*Math.sign(1-v.s),v.gap)
  }
  close(pixel(n,q,true),v.red)
  const levels=samples.map(pts=>pts.reduce((s,x)=>s+pixel(n,project(p,j,x)),0)/pts.length)
  check(levels,p.profile[j].levels)
  close(Math.min(levels[0],levels[2])-levels[1],shown.profile[j].dip)
  close(norm(sub(...p.projection[j])),shown.profile[j].length)
 }
}
assert.deepEqual(counts,{'outside before':16,'outside outside':13,'before before':2,'beyond beyond':1})
function relative(p){
 const A=rot(p.cameras[0]),B=rot(p.cameras[1]),base=mv(B,sub(eye(p.cameras[0]),eye(p.cameras[1])))
 return [...B.flatMap(v=>mv(A,v)),...mul(base,1/norm(base))]
}
const baseline=relative(m.poses[0]),fixedRows=rows('rearline/locked')
for(const [i,p] of m.locked.entries()){
 check(relative(p),baseline,1e-9)
 check(sub(p.centres[1],m.locked[0].centres[1]),[i,0],1e-6)
 close(p.rail,m.poses[0].rail,1e-9)
 assert.deepEqual(p.states.map(x=>x[1]),[9,11,13].map(t=>i<t?'before':'outside'))
 assert.deepEqual(p.states.map(x=>x[1]),fixedRows[i].slice(10,13))
 assert(+fixedRows[i][20]<1e-7)
 close(p.change,100*(p.cost/m.locked[0].cost-1))
}
close(m.locked[13].change,.45915145)
const matches=rows('rearline/matches'),hold=rows('rearline/holdout').slice(0,85)
assert.equal(matches.length,133);assert.equal(matches.filter(r=>+r[5]).length,130)
assert.equal(matches.filter(r=>+r[5]===0&&Math.abs(+r[6])>150).length,3)
const unique=new Map(rows('behind/rail1').map((r,i)=>[r.slice(0,4).join(','),hold[i]]))
assert.equal(unique.size,82)
function median(k){const v=Array.from(unique.values(),x=>Math.abs(+x[k])).sort((a,b)=>a-b);return (v[40]+v[41])/2}
check([median(3),median(4)],[1.66846242,.414964675])
console.log('Verified two embeds, six source crops, three pixel-exact tiles, 116 sightlines, 12,180 grey samples and the shared rear geometry of all 26 shifts')

// Exercise event handlers at both layout sizes. Throw on any nonfinite draw.
const nodes={}
let draws=0
const ctx=new Proxy({},{get:(_,k)=>(...values)=>{
 if(k==='drawImage')draws++
 for(const v of values)if(typeof v==='number')assert(Number.isFinite(v),k)
}})
class Element{
 constructor(){this.clientWidth=360;this.clientHeight=195;this.children=[]}
 appendChild(x){this.children.push(x)}
 add(x){this.children.push(x)}
 setAttribute(k,v){this[k]=v}
 setPointerCapture(){}
 getContext(){return ctx}
 set src(v){assert(v.startsWith('data:image/webp;base64,'));this.onload()}
}
for(const r of page.matchAll(/id="([^"]+)"/g))nodes[r[1]]=new Element()
for(const n of ['marks','strip'])nodes[n].checked=true
const document={getElementById:k=>nodes[k],createElement:()=>new Element()}
const scope=vm.createContext({document,Image:Element,Option:Element,window:{addEventListener(){},devicePixelRatio:2}})
vm.runInContext(js,scope)
assert.equal(nodes.choices.children.length,32)
assert(nodes.outcome.textContent.includes('4.44 spacings'))
for(const width of [140,380]){
 for(const id of ['rear0','rear1','front','scene','chart'])nodes[id].clientWidth=width
 for(const k of ['marks','range','zoom','boost','strip']){
  nodes[k].checked=!nodes[k].checked;nodes[k].onchange()
 }
 for(const [j,e] of nodes.choices.children.entries()){
  e.onclick();assert.equal(nodes.fit.value,String(j))
  assert(nodes.quality.textContent.startsWith(m.poses[j].name))
  assert.equal(e['aria-pressed'],'true')
  nodes.orbit.onclick();nodes.flat.onclick()
 }
 for(let i=0;i<=25;i++){
  nodes.shift.value=String(i);nodes.shift.oninput()
  assert(nodes.testText.textContent.includes([9,11,13].filter(k=>k>i).length+' of 3'))
  assert(!/undefined|NaN/.test(nodes.outcome.textContent))
 }
 nodes.nine.onclick();assert.equal(nodes.fit.value,'5')
 nodes.flip.onclick();assert(nodes.outcome.textContent.includes('ordering'))
 nodes.both.onclick();assert.equal(nodes.fit.value,'4')
 nodes.test.onclick();assert(nodes.testText.textContent.includes('0.46%'))
 nodes.mainFit.onclick();assert.equal(nodes.shift.value,'0')
 nodes.front.onclick();nodes.rear1.onclick()
 nodes.fit.value='15';nodes.fit.onchange();assert(nodes.quality.textContent.startsWith('Omit tip'))
 nodes.scene.onpointerdown({pointerId:1,clientX:40,clientY:60})
 nodes.scene.onpointermove({clientX:95,clientY:114})
 nodes.scene.onpointerup()
 nodes.scene.onkeydown({key:'ArrowLeft',preventDefault(){}})
}
assert(draws>390)
console.log('Verified all fits and slider settings at two widths, overlay toggles, camera rotation and '+draws+' image draws')
