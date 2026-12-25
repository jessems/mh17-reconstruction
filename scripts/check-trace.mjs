import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {execFileSync} from 'node:child_process'
const read=f=>fs.readFileSync(f,'utf8'),json=f=>JSON.parse(read(f+'.json')),m=json('evidence/trace/model')
const page=read('trace.html'),js=page.split('<script>')[1].split('</script>')[0]
const decode=x=>x.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
function checkEmbed(doc){
 assert(doc.includes("trace:by('traceView')"))
 assert.equal(decode(doc.match(/id="traceView" hidden data-content="([^"]+)"/)[1]),page)
}
checkEmbed(read('aircraft.html'))
checkEmbed(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1]))
assert(Buffer.byteLength(page)<=512000)
const D=JSON.parse(js.split('const D=')[1].split('\n')[0])
const rows=n=>read('evidence/'+n+'.csv').trim().split('\n').slice(1).map(v=>v.split(','))
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),sub=(a,b)=>a.map((v,i)=>v-b[i]),add=(a,b)=>a.map((v,i)=>v+b[i]),mul=(a,k)=>a.map(v=>v*k),norm=a=>Math.hypot(...a),unit=a=>mul(a,1/norm(a))
const close=(a,b,e=1e-5)=>assert(Math.abs(a-b)<e,a+' vs '+b),near=(a,b,e)=>a.forEach((v,i)=>close(v,b[i],e))
const images={},cameras=json('evidence/aircraft/cameras').panel
for(const [n,src,sha,x,y,u,v,hash] of rows('trace/sources')){
 const file='evidence/trace/'+n+'-long.png'
 assert.equal(createHash('sha256').update(fs.readFileSync(file)).digest('hex'),hash)
 assert.equal(cameras[n].source,src);assert.equal(cameras[n].sourceHash,sha)
 assert.deepEqual(m.camera[n],cameras[n].M)
 if(!D.ids.includes(n))continue
 const rgb=execFileSync('convert',[file,'-depth','8','rgb:-'])
 assert(execFileSync('convert',['webp:-','-depth','8','rgb:-'],{input:Buffer.from(D.pics[n],'base64')}).equals(rgb))
 const gray=new Uint8Array((u-x)*(v-y))
 for(let i=0,j=0;i<gray.length;i++,j+=3)gray[i]=(19595*rgb[j]+38470*rgb[j+1]+7471*rgb[j+2]+32768)>>16
 images[n]={gray,w:u-x}
}
function project(n,q){
 const world=m.center.map((c,i)=>c+m.unit*dot(m.basis[i],q))
 const [x,y,z]=cameras[n].M.map(r=>dot(r,[...world,1]))
 const a=cameras[n].focal*2.25*(1+cameras[n].k*(x*x+y*y)/z**2)/z
 const [u,v]=D.photos[n].box
 return [2303.5-u+x*a,1295.5-v+y*a]
}
function ideal(n,q){
 const c=cameras[n],u=sub(add(q,D.photos[n].box),[2303.5,1295.5])
 let v=u
 for(let i=0;i<10;i++)v=mul(u,1/(1+c.k*dot(v,v)/(c.focal*2.25)**2))
 return v
}
function inside(n,q){
 const poly=D.outlines[n].map(x=>ideal(n,x)),[x,y]=ideal(n,project(n,q))
 let yes=false
 poly.forEach(([a,b],i)=>{
  const [c,d]=poly[(i+1)%poly.length]
  if((b>y)!==(d>y)&&x<a+(c-a)*(y-b)/(d-b))yes=!yes
 })
 return yes
}
const ridge=rows('trace/ridge')
assert.equal(ridge.length,235)
for(const [k,t] of m.tests.entries()){
 const [a,b]=t.seg,at=v=>add(a,mul(unit(sub(b,a)),v))
 const [l,r]=t.spans.four[0]
 const ok=v=>D.ids.every(n=>inside(n,at(v)))
 assert(!ok(l-.0001)&&ok(l+.0001)&&ok(r-.0001)&&!ok(r+.0001))
 for(let i=1;i<99;i++)assert(ok(l+(r-l)*i/100))
 for(const [j,n] of D.ids.entries()){
  assert(inside(n,t.q));near(project(n,t.q),D.tests[k].witness[n])
  t.seg.forEach((q,i)=>near(project(n,q),D.tests[k].screens[n][i]))
  if(t.err){
   const [p,q]=t.seg.map(v=>ideal(n,project(n,v))),[x,y]=unit(sub(q,p))
   const values=ridge.filter(r=>r[0]===n).map(([,u,v])=>dot(sub(ideal(n,[+u,+v]),p),[-y,x]))
   close(norm(values)/Math.sqrt(values.length),t.err[j])
  }
 }
}
const levels=rows('trace/contrast')
function gray(n,[x,y]){
 const img=images[n],i=Math.floor(x),j=Math.floor(y),a=x-i,b=y-j
 const interp=k=>(1-a)*img.gray[k*img.w+i]+a*img.gray[k*img.w+i+1]
 return interp(j)*(1-b)+interp(j+1)*b
}
for(const [n,x,y,t,L,M,R,delta] of levels){
 const [a,b]=m.tests[0].seg,at=v=>project(n,add(a,mul(unit(sub(b,a)),v)))
 const q=at(+t),[dx,dy]=unit(sub(at(+t+.0001),at(+t-.0001)))
 near(q,[+x,+y])
 const avg=offset=>offset.reduce((s,v)=>s+gray(n,add(q,[-v*dy,v*dx])),0)/3
 const l=avg([-6,-5,-4]),mid=avg([-1,0,1]),r=avg([4,5,6])
 near([l,mid,r,mid-Math.max(l,r)],[+L,+M,+R,+delta],.0002)
}
for(const [region,k] of [['gap',77],['core',232]])assert.equal(levels.filter(r=>r[8]===region&&+r[7]>0).length,k)
const sweep=rows('trace/sweep')
assert.equal(sweep.length,90)
for(const r of sweep)assert(+r[16]>.585&&+r[16]<.720&&+r[5]>9.41&&+r[5]<9.95)
const prior=rows('cockpit/angles')
for(const a of m.axes){
 const v=prior.filter(r=>r[0]===a.kind&&r[1]===a.view)
 near(a.angles,v.map(r=>+r[3]),.0051)
 const normals=a.angles.map(x=>[-Math.sin(x*Math.PI/180),Math.cos(x*Math.PI/180)])
 const residuals=normals.map((u,i)=>dot(u,sub(a.meet,a.C[i])))
 near(normals.reduce((s,u,i)=>add(s,mul(u,residuals[i])),[0,0]),[0,0])
 close(a.rms,norm(residuals)/Math.sqrt(3))
 for(const p of a.pairs)for(const i of [0,1,2])close(Math.abs(dot(normals[i],sub(p.point,a.C[i]))),i===p.other?p.miss:0)
}
console.log('Verified embeds, 8 hashes, 4 lossless tiles, 6 line fits, 424 profiles, 90 variants, 10 projected crossings and 30 pairs')
const nodes={},ctx=new Proxy({},{get:(_,k)=>(...vals)=>{for(const v of vals)if(typeof v==='number')assert(Number.isFinite(v),k)}})
class Element{
 constructor(){this.children=[];this.clientWidth=328;this.clientHeight=244;this.width=320;this.height=264}
 add(v){this.children.push(v)}
 appendChild(v){this.add(v)}
 setAttribute(k,v){this[k]=v}
 getContext(){return ctx}
 set src(v){assert(v.includes('image/webp'));this.onload()}
}
for(const m of page.matchAll(/id="([^"]+)"/g))nodes[m[1]]=new Element()
nodes.marks.checked=true;nodes.tilt.value='30'
vm.runInNewContext(js,{window:{addEventListener(){}},document:{getElementById:n=>nodes[n],createElement:()=>new Element()},Option:Element,Image:Element})
for(const b of nodes.views.children){
 b.onclick()
 for(let i=0;i<6;i++){
  nodes.fit.value=i;nodes.fit.onchange()
  for(const zoom of [true,false]){nodes.close.checked=zoom;nodes.close.onchange()}
 }
}
nodes.trio.onclick()
for(let i=0;i<10;i++){
 nodes.reading.value=i;nodes.reading.onchange()
 for(let t=-80;t<=80;t+=10){nodes.tilt.value=t;nodes.tilt.oninput();nodes.plan.onclick();nodes.side.onclick()}
}
nodes.stripe.onclick()
console.log('Verified 5 photo modes, 6 line settings, magnification and 170 path and tilt combinations')
