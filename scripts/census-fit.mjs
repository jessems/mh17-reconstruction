import fs from 'node:fs'
import assert from 'node:assert/strict'
import {intersect} from './skin-placement.mjs'
import {closest} from '../src/line-fit.mjs'
const base='evidence/census/',json=p=>JSON.parse(fs.readFileSync(p+'.json'))
const sites=json(base+'data').rows.filter(r=>r.group==='Panel'&&r.hold!=null&&r.hold<=12&&r.max<=6)
const axes=json(base+'axes'),{final,plane}=json('evidence/origin/sill-fit')[0]
const dot=(a,b)=>b.reduce((s,x,j)=>s+a[j]*x,0)
const raw=x=>final.map(row=>dot(row,[...x,1]))
const unit=a=>a.map(x=>x/Math.hypot(...a))
const rot=x=>unit(final.map(row=>dot(row,x)))
const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
const good=id=>axes[id].runs.every(r=>r.spread<=10&&Math.min(...r.ratio)>=1.5&&r.rough<=.15)&&axes[id].change<=5
export function extend(openings,mesh){
 const original=openings.length
 function contact(x){
  const p=raw(x),hit=intersect(mesh,p,[0,1,0],.45)
  assert(hit.position[1]<0)
  return {raw:p,p:hit.position,adjust:hit.t}
 }
 const placed=sites.map(r=>({id:r.id,kind:r.kind,...contact(r.x)}))
 const horizontal=plane.map(r=>r[0])
 for(const [id,trial] of Object.entries(axes)){
  assert(sites.some(s=>s.id===id&&s.kind==='O'))
  const a=trial.runs[1],n=rot(a.n),vectors=[...a.dirs,a.mean].map(rot)
  if(dot(horizontal,vectors[0])<0)for(const d of vectors)d.forEach((x,j)=>d[j]=-x)
  assert(vectors.every(v=>Math.abs(dot(v,n))<1e-7))
  openings.push({id,n,vectors,...contact(a.center),ring:a.ring.map(x=>contact(x).p),stable:good(id)})
 }
 const extra=placed.filter(r=>!openings.some(h=>h.id===r.id))
 const subset={original:openings.slice(0,original),stable:openings.filter((h,i)=>i<original||h.stable),all:openings,
  noTwins:openings.filter(h=>!['E05','E06'].includes(h.id)),added:openings.slice(original)}
 const results=[]
 for(const [set,list] of Object.entries(subset)){
  for(const mode of ['surface','free','means','beforeContact']){
   const rows=list.flatMap(({id,p,n,vectors},index)=>(mode==='means'?[vectors[3]]:vectors.slice(0,3)).map((a,view)=>({a,n,p:mode==='beforeContact'?placed.find(r=>r.id===id).raw:p,index,view})))
   const {point,rms,worst,lines}=closest(rows,0,mode==='free')
   results.push({set,mode,ids:list.map(h=>h.id),point,rms,worst,miss:lines.map(l=>l.miss)})
   console.log(set,mode,rms.toFixed(4),worst.toFixed(4),point.map(x=>x.toFixed(3)).join(' '),'shift',dist(point,results[0].point).toFixed(3))
  }
 }
 const omitted=openings.map(h=>{
  const q=openings.filter(t=>t!==h).flatMap(({p,n,vectors},index)=>vectors.slice(0,3).map(a=>({a,n,p,index})))
  const {point,rms}=closest(q)
  return {id:h.id,rms,point,movement:dist(point,results.find(r=>r.set==='all'&&r.mode==='surface').point)}
 })
 fs.writeFileSync(base+'convergence.json',JSON.stringify({placed,results,omitted},null,1)+'\n')
 return extra
}
