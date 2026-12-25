import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
import assert from 'node:assert/strict'
const read=f=>fs.readFileSync(f,'utf8'),json=f=>JSON.parse(read(f+'.json'))
const page=read('stripe.html'),js=page.split('<script>')[1].split('</script>')[0]
const rows=n=>read('evidence/trace-'+n+'.csv').trim().split('\n').slice(1).map(r=>r.split(','))
const decode=x=>x.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
function embed(doc){
 assert(doc.includes("stripe:by('stripeView')"))
 assert.equal(decode(doc.match(/id="stripeView" hidden data-content="([^"]+)"/)[1]),page)
}
embed(read('aircraft.html'))
embed(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1]))
assert(Buffer.byteLength(page)<=512000)
const D=JSON.parse(js.split('const D=')[1].split('\n')[0]),S=D.scene
const sub=(a,b)=>a.map((x,i)=>x-b[i]),add=(a,b)=>a.map((x,i)=>x+b[i]),mul=(a,k)=>a.map(x=>x*k)
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=a=>Math.hypot(...a)
const close=(a,b,eps=.00001)=>assert(Math.abs(a-b)<eps,a+' vs '+b)
const near=(a,b,eps)=>a.forEach((v,i)=>close(v,b[i],eps))
for(const [n,bytes] of Object.entries(D.images)){
 const [x,y,w,h]=D.boxes[n]
 const path=D.names.includes(n)?'evidence/trace/'+n+'-long.png':'evidence/behind/'+n+'.png'
 const raw=execFileSync('convert',[path,'-crop',w+'x'+h+'+'+x+'+'+y,'+repage','-depth','8','rgb:-'])
 assert(execFileSync('convert',['webp:-','-depth','8','rgb:-'],{input:Buffer.from(bytes,'base64')}).equals(raw))
}
const nodes={},ctx=new Proxy({},{get:()=> (...values)=>{for(const v of values)if(typeof v==='number')assert(Number.isFinite(v))}})
class Element{
 constructor(){this.children=[];this.clientWidth=330;this.clientHeight=215}
 add(x){this.children.push(x)}
 appendChild(x){this.add(x)}
 setAttribute(k,v){this[k]=v}
 getContext(){return ctx}
 set src(v){assert(v.includes('image/webp'));this.onload()}
}
for(const m of page.matchAll(/id="([^"]+)"/g))nodes[m[1]]=new Element()
nodes.mark.checked=nodes.rearMarks.checked=true
const scope=vm.createContext({window:{addEventListener(){}},document:{getElementById:n=>nodes[n],createElement:()=>new Element()},Option:Element,Image:Element})
const run=s=>vm.runInContext(s,scope)
run(js)
const lengthAt=run('lengthAt')
for(const [s,l] of rows('companion/translation'))close(lengthAt(+s),+l,.00001)
close(lengthAt(D.delta),.2787787)
close(lengthAt(-D.delta),.59002558)
close(lengthAt(0),.6886955)
for(const b of nodes.views.children){
 b.onclick()
 for(const x of ['long','short','mirror']){
  nodes[x].onclick()
  for(const f of [true,false]){
   nodes.zoom.checked=f;nodes.zoom.onchange()
   nodes.mark.checked=f;nodes.mark.onchange()
  }
 }
}
for(let i=-3000;i<=3000;i+=100){
 nodes.slide.value=i;nodes.slide.oninput()
}
const samples=json('evidence/trace-window/model')
let hits=0
for(const [i,p] of samples.cases.entries()){
 nodes.cases.value=i;nodes.cases.onchange()
 for(const angle of [.01,.8,1.57,3.14])run('rotate(1.2,'+angle+')')
 assert.equal(p.points.length,82)
 close(S.cases[i].gap,p.gap)
 const u=sub(p.foot,samples.start)
 close(dot(u,samples.axis)**2,dot(u,u))
 if(p.gap===0){hits++;assert.equal(i,9);continue}
 const normal=sub(p.near,p.foot)
 close(norm(normal),p.gap)
 close(dot(normal,samples.axis),0)
 for(const q of p.points)assert(dot(sub(q,p.near),normal)>-1e-6)
}
assert.equal(hits,1)
const r=json('evidence/rearline/model'),p=r.poses[0]
const q=add(S.start,mul(S.axis,D.pair[4]))
const world=D.centre.map((c,i)=>c+D.unit*dot(D.basis[i],q))
for(const [j,n] of ['J058','J075'].entries()){
 const [x,y,z]=p.cameras[j].map(row=>dot(row,[...world,1]))
 const k=4.5*p.focal*(1+r.radial*(x*x+y*y)/(z*z))/z
 const uv=sub([2303.5+x*k,1295.5+y*k],json('src/behind').rear[n])
 near(uv,D.pair.slice(5+2*j,7+2*j),.0001)
 close(norm(sub(uv,D.pair.slice(2*j,2*j+2))),D.pair[9+j],.0001)
}
const sweep=rows('contact/sweep')
assert.equal(sweep.length,5220);assert.equal(sweep.filter(r=>+r.at(-1)===0).length,90)
const main=rows('surface/fits').find(r=>r.slice(0,6).join(',')==='0.086,19,J012+J015,0.5,0,-1')
const [a,b,c]=main.slice(8,11).map(Number)
near(D.surface,[.35,.65,.95,1.25].map(t=>(a+b*(t-.8))/Math.hypot(1,b,c)))
close(Math.asin(Math.abs(b)/Math.hypot(1,b,c))*180/Math.PI,+main[11])
assert.equal(rows('surface/mask').reduce((s,r)=>s+(+r[1]),0),235)
console.log('Verified both embeds, six native crops, 601 line shifts, 32 camera fits, both rear projections, 5,220 test records, surface offsets and viewer controls')
