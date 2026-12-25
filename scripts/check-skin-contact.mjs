// Independent geometry checks for the display placement. Run from the repository root.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {airframe} from '../src/airframe-model.mjs'

const read=path=>fs.readFileSync(path,'utf8')
const json=path=>JSON.parse(read(path+'.json'))
function table(name){
 const [header,...rows]=read('evidence/origin/'+name+'.csv').trim().split(/\r?\n/).map(line=>line.split(','))
 return rows.map(row=>Object.fromEntries(header.map((name,j)=>[name,row[j]])))
}
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
const sub=(a,b)=>a.map((v,i)=>v-b[i])
const shift=(p,u,t)=>p.map((v,i)=>v+t*u[i])
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
const norm=v=>Math.hypot(...v)
const project=(v,n)=>shift(v,n,-dot(v,n)/dot(n,n))
const angle=(a,b)=>Math.atan2(norm(cross(a,b)),Math.abs(dot(a,b)))*180/Math.PI
const gapTolerance=1e-7 // metres, numerical tolerance on the mesh, not observational precision
const angleTolerance=1e-4 // degrees
const xyz=v=>assert(Array.isArray(v)&&v.length===3&&v.every(Number.isFinite),'Expected finite XYZ')
const unit=v=>{xyz(v);assert(Math.abs(norm(v)-1)<1e-8,'Expected a unit direction')}
function triangle([a,b,c]){
 const n=cross(sub(b,a),sub(c,a)),size=norm(n)
 if(size<1e-15)return null
 return {a,n:n.map(v=>v/size),edges:[[a,b],[b,c],[c,a]].map(([p,q])=>[p,sub(q,p)])}
}
function inside(p,{edges,n}){
 return edges.every(([a,u])=>dot(cross(u,sub(p,a)),n)>=-1e-12*norm(u))
}
// Point-to-face distance including edge and vertex minima.
function distance(p,f){
 const h=dot(sub(p,f.a),f.n)
 if(inside(shift(p,f.n,-h),f))return Math.abs(h)
 return Math.min(...f.edges.map(([a,u])=>{
  const w=sub(p,a),t=Math.max(0,Math.min(1,dot(w,u)/dot(u,u)))
  return norm(shift(w,u,-t))
 }))
}
// Only accept contact at the anchor. A distant hit on the far side is irrelevant.
// For coplanar lines, direct containment handles a line on an edge or vertex.
function touches(p,d,f){
 const h=dot(sub(f.a,p),f.n),rate=dot(d,f.n)
 if(Math.abs(rate)<1e-12)return Math.abs(h)<=gapTolerance&&inside(p,f)
 const t=h/rate
 return Math.abs(t)<=gapTolerance&&inside(shift(p,d,t),f)
}
const test=triangle([[0,0,0],[1,0,0],[0,1,0]])
assert(touches([0,0,0],[1,0,0],test))
assert(touches([.5,.5,0],[0,0,1],test))
assert(touches([.2,.2,0],[1,0,0],test))
assert(!touches([.2,.2,.26],[0,0,1],test))
assert(!touches([1,1,0],[1,0,0],test))
assert(Math.abs(distance([1,1,0],test)-Math.SQRT1_2)<1e-12)

const shell=airframe(json('src/airframe'),json('evidence/airframe/fits'),12).Fuselage.map(triangle).filter(Boolean)
const {groups}=json('evidence/origin/skin-placement')
const lines=table('extensions')
const fits=table('fits').filter(f=>f.method==='outline'||f.views==='J007+J012+J015')
assert.equal(groups.length,4)
assert.equal(lines.length,12)
assert.equal(fits.length,4)
let maxGap=0,maxDelta=0
for(const [g,{holes,vectors,foot,normal,centre}] of groups.entries()){
 xyz(centre);xyz(foot);unit(normal)
 assert.equal(holes.length,3);assert.equal(vectors.length,3)
 const fit=fits[g],label=g?fit.views:'tips'
 const original=lines.slice(3*g,3*g+3).map(r=>[+r.unit_x,+r.unit_y,+r.unit_z])
 let largest=0
 for(const [i,p] of holes.entries()){
  const line=lines[g*3+i],name=label+' '+line.opening,d=vectors[i]
  assert.equal(line.reading,label)
  xyz(p);unit(d)
  const gap=shell.reduce((best,f)=>Math.min(best,distance(p,f)),Infinity)
  assert(gap<=gapTolerance,name+' is '+gap+' m off the fuselage')
  assert(shell.some(f=>touches(p,d,f)),name+' misses the shell at its anchor')
  maxGap=Math.max(maxGap,gap)
  const measured=project(d,normal),ref=project(sub(foot,p),normal)
  assert(norm(measured)>1e-8&&norm(ref)>1e-8,name+' has no projected direction')
  for(let j=0;j<i;j++){
   const delta=angle(measured,project(vectors[j],normal))-angle(original[i],original[j])
   assert(Math.abs(delta)<angleTolerance,name+' changed the measured inter-axis angle')
  }
  const expected=Math.abs(+fit[['turn_P10','turn_below','turn_P11'][i]])
  for(const depth of [-5,-1,0,1,5]){
   const trial=shift(foot,normal,depth),segment=sub(trial,p)
   assert(norm(sub(project(segment,normal),ref))<1e-9,name+' projection depends on trial depth')
   assert(shell.some(f=>touches(p,segment.map(x=>x/norm(segment)),f)),name+' trial misses anchor')
   const turn=angle(measured,project(segment,normal)),delta=Math.abs(turn-expected)
   assert(delta<angleTolerance,name+' turn '+turn+' vs original '+expected+' degrees')
   largest=Math.max(largest,turn)
   maxDelta=Math.max(maxDelta,delta)
  }
 }
 assert(Math.abs(largest-Number(fit.minimax_degrees))<angleTolerance,label+' changed minimum turn bound')
}
console.log('Verified 12 anchors and axes on the fuselage, 60 trial contacts. Max gap '+maxGap.toExponential(3)+' m, max projected turn change '+maxDelta.toExponential(3)+' degrees.')
