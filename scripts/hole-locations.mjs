import {moreOpenings} from './extra-locations.mjs'
// Locate the native J007 outlines in the same H03-constrained frame as the axis study.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {intersect} from './skin-placement.mjs'
import {airframe} from '../src/airframe-model.mjs'
const json=path=>JSON.parse(fs.readFileSync(path+'.json'))
export function locate(model,trace,centre,pics){
 const parts=airframe(model.S,model.fits,12),mesh=parts.Fuselage
 const marks=json('src/cockpit-damage'),side=json('src/cockpit-state').panel
 const poses=json('evidence/origin/sill-fit')
 const measured=trace.axes.find(r=>r.kind==='outline'&&r.view==='J007')
 const keys=['top','below','narrow'],ids=['P10','below','P11']
 const place=({plane,skin,pitch},[x,y])=>{
  const q=plane.map(([a,b],i)=>skin[i]+pitch*(a*(x-centre[0])+b*(y-centre[1])))
  return intersect(mesh,q,plane.map(row=>row[2]))
 }
 const evidence=keys.map((key,i)=>{
  const row=measured.C[i],fit=place(poses[0],row)
  assert(Math.hypot(...fit.position.map((x,j)=>x-model.family[1].holes[i][j]))<1e-7)
  const vertices=trace.polys.J007[i].map(q=>place(poses[0],q))
  const variants=poses.slice(1).map(p=>place(p,row).position)
  const photo=marks.outlines.J007[key].map(pt=>pt.map((x,j)=>x+marks.views.J007[j]-[1694,1353][j]))
  assert.equal(photo.length,vertices.length)
  const mounted=side[ids[i]].H03.map((x,j)=>x-[125,18][j])
  return {id:ids[i],fit,vertices,variants,photo,mounted}
 })
 fs.writeFileSync('evidence/origin/locator.json',JSON.stringify({
  note:'J007 outlines transferred to the left reference shell using the H03 trial. Contact is imposed. Coordinates are metres aft of the nose, right, up. The seven variants each omit a window corner.',
  photos:{J007:[1694,1353,606,364],H03:[125,18,785,536]},evidence
 },null,2)+'\n')
 return evidence.map(({fit,vertices,variants,photo,mounted})=>({
  at:fit.position,ring:vertices.map(p=>p.position),variants,photo,mounted
 })).concat(moreOpenings(mesh,poses,pics,parts['Windows and door guides']))
}
