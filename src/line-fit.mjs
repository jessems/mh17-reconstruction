// Equal-weight distances in aircraft coordinates. Return the closest point
// to fixed axes, or to planes of permitted directions when tilt is free.
export function closest(rows,tilt=0,free=false){
 const add=(a,b)=>a.map((v,j)=>v+b[j]),sub=(a,b)=>a.map((v,j)=>v-b[j]),mul=(a,k)=>a.map(v=>v*k)
 const dot=(a,b)=>a.reduce((sum,v,i)=>sum+v*b[i],0)
 const unit=a=>mul(a,1/Math.hypot(...a))
 const t=tilt*Math.PI/180
 const eq=Array.from({length:3},()=>[0,0,0,0])
 const lines=rows.map(({a,n,p,index,view})=>{
  const v=unit(add(mul(a,Math.cos(t)),mul(n,Math.sin(t))))
  const b=unit([a[1]*n[2]-a[2]*n[1],a[2]*n[0]-a[0]*n[2],a[0]*n[1]-a[1]*n[0]])
  for(let i=0;i<3;i++)for(let j=0;j<3;j++){
   const x=free?b[i]*b[j]:Number(i===j)-v[i]*v[j]
   eq[i][j]+=x
   eq[i][3]+=x*p[j]
  }
  return {p,v,b,index,view}
 })
 const none={lines:free?lines.map((l,i)=>({...l,v:rows[i].a})):lines}
 if(new Set(rows.map(l=>l.index)).size<2)return none
 for(let j=0;j<3;j++){
  let k=j
  for(let i=j+1;i<3;i++)if(Math.abs(eq[i][j])>Math.abs(eq[k][j]))k=i
  if(Math.abs(eq[k][j])<1e-9*rows.length)return none
  ;[eq[k],eq[j]]=[eq[j],eq[k]]
  eq[j]=mul(eq[j],1/eq[j][j])
  for(let i=0;i<3;i++)if(i!==j)eq[i]=sub(eq[i],mul(eq[j],eq[i][j]))
 }
 const point=eq.map(row=>row[3])
 for(const [i,l] of lines.entries()){
  const u=sub(point,l.p)
  if(free){
   const proj=sub(u,mul(l.b,dot(u,l.b)))
   l.v=Math.hypot(...proj)<1e-9?rows[i].a:unit(proj)
  }
  l.foot=add(l.p,mul(l.v,dot(l.v,u)))
  l.miss=Math.hypot(...sub(l.foot,point))
 }
 return {point,lines,rms:Math.sqrt(lines.reduce((s,l)=>s+l.miss*l.miss,0)/lines.length),worst:Math.max(...lines.map(l=>l.miss))}
}
