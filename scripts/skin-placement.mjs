import fs from 'node:fs'
import assert from 'node:assert/strict'
const add=(a,b)=>a.map((x,k)=>x+b[k]),sub=(a,b)=>a.map((x,k)=>x-b[k]),mul=(a,s)=>a.map(x=>x*s)
const dot=(a,b)=>a.reduce((s,x,k)=>s+x*b[k],0),norm=a=>Math.hypot(...a)
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
// Intersect the entire normal line with the actual triangle mesh. Choose
// the nearest hit, since the same line can reach the opposite fuselage wall.
export function intersect(mesh,p,n,limit=.005){
 let best
 for(const [j,[a,b,c]] of mesh.entries()){
  const e=sub(b,a),f=sub(c,a),w=sub(p,a),h=cross(n,f),det=dot(e,h)
  if(Math.abs(det)<1e-12)continue
  const k=cross(w,e),u=dot(w,h)/det,v=dot(n,k)/det
  if(u< -1e-10||v< -1e-10||u+v>1+1e-10)continue
  const t=dot(f,k)/det
  if(!best||Math.abs(t)<Math.abs(best.t))best={triangle:j,t,position:add(p,mul(n,t))}
 }
 assert(best&&Math.abs(best.t)<limit,'Missing local contact')
 return best
}

// Map local coordinates using the H03 fit. The full photographic solution
// remains archived with its original transform for direct comparison.
export function placeOnSkin(mesh,controls,sourceXY,cal,localCentre){
 const poses=JSON.parse(fs.readFileSync('evidence/origin/sill-fit.json'))
 const placements=poses.map(({omit,plane,skin,pitch,triangle,rms,final})=>{
  const rotate=p=>plane.map(row=>dot(row,p))
  const outward=rotate([0,0,1])
  const point=([x,y])=>add(skin,mul(rotate([x-localCentre[0],y-localCentre[1],0]),pitch))
  const local=intersect(mesh,skin,outward)
  assert(Math.abs(local.t)<1e-8 && local.triangle===triangle,'Refresh scripts/sill-placement.py')
  return {omit,rms,skin,pitch,outward,rotate,point,final,foot:point(sourceXY[0])}
 })
 const {point,rotate,outward,skin,pitch,final}=placements[0]
 const groups=controls.map((r,g)=>{
  const anchors=r.C.map(p=>intersect(mesh,point(p),outward))
  const holes=anchors.map(a=>a.position)
  const vectors=r.angles.map(deg=>rotate([Math.cos(deg*Math.PI/180),Math.sin(deg*Math.PI/180),0]))
  const centre=mul(holes.reduce(add),1/3)
  return {holes,vectors,foot:point(sourceXY[g]),normal:outward,centre,anchors}
 })
 const maxLift=Math.max(...groups.flatMap(g=>g.anchors.map(a=>Math.abs(a.t))))
 const fromCam=p=>{
  const xyz=[0,1,2].map(k=>cal.M.reduce((v,r,j)=>v+(p[j]-r[3])*r[k],0))
  return final.map(row=>dot(row.slice(0,3),xyz)+row[3])
 }
 const t=fromCam([0,0,0])
 const transform=t.map((v,j)=>[...[0,1,2].map(k=>fromCam([+(k===0),+(k===1),+(k===2)])[j]-v),v])
 const axes=groups.flatMap(({holes,vectors})=>holes.map((p,i)=>[-1,1].map(k=>add(p,mul(vectors[i],.55*k)))))
 const onSkin={center:skin,skin,gap:0,axes,transform,hits:axes.length}
 const checks=placements.map(({omit,rms,pitch,skin,outward,foot})=>[omit<0?'all':'omit_'+omit,rms,pitch,...skin,...outward,...foot])
 fs.writeFileSync('evidence/origin/skin-trials.csv',['corners,fit_rms_px,pitch_m,skin_x,skin_y,skin_z,nx,ny,nz,tip_foot_x,tip_foot_y,tip_foot_z',...checks.map(r=>r.join(','))].join('\n')+'\n')
 const result={description:'H03 sill placement with contact imposed on the reference shell. Not a measured aircraft pose.',skin,pitch,maxNormalCorrection_m:maxLift,groups}
 fs.writeFileSync('evidence/origin/skin-placement.json',JSON.stringify(result,null,2)+'\n')
 console.log('Skin placement',skin,'largest local correction',maxLift,'m')
 return {groups,onSkin,pitch,trials:placements.slice(1).map(({foot,outward})=>[...foot,...add(foot,outward)])}
}
