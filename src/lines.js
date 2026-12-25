// Solve each of the 6! assignments from image-derived axes. No location prior.
function enumeratePairs(order=[], left=[0,1,2,3,4,5]){
  if(!left.length)return [order]
  return left.flatMap(j=>enumeratePairs([...order,j],left.filter(x=>x!==j)))
}
const mag3=v=>Math.hypot(...v)
const sum3=vs=>vs.reduce(add,[0,0,0])
const rmsOf=ns=>Math.sqrt(ns.reduce((s,x)=>s+x*x,0)/ns.length)
function fitTracks(order){
  const axes=order.map((j,i)=>({at:tracks.anchor[i][j],d:norm(tracks.axis[i][j]),dy:tracks.side[i][j]-tracks.sideRows[j]}))
  const rowRMS=rmsOf(axes.map(a=>a.dy))
  // Orthogonal projection onto the plane normal to d.
  const reject=(v,d)=>sub(v,mul(d,dot(v,d)))
  const [a,b,c]=[[1,0,0],[0,1,0],[0,0,1]].map(v=>sum3(axes.map(({d})=>reject(v,d))))
  const rhs=sum3(axes.map(({at,d})=>reject(at,d)))
  const det=dot(a,cross(b,c))
  const point=[cross(b,c),cross(c,a),cross(a,b)].map(v=>dot(rhs,v)/det)
  const mean=norm(sum3(axes.map(r=>r.d)))
  for(const r of axes){
    r.t=dot(sub(point,r.at),r.d)
    r.foot=add(r.at,mul(r.d,r.t))
    r.miss=mag3(sub(r.foot,point))
  }
  const rms=rmsOf(axes.map(a=>a.miss))
  // Cross-sections are perpendicular to the mean back direction.
  const widths=[-4,-2,0,2,4].map(s=>{
    const samples=axes.map(({at,d})=>add(at,mul(d,(s+dot(sub(point,at),mean))/dot(d,mean))))
    const centre=mul(sum3(samples),1/samples.length)
    return rmsOf(samples.map(q=>mag3(sub(q,centre))))
  })
  return {order,axes,rowRMS,point,rms,widths}
}
const combinations=enumeratePairs().map(fitTracks).sort((a,b)=>a.rowRMS-b.rowRMS)
