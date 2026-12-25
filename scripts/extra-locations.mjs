// Convert the measured roadside planes into trial aircraft positions. Retain
// the displacement before imposing contact and never rescale a contour to fit.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {intersect} from './skin-placement.mjs'
export function moreOpenings(mesh,poses,pics,guides){
 const models=JSON.parse(fs.readFileSync('evidence/extra-rims/model.json'))
 const dot=(row,p)=>row[3]+p.reduce((s,v,i)=>s+row[i]*v,0)
 const mapped=[]
 for(const [id,{xyz,center,photos}] of Object.entries(models)){
  function place({final},p){
   const raw=final.map(row=>dot(row,p))
   const hit=intersect(mesh,raw,[0,1,0],.15)
   assert(hit.position[1]<0)
   return {...hit,raw}
  }
  const fit=place(poses[0],center),vertices=xyz.map(p=>place(poses[0],p))
  const variants=poses.slice(1).map(p=>place(p,center).position)
  const images=Object.entries(photos).map(([v,p])=>{
   const [x,y,w,h]=p.crop
   const n=pics.push([p.path.slice(9),w,82,w+'x'+h+'+'+x+'+'+y])-1
   return {n,v,w,h,ring:p.ring,pred:p.predicted?.map(q=>q.map(Math.round)),overlap:p.iou==null?null:Math.round(100*p.iou)}
  })
  // A lateral ray from the raw shell can meet an illustration guide.
  // This records the conflict without changing the measured contour.
  const guideOffsets=[fit,...vertices].map(({position})=>{
   try{return intersect(guides,position,[0,-1,0],.12).t}
   catch(err){if(err.message!=='Missing local contact')throw err;return null}
  })
  mapped.push({id,fit,vertices,variants,guideOffsets,images})
 }
 fs.writeFileSync('evidence/extra-rims/placement.json',JSON.stringify({
  note:'J007 silhouette on each local reference plane, transformed by the H03 trial. Display contact along the lateral axis is imposed. Raw and adjusted coordinates in metres aft, right, up. t is the signed lateral displacement. See model.json for unrounded projections.',mapped
 },null,1)+'\n')
 return mapped.map(({id,fit,vertices,variants,images})=>({id,at:fit.position,ring:vertices.map(v=>v.position),variants,images}))
}
