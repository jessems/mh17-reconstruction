// Reuse the July panel convention for the eight contour choices and every omitted control.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {section,leastTurn,feasible} from '../src/projected-origin.mjs'
const root='evidence/jig-tips/'
const inputs=fs.readFileSync(root+'variants.csv','utf8').trim().split('\n').slice(1)
const rows=['omit,contours,turn_deg,along,across,parallel_deg,feasible_at_1_deg']
export const trials={}
for(const row of inputs){
 const [omit,code,...raw]=row.split(','),data=raw.map(Number)
 const angles=data.slice(0,3),meet=data.slice(5,7),C=[11,13,15].map(i=>data.slice(i,i+2))
 const {lines,fit}=section({C,angles,meet})
 assert(Math.abs(fit[0]-data[3])<1e-7)
 const {turn,point:[x,y]}=leastTurn(lines)
 const parallel=(Math.max(...angles)-Math.min(...angles))/2
 const possible=feasible(lines,1).length>0
 assert(!feasible(lines,turn-1e-7).length)
 assert.equal(possible,turn<=1)
 const delta=lines.map(([u,v,a])=>(Math.atan2(y-v,x-u)*180/Math.PI-a+450)%180-90)
 assert(Math.abs(Math.max(...delta.map(Math.abs))-turn)<1e-6)
 rows.push([omit,code,turn,x,y,parallel,+possible].join(','))
 if(omit==='none')trials[code]={turn,x,y,parallel,possible}
}
assert.equal(rows.length,113)
fs.writeFileSync(root+'turns.csv',rows.join('\n')+'\n')

// All signed distances here use one frame, centred on the original July tip
// midpoints and rotated to their mean bearing. Keep each individual centre.
const trace=JSON.parse(fs.readFileSync('evidence/trace/model.json'))
const jig=JSON.parse(fs.readFileSync(root+'model.json')).variants
const sets={tips:trace.axes[0],...Object.fromEntries(trace.axes.filter(r=>r.kind==='outline').map(r=>[r.view,r])),A:jig.AAA,B:jig.BBB}
const {bearing,centre:[cx,cy]}=section(sets.tips),deg=Math.PI/180
const c=Math.cos(bearing*deg),s=Math.sin(bearing*deg)
const fixed=Object.fromEntries(Object.entries(sets).map(([id,v])=>[id,v.C.map(([x,y],i)=>[
 (x-cx)*c+(y-cy)*s,(y-cy)*c-(x-cx)*s,v.angles[i]-bearing
])]))
const july=['J007','J012','J015'],keys=Object.keys(sets)
const groups={both:['A','B'],july,with_A:[...july,'A'],with_B:[...july,'B'],outlines:[...july,'A','B'],all:keys}
for(const id of keys)groups['omit_'+id]=keys.filter(k=>k!==id)
const summary=['group,count,turn_deg,along,across,parallel_deg,limiting_axes']
const ranges=['group,allowance_deg,interval,start,end']
export const joint={fixed,groups:{}}
for(const [key,ids] of Object.entries(groups)){
 const lines=ids.flatMap(k=>fixed[k]),angles=lines.map(r=>r[2])
 const {turn,point:[x,y]}=leastTurn(lines)
 const threshold=(Math.max(...angles)-Math.min(...angles))/2
 const deltas=lines.map(([u,v,a])=>(Math.atan2(y-v,x-u)/deg-a+450)%180-90)
 const limiting=deltas.map((t,i)=>Math.abs(t)>turn-1e-7?ids[Math.floor(i/3)]+'_'+['P10','below','P11'][i%3]:'').filter(Boolean)
 assert(Math.abs(Math.max(...deltas.map(Math.abs))-turn)<1e-6)
 assert(!feasible(lines,turn-1e-7).length)
 assert(!feasible(lines,threshold-1e-6).flat().some(t=>!Number.isFinite(t)))
 assert.equal(feasible(lines,threshold+1e-6).flat().filter(t=>!Number.isFinite(t)).length,2)
 summary.push([key,lines.length,turn,x,y,threshold,limiting.join(' ')].join(','))
 joint.groups[key]={ids,turn,x,y,threshold}
 for(const eps of [0,1,2,3,4,5,5.5,5.8,5.9,6,6.5,7,7.5,7.68,8,9]){
  const bounds=feasible(lines,eps)
  if(!bounds.length)ranges.push([key,eps,'none','',''].join(','))
  bounds.forEach(([a,b],i)=>ranges.push([key,eps,i+1,a,b].join(',')))
  // Check membership directly, without solving for endpoints.
  for(let u=-200;u<=200;u+=.25){
   let lo=-Infinity,hi=Infinity
   for(const [a,b,t] of lines){
    const v=b+(u-a)*Math.tan((t-eps)*deg),w=b+(u-a)*Math.tan((t+eps)*deg)
    lo=Math.max(lo,Math.min(v,w));hi=Math.min(hi,Math.max(v,w))
   }
   assert.equal(lo<=hi,bounds.some(([a,b])=>u>=a&&u<=b))
  }
 }
}
fs.writeFileSync(root+'joint.csv',summary.join('\n')+'\n')
fs.writeFileSync(root+'ranges.csv',ranges.join('\n')+'\n')


// Repeat the full 18-line test after dropping each circular control from
// both jig readings together. Retain the July coordinate system and data.
const alt=new Map(),checks=['omit,minimum_deg,along,across,parallel_deg,permitted_at_6,low_at_6,high_at_6']
for(const row of inputs){
 const [omit,code,...raw]=row.split(',')
 if(code!=='AAA'&&code!=='BBB')continue
 const data=raw.map(Number),a=alt.get(omit)??[]
 for(const [i,j] of [11,13,15].entries()){
  const x=data[j]-cx,y=data[j+1]-cy
  a.push([x*c+y*s,y*c-x*s,data[i]-bearing])
 }
 alt.set(omit,a)
}
joint.omitted={}
for(const [omit,ab] of alt){
 assert.equal(ab.length,6)
 const ls=[...['tips',...july].flatMap(k=>fixed[k]),...ab]
 const {turn,point:[x,y]}=leastTurn(ls),ang=ls.map(row=>row[2])
 const limit=(Math.max(...ang)-Math.min(...ang))/2,regions=feasible(ls,6)
 assert(regions.length<=1&&turn<limit)
 if(omit==='none')assert(Math.abs(turn-joint.groups.all.turn)<1e-6)
 else joint.omitted[omit]=turn
 checks.push([omit,turn,x,y,limit,regions.length,...(regions[0]??['',''])].join(','))
}
fs.writeFileSync(root+'omit-control.csv',checks.join('\n')+'\n')
fs.writeFileSync(root+'joint.json',JSON.stringify(joint,null,2)+'\n')
