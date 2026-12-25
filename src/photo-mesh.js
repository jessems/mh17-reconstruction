function drawSurfaces({ctx,w,h,mesh,xy,matrix,active,hidden=new Set(),colors,tinted=false}){
  const frame=ctx.createImageData(w,h),buf=frame.data,z=new Float32Array(w*h);z.fill(-Infinity)
  let index=-1
  for(const [name,r] of E(mesh)){
   ++index;if(!active(name)||hidden.has(name))continue
   const tex=pics[r.view],{px,w:tw,h:th,z:[ox,oy,sx,sy]}=tex
   const verts=r.vertices.map(v=>[...xy(name==='July panel'?matrix(v):v),(v[3]-ox)*tw/sx,(v[4]-oy)*th/sy])
   const tint=tinted?.49:0,ink=tinted?colors[index].match(/\w\w/g).map(b=>parseInt(b,16)*tint):[0,0,0]
   for(const [i,j,k] of r.faces){
    const a=verts[i],b=verts[j],c=verts[k],x0=max(0,ceil(min(a[0],b[0],c[0]))),x1=min(w-1,floor(max(a[0],b[0],c[0]))),y0=max(0,ceil(min(a[1],b[1],c[1]))),y1=min(h-1,floor(max(a[1],b[1],c[1])))
    const dx=b[0]-a[0],dy=b[1]-a[1],ex=c[0]-a[0],ey=c[1]-a[1],det=dx*ey-dy*ex
    if(Math.abs(det)<.00001)continue
    for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
     const u=((x-a[0])*ey-(y-a[1])*ex)/det,v=((y-a[1])*dx-(x-a[0])*dy)/det,l=1-u-v
     if(min(l,u,v)<-1e-5)continue
     const d=a[2]*l+b[2]*u+c[2]*v,m=y*w+x
     if(d<=z[m])continue
     z[m]=d
     const tx=min(tw-1,max(0,floor(a[3]*l+b[3]*u+c[3]*v))),ty=min(th-1,max(0,floor(a[4]*l+b[4]*u+c[4]*v))),q=4*(ty*tw+tx)
     for(let n=0;n<3;n++)buf[4*m+n]=px[q+n]*(1-tint)+ink[n]
     buf[4*m+3]=255
    }
   }
  }
  ctx.putImageData(frame,0,0)
}
