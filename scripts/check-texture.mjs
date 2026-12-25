// Independent pixel and geometry checks for the surface viewer.
import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const read=p=>fs.readFileSync(p,'utf8'),dir='evidence/texture/'
const json=p=>JSON.parse(read(p+'.json'))
const rows=k=>read(dir+k+'.csv').trim().split('\n').slice(1).map(x=>x.split(','))
const spec=json('src/texture'),m=json(dir+'model'),cams=json('evidence/aircraft/cameras').panel
const page=read('texture.html')
const decode=v=>v.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const embed=doc=>decode(doc.match(/id="textureView" hidden data-content="([^"]+)"/)[1])
assert.equal(embed(read('aircraft.html')),page)
assert.equal(embed(decode(read('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1])),page)
assert(Buffer.byteLength(page)<=512000)
const imgs={},boxes={},picked={}
for(const [n,path,x,y,r,b,sha,original,source] of rows('sources')){
 assert.equal(createHash('sha256').update(fs.readFileSync(path)).digest('hex'),sha)
 assert.equal(cams[n].sourceHash,source)
 assert.equal(cams[n].source,original)
 const rgb=execFileSync('convert',[path,'-depth','8','rgb:-'],{maxBuffer:4e6})
 const gray=new Uint8Array(rgb.length/3)
 for(let i=0,j=0;i<gray.length;i++,j+=3)gray[i]=(19595*rgb[j]+38470*rgb[j+1]+7471*rgb[j+2]+32768)>>16
 const w=r-x,h=b-y
 assert.equal(gray.length,w*h)
 imgs[n]={gray,w,h}
 boxes[n]=[+x,+y]
 if(!spec.views.includes(n))continue
 const tile=m.cameras[n],buf=Buffer.from(tile.image,'base64')
 const [l,t,u,v]=spec.tiles[n]
 const raw=execFileSync('convert',['webp:-','-depth','8','rgb:-'],{input:buf})
 assert.equal(raw.length,(u-l)*(v-t)*3)
 for(let j=t;j<v;j++)assert(raw.subarray((j-t)*(u-l)*3,(j-t+1)*(u-l)*3).equals(rgb.subarray((j*w+l)*3,(j*w+u)*3)))
}
const dot=(u,v)=>u.reduce((s,x,i)=>s+x*v[i],0)
function close(x,y,tol=.00003){assert(Math.abs(x-y)<tol,x+' vs '+y)}
function project(n,p){
 const {M,k,focal}=cams[n],world=m.center.map((x,i)=>x+m.unit*dot(m.basis[i],p))
 const [a,b,w]=M.map(r=>dot(r,[...world,1]))
 const f=focal*2.25*(1+k*(a*a+b*b)/(w*w))/w
 return [2303.5+f*a-boxes[n][0],1295.5+f*b-boxes[n][1]]
}
for(const [key,n,x,y,l,t,X,Y,Z,u,v,e] of rows('marks')){
 const p=project(n,[+X,+Y,+Z])
 close(p[0],+u);close(p[1],+v);close(Math.hypot(u-x,v-y),+e)
 assert.equal(+x+boxes[n][0],+l);assert.equal(+y+boxes[n][1],+t)
 if(spec.marks[key])assert.deepEqual([+x,+y],spec.marks[key][spec.views.indexOf(n)])
 ;(picked[key]??={})[n]=[+x,+y]
}
function verify(key,p,w,err){
 const max=Math.max(...spec.views.flatMap(n=>project(n,p).map((x,i)=>Math.abs(x-picked[key][n][i]))))
 close(max,+err,.00005);assert(max<=+w+.005)
}
const planes=rows('planes')
for(const [g,w,b,key,x,y,z,h,a,c,d,err] of rows('witnesses')){
 const p=[+a,+c,+d]
 close(dot(p,[+x,+y,+z]),+h)
 close(Math.atan(+x)*180/Math.PI,+planes.find(v=>v[0]===g&&v[1]===w)[b==='min'?5:6])
 verify(key,p,w,err)
}
const scores=rows('depth'),results=rows('reprojected')
const curves={}
for(const [k,n,z,...r] of scores)(curves[k+n]??=[]).push(r.map(Number))
const single=rows('single')
assert.equal(single.filter(v=>v[0]==='2.5'&&v[1]==='6'&&v[3]==='possible').length,0)
for(const [w,count,loss,kind,key,x,y,z,h,a,c,d,dz,err] of rows('contacts')){
 const p=[+a,+c,+d]
 close(dot(p,[+x,+y,+z]),+h)
 close(dot(p,m.plane)-m.plane[3],+dz)
 if(kind==='pick')verify(key,p,w,err)
 else{
  project('J007',p).forEach((x,i)=>close(x,spec.windows[key][i]))
  const values=curves[key+'three'].map(v=>v[0]),best=Math.max(...values)
  const good=values.map((r,i)=>[r,(i-spec.steps)*spec.dz]).filter(([r])=>r>=best-loss)
  assert(+dz>=good[0][1]-.00001&&+dz<=good.at(-1)[1]+.00001)
 }
}
// Exercise the actual projection and event handlers in the page, rendering the
// texture scores independently with the original camera matrices and PNGs.
const nodes={},empty=new Proxy({},{get:()=> (...args)=>{for(const v of args)if(typeof v==='number')assert(Number.isFinite(v))}})
class El{
 constructor(){this.children=[];this.width=650;this.height=430;this.clientWidth=510}
 add(v){this.children.push(v)}
 getContext(){return empty}
 setAttribute(k,v){this[k]=v}
 setPointerCapture(){}
}
const scope=vm.createContext({document:{getElementById:id=>nodes[id]??=new El()},atob,Option:El})
const run=js=>vm.runInContext(js,scope)
run(page.split('<script>')[1].split('</script>')[0].split('loadPhotos().catch')[0])
run("for(const n of [...V,'context'])pictures[n]={width:300,height:400}; resample=()=>pictures.J007; $('native').checked=true; $('marks').checked=true;start()")
const where=run('point'),pl=run('shared.plane'),shown=run('scores')
const map=(n,xyz)=>{
 const [x,y]=project(n,xyz),{gray,w,h}=imgs[n]
 const j=Math.floor(x),k=Math.floor(y),a=x-j,b=y-k,i=j+w*k
 assert(j>=0&&k>=0&&j+1<w&&k+1<h)
 return (gray[i]*(1-a)+gray[i+1]*a)*(1-b)+(gray[i+w]*(1-a)+gray[i+w+1]*a)*b
}
let controls=0,samples=0
const P=spec.views.slice(1)
for(const name of spec.focus){
 const [x,y,w,h]=spec.windows[name],r=40,width=2*(w+r)+1,height=2*(h+r)+1
 const ref=imgs.J007,u=[]
 for(let j=y-h;j<=y+h;j++)for(let i=x-w;i<=x+w;i++)u.push(ref.gray[j*ref.w+i])
 const avg=u.reduce((s,v)=>s+v,0)/u.length
 for(let i=0;i<u.length;i++)u[i]-=avg
 const energy=dot(u,u)
 function score(im,dx,dy){
  let a=0,b=0,c=0,i=0
  for(let j=-h;j<=h;j++){
   const base=(j+h+dy+r)*width+w+dx+r
   for(let t=-w;t<=w;t++){
    let v=im[base+t]
    a+=v;b+=v*v;c+=u[i++]*v
   }
  }
  return c/Math.sqrt(energy*(b-a*a/i))
 }
 for(const kind of ['one','zero','peak']){
  const peak=curves[name+'three'].reduce((p,row,i,v)=>row[0]>v[p][0]?i:p,spec.steps)
  const index=kind==='zero'?spec.steps:peak
  const plane=kind==='one'?pl:[...m.plane.slice(0,3),m.plane[3]+(index-spec.steps)*spec.dz]
  const tiles=P.map(()=>new Float64Array(width*height))
  for(let j=0;j<height;j++)for(let i=0;i<width;i++){
   const p=where(i+x-w-r,j+y-h-r,plane)
   P.forEach((n,t)=>{tiles[t][j*width+i]=map(n,p);samples++})
  }
  const scoreAt=(i,j)=>{
   const a=tiles.map(v=>score(v,i,j))
   return [...a,(a[0]+a[1]+a[2])/3]
  }
  const initial=scoreAt(0,0),best=initial.map(()=>-2),count=initial.map(()=>0)
  let alternatives=0
  for(let j=-r;j<=r;j++)for(let i=-r;i<=r;i++){
   if(i*i+j*j>1600||i*i+j*j<400)continue
   const v=scoreAt(i,j)
   v.forEach((s,t)=>{best[t]=Math.max(best[t],s);if(s>=initial[t])count[t]++})
   alternatives++
  }
  assert.equal(alternatives,3780);controls+=alternatives
  for(const [t,n] of [...P,'three'].entries()){
   const row=kind==='one'?results.find(v=>v[0]===name&&v[1]===n).slice(2).map(Number):curves[name+n][index]
   close(row[0],initial[t]);close(row[1],best[t]);assert.equal(row[4],count[t])
   close(scoreAt(row[2],row[3])[t],best[t])
  }
 }
 for(const n of [...P,'three']){
  const list=curves[name+n]
  assert.equal(list.length,161)
  list.forEach((v,i)=>v.forEach((val,j)=>close(shown[name+n][i][j],val)))
  for(const mode of ['ref','one','peak']){
   run("metric='"+n+"';choose('"+name+"');setMode('"+mode+"')")
   for(const id of ['value','match','other','status','explain','note'])assert(nodes[id].textContent&&!/NaN|undefined/.test(nodes[id].textContent))
  }
 }
}
nodes.profile.onclick();nodes.reset.onclick();nodes.locate.onclick();nodes.locate.onclick()
nodes.chart.onclick({offsetX:206});nodes.depth.oninput({target:{value:'-30'}})
nodes.volume.onpointerdown({clientX:5,clientY:2});nodes.volume.onpointermove({clientX:22,clientY:7});nodes.volume.onpointerup()
console.log('Verified 8 PNGs, 4 RGB tiles, both embeds,',samples,'samples,',controls,'displaced boxes,',scores.length,'depth records and all plane examples')
// Sample the centre and both sides directly in the original PNGs. Recheck
// the strongest reported counterexample for every endpoint variant.
const measurements=rows('diagonal'),perturb=rows('perturb')
function line(n,offset,d=[0,0,0,0]){
 const p=offset==='shared'?pl:[...m.plane.slice(0,3),m.plane[3]+(+offset)]
 const x=335+d[0],y=466+d[1],a=345+d[2]-x,b=474+d[3]-y,r=Math.hypot(a,b)
 function mean(levels){
  let sum=0
  for(const z of levels)for(let i=3;i<=17;i++){
   const pt=where(x+a*i/20-z*b/r,y+b*i/20+z*a/r,p)
   sum+=map(n,pt)
  }
  return sum/levels.length/15
 }
 const first=mean([-4,-3]),centre=mean([-1,0,1]),last=mean([3,4])
 return [first,centre,last,Math.min(first,last)-centre]
}
assert.equal(measurements.length,648)
for(const [j,[z,n,...v]] of measurements.entries()){
 const q=line(n,z)
 q.forEach((s,i)=>close(s,+v[i],.00002))
 close(q[3],run('D.diagonal['+j+']'),.000501)
 if(j%4===0)assert(measurements.slice(j,j+4).some(r=>+r[5]<=0))
}
assert.equal(perturb.length,81)
for(const r of perturb){
 const q=spec.views.map(n=>line(n,r[4],r.slice(0,4).map(Number))[3])
 close(Math.min(...q),+r[5])
 q.forEach((s,i)=>close(s,+r[i+6]))
 assert(+r[5]<2&&+r[10]<0)
}
assert.equal(perturb.filter(r=>+r[5]>0).length,7)
assert(rows('widths').every(r=>r[2]==='0'))
console.log('Verified 648 line profiles and 81 endpoint tests')
