// Signed station along the mean axis in each fit, with zero at its three centres.
export function section({C,angles,meet}){
 const r=Math.PI/180
 const mean=f=>angles.reduce((s,a)=>s+f(a*r),0)/3
 const a=Math.atan2(mean(Math.sin),mean(Math.cos)),c=Math.cos(a),s=Math.sin(a)
 const centre=C.reduce(([x,y],[u,v])=>[x+u/3,y+v/3],[0,0])
 const project=([u,v])=>{
  const x=u-centre[0],y=v-centre[1]
  return [x*c+y*s,y*c-x*s]
 }
 return {lines:C.map((p,i)=>[...project(p),angles[i]-a/r]),fit:project(meet),bearing:a/r,centre}
}

// At a fixed station x, each unoriented bearing permits an interval of y.
// The lower and upper limits swap at the opening. Split there, then
// intersect all nine linear lower <= upper constraints on each interval.
export function feasible(lines,epsilon){
 const ends=[-Infinity,...lines.map(p=>p[0]).sort((a,b)=>a-b),Infinity]
 const result=[]
 for(let i=1;i<ends.length;i++){
  let lo=ends[i-1],hi=ends[i]
  function bounds(k){
   return lines.map(([x,y,deg])=>{
    const slope=Math.tan((deg+(x<=lo?k:-k)*epsilon)*Math.PI/180)
    return [slope,y-x*slope]
   })
  }
  const lower=bounds(-1),upper=bounds(1)
  for(const [m,b] of lower)for(const [n,d] of upper){
   const v=m-n
   if(Math.abs(v)<1e-15){if(b>d)lo=Infinity}
   else if(v>0)hi=Math.min(hi,(d-b)/v)
   else lo=Math.max(lo,(d-b)/v)
  }
  if(lo<=hi&&lo!==Infinity&&hi!==-Infinity){
   if(result.length&&result.at(-1)[1]===lo)result.at(-1)[1]=hi
   else result.push([lo,hi])
  }
 }
 return result
}
export function leastTurn(lines){
 let lo=0,hi=10
 if(!feasible(lines,hi).length)throw Error('Search interval too small')
 for(let i=0;i<48;i++){
  const t=(lo+hi)/2
  if(feasible(lines,t).length)hi=t
  else lo=t
 }
 const [l,h]=feasible(lines,hi)[0]
 const x=(l+h)/2
 if(!Number.isFinite(x))throw Error('Optimum at infinity')
 const y=Math.max(...lines.map(([u,v,a])=>v+(x-u)*Math.tan((a-Math.sign(x-u)*hi)*Math.PI/180)))
 return {turn:hi,point:[x,y]}
}
