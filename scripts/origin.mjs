import fs from 'node:fs'
import assert from 'node:assert/strict'
import {section,feasible,leastTurn} from '../src/projected-origin.mjs'
const data=JSON.parse(fs.readFileSync('evidence/trace/model.json'))
const rows=['method,views,mean_degrees,least_squares_along,least_squares_across,least_squares_rms,minimax_along,minimax_across,minimax_x,minimax_y,minimax_degrees,parallel_degrees,turn_P10,turn_below,turn_P11']
const sensitivity=['method,views,tolerance_degrees,interval,along_low,along_high']
const at=(a,b,eps=1e-7)=>assert(Math.abs(a-b)<eps,a+' vs '+b)
const persist=(v)=>Number.isFinite(v)?+v.toFixed(9):String(v)
const series=[]
for(const row of data.axes){
 const {lines,fit,centre,bearing}=section(row),{point,turn}=leastTurn(lines)
 const [x,y]=point,r=Math.PI/180,co=Math.cos(bearing*r),si=Math.sin(bearing*r)
 const p=[centre[0]+co*x-si*y,centre[1]+si*x+co*y]
 const id=[row.kind,row.view]
 const delta=row.C.map(([u,v],i)=>(Math.atan2(p[1]-v,p[0]-u)/r-row.angles[i]+450)%180-90)
 at(fit[0],row.along)
 at(Math.max(...delta.map(Math.abs)),turn)
 assert(!feasible(lines,turn-1e-6).length)
 assert(!feasible(lines,row.parallel-1e-6).flat().some(t=>!Number.isFinite(t)))
 assert.equal(feasible(lines,row.parallel+1e-6).flat().filter(t=>!Number.isFinite(t)).length,2)
 rows.push([...id,...[bearing,...fit,row.rms,x,y,...p,turn,row.parallel,...delta].map(persist)].join(','))
 for(const e of [0,.5,.65,.66,.75,1,1.25,1.3,1.31,1.5,2,3,4,5,6]){
  const ranges=feasible(lines,e)
  if(!ranges.length)sensitivity.push([...id,e,'none','',''].join(','))
  for(const [j,range] of ranges.entries())sensitivity.push([...id,e,j+1,...range.map(persist)].join(','))
  // Check membership independently by intersecting all vertical angle slices.
  for(let s=-100;s<=100;s+=.125){
   const spans=lines.map(([u,v,a])=>[-1,1].map(k=>v+(s-u)*Math.tan((a+k*e)*r)).sort((a,b)=>a-b))
   assert.equal(Math.max(...spans.map(t=>t[0]))<=Math.min(...spans.map(t=>t[1])),ranges.some(([l,h])=>s>=l&&s<=h))
  }
 }
 if(row.kind==='outline'||row.view.split('+').length===3)series.push({lines,fit,point,turn,parallel:row.parallel})
}
assert.equal(series.length,4)
fs.mkdirSync('evidence/origin',{recursive:true})
fs.writeFileSync('evidence/origin/fits.csv',rows.join('\n')+'\n')
fs.writeFileSync('evidence/origin/ranges.csv',sensitivity.join('\n')+'\n')
export {series}
