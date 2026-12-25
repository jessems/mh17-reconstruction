const {abs,max,min,cos,sin,sqrt,floor,ceil,PI}=Math
const rad=PI/180,add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k)
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],unit=a=>mul(a,1/Math.hypot(...a)),mid=(a,b)=>mul(add(a,b),.5)
const clamp=(x,lo,hi)=>min(hi,max(lo,x)),cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
const ink='#0a1926',subtle='#a7c3d6',text='#f1f7fa',aqua='#64ffe0',gold='#ffc575',blue='#99d5ff'
const angles={gap:[-113,0],all:[-35,24],shared:[-35,24],three:[-35,24],port:[0,0],top:[0,90],nose:[-146,10],origin:[0,0],depth:[-18,28]}
let orbit=angles.three.slice(),rotate=[-6,5],mode='three',zoom=1,show=true,images=[],texture
function paper(w,h){
 const canvas=document.createElement('canvas')
 canvas.width=w;canvas.height=h
 return canvas
}
function setup(list){
 images=list
 const im=list[1],p=paper(im.width,im.height),ctx=p.getContext('2d')
 ctx.drawImage(im,0,0)
 texture={w:p.width,h:p.height,data:ctx.getImageData(0,0,p.width,p.height).data}
}
const unpack=(s,T)=>new T(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer)
const xyz=unpack(DATA.cloud,Int16Array),cloud=[]
for(let i=0;i<xyz.length;i+=3)cloud.push([xyz[i]/1000,xyz[i+1]/1000,xyz[i+2]/1000])
const raw=unpack(DATA.mesh,Uint16Array),panel=[],triangles=[]
for(let i=0;i<DATA.count*5;i+=5)panel.push([raw[i]/5000-3,raw[i+1]/5000-3,raw[i+2]/5000-3,raw[i+3]/65535,raw[i+4]/65535])
for(let i=5*panel.length;i<raw.length;i+=3)triangles.push([raw[i],raw[i+1],raw[i+2]])
const verts=[],faces=[],hash=new Map()
for(const [part,tris] of Object.entries(airframe(DATA.S,DATA.fits,12))){
 for(const [a,b,c,col,normal] of tris){
  const idx=[a,b,c].map(p=>{
   const key=part+'/'+p.map(x=>Math.round(x*100000)).join('/')
   let i=hash.get(key)
   if(i==null){hash.set(key,i=verts.length);verts.push({p,adj:[]})}
   verts[i].adj.push(normal)
   return i
  })
  faces.push({idx,col,normal,part})
 }
}
for(const f of faces){
 f.ns=f.idx.map(i=>{
  let s=[0,0,0]
  for(const n of verts[i].adj){
   const v=dot(n,f.normal)
   if(abs(v)>.82)s=add(s,mul(n,Math.sign(v)))
  }
  return unit(s)
 })
}
const light=unit([-.49,-.24,.84])
function rect(points){
 const lo=[Infinity,Infinity],hi=[-Infinity,-Infinity]
 for(const p of points)for(let j=0;j<2;j++){lo[j]=min(lo[j],p[j]);hi[j]=max(hi[j],p[j])}
 return [mid(lo,hi),sub(hi,lo)]
}
// Shared triangle scan conversion. Closer points have higher depth.
function raster(w,h,points,list,shade,tex,shadowOnly=false,depthMap=null){
 const dep=depthMap||new Float32Array(w*h).fill(-Infinity)
 let tile,ctx,data,buf
 if(!shadowOnly){tile=paper(w,h);ctx=tile.getContext('2d');data=ctx.createImageData(w,h);buf=data.data}
 for(let fi=0;fi<list.length;fi++){
  const f=list[fi],ix=f.idx||f,[i,j,k]=ix,p=points[i],q=points[j],r=points[k]
  const [x,y,z]=p,a=q[0]-x,b=q[1]-y,c=r[0]-x,d=r[1]-y,det=a*d-b*c
  if(abs(det)<1e-6)continue
  const l=max(0,ceil(min(x,q[0],r[0]))),rr=min(w-1,floor(max(x,q[0],r[0]))),t=max(0,ceil(min(y,q[1],r[1]))),bottom=min(h-1,floor(max(y,q[1],r[1])))
  if(rr<l||bottom<t)continue
  const vx=d/det,vy=-c/det,ux=-b/det,uy=a/det,s=q[2]-z,g=r[2]-z
  let m,n,o
  if(!shadowOnly){
   if(tex){m=panel[i];n=panel[j];o=panel[k]}
   else [m,n,o]=shade(f)
  }
  for(let Y=t;Y<=bottom;Y++){
   let v=(l-x)*vx+(Y-y)*vy,u=(l-x)*ux+(Y-y)*uy
   for(let X=l,index=Y*w+l;X<=rr;X++,index++,v+=vx,u+=ux){
    const j0=1-u-v
    if(v<-.00001||u<-.00001||j0<-.00001)continue
    const zz=z+s*v+g*u
    if(zz<=dep[index])continue
    dep[index]=zz
    if(shadowOnly)continue
    const dst=index*4
    if(tex){
     const tx=clamp((m[3]*j0+n[3]*v+o[3]*u)*tex.w-.5,0,tex.w-1.001),ty=clamp((m[4]*j0+n[4]*v+o[4]*u)*tex.h-.5,0,tex.h-1.001)
     const dx=tx-floor(tx),dy=ty-floor(ty),ptr=(floor(ty)*tex.w+floor(tx))*4
     for(let k=0;k<3;k++){
      const a=ptr+k,b=a+tex.w*4
      buf[dst+k]=((1-dx)*tex.data[a]+dx*tex.data[a+4])*(1-dy)+((1-dx)*tex.data[b]+dx*tex.data[b+4])*dy
     }
    }else{
     for(let k=0;k<3;k++)buf[dst+k]=j0*m[k]+v*n[k]+u*o[k]
    }
    buf[dst+3]=255
   }
  }
 }
 if(shadowOnly)return dep
 ctx.putImageData(data,0,0)
 return tile
}
function shadows(){
 const r=unit(cross([0,0,1],light)),u=cross(r,light)
 const size=1300
 const q=verts.map(({p})=>[size/2+dot(r,sub(p,[31,0,0]))*17,size/2+dot(u,sub(p,[31,0,0]))*17,dot(light,p)])
 const z=raster(size,size,q,faces,null,null,true)
 q.forEach(([x,y,d],i)=>{
  let m=0
  for(let j=-2;j<=2;j++)for(let l=-2;l<=2;l++)if(z[(Math.round(y)+j)*size+Math.round(x)+l]>d+.25)m++
  verts[i].shade=m/25
 })
}
shadows()
function fill(c,w,h){
 const g=c.createRadialGradient(w*.55,h*.4,0,w*.5,h*.45,w*.65)
 g.addColorStop(0,'#213d52');g.addColorStop(.65,'#112739');g.addColorStop(1,'#091622')
 c.fillStyle=g;c.fillRect(0,0,w,h)
}
function path(c,pts,col,width=1,dash=[]){
 c.beginPath();pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.strokeStyle=col;c.lineWidth=width;c.setLineDash(dash);c.stroke();c.setLineDash([])
}
function label(c,str,x,y,col=text,size=13,align='left',wt=600){
 c.font=wt+' '+size+'px "Lato",system-ui,sans-serif';c.textAlign=align;c.fillStyle=col;c.fillText(str,x,y)
}
function mark(c,p,r,col=gold){
 const [x,y]=p
 c.beginPath();c.arc(x,y,r,0,PI*2);c.strokeStyle='#071522cc';c.lineWidth=4;c.stroke()
 c.strokeStyle=col;c.lineWidth=1.65;c.stroke()
 for(let i=0;i<4;i++){
  const u=i*PI/2,v=[cos(u),sin(u)]
  path(c,[add(p,mul(v,r-3)),add(p,mul(v,r+5))],col,1.25)
 }
}
function plane(c,w,h,d=2,close=false,shell=true,locator=null){
 fill(c,w,h)
 const [az,el]=(close?closeOrbit:orbit).map(a=>a*rad),near=mode==='nose',mobile=w<530
 const eye=[sin(az)*cos(el),-cos(az)*cos(el),sin(el)],right=[cos(az),sin(az),0],down=cross(right,eye)
 const detailLines=mode==='all'&&nearLines
 const gap=mode==='gap'
 const base=locator?locator.target:gap?mid(DATA.gapFits[0].center,DATA.gapFits[0].skin):detailLines?DATA.family[0].centre:close?mid(trialPoint(),[2.3,-1.3,.32]):near?[2.23,.53,.28]:[31,0,0]
 const rot=p=>{const v=sub(p,base);return [dot(v,right),dot(v,down),dot(v,eye)]}
 const screen=verts.map(v=>rot(v.p)),[center,span]=rect(screen)
 const size=close?Math.hypot(...sub(base,trialPoint()))*2:0
 const scale=locator?locator.scale(span):gap?zoom*min(w/1.65,(h-80)/.96):detailLines?zoom*min(w/5.8,(h-64)/3.4):close?min(w/max(5.65,size+2),(h-67)/max(3.1,size+1.8)):zoom*(near?min(w/6.7,(h-47)/3.65):min((w-(mobile?42:88))/span[0],(h-(mobile?85:82))/span[1]))
 let cx=w/2-(near||close||detailLines||gap||locator?0:center[0])*scale,cy=h/2-(near||close||detailLines||gap||locator?0:center[1])*scale+2
 if(locator){
  cx-=center[0]*scale*locator.wide
  cy-=center[1]*scale*locator.wide
 }
 if((mode==='shared'||mode==='all')&&!detailLines&&!close&&zoom>1){
  const t=rot(mode==='all'?DATA.family[0].centre:trialPoint())
  cx+=clamp(cx+t[0]*scale,75,w-75)-cx-t[0]*scale
  cy+=clamp(cy+t[1]*scale,80,h-80)-cy-t[1]*scale
 }
 const view=([x,y,z])=>[cx+x*scale,cy+y*scale,z]
 const project=p=>view(rot(p))
 const pixels=screen.map(q=>{let [x,y,z]=view(q);return [d*x,d*y,z]})
 const fine=near||close||detailLines?1:5
 if(abs(sin(el))>.055)for(let k=-12;k<=16;k++){
  const line=(a,b)=>path(c,[project(a),project(b)],k===0?'#87b7d132':'#87b7d116',.8,k===0?[5,5]:[])
  const x=k*fine,y=k*fine
  line([x,-70,0],[x,70,0]);line([-65,y,0],[98,y,0])
 }
 const half=unit(add(eye,light))
 function shade(f){
  const col=f.col,r=col>>16,g=col>>8&255,b=col&255
  const sign=dot(eye,f.normal)>0?1:-1
  return f.ns.map((n,i)=>{
   const facing=abs(dot(eye,n)),ill=max(0,sign*dot(light,n))
   const sky=sign*n[2],sh=verts[f.idx[i]].shade
   const spec=max(0,sign*dot(n,half))**42*(col===0x19364d?65:15)*(1-sh)
   const br=(.615+.14*sky+.27*ill+.029*(1-facing))*(1-.24*sh)
   const rim=13*(1-facing)**3
   return [r*br+spec+rim*.54,g*br+spec+rim*.8+5*(1-sky),b*br+spec+rim+10*(1-sky)]
  })
 }
 c.save();if(near)c.globalAlpha=shell?.26:0
 const W=Math.round(w*d),H=Math.round(h*d)
 const buffer=locator||gap||mode==='all'||mode==='shared'?new Float32Array(W*H).fill(-Infinity):null
 // Window guides stand 25 mm above the shell. Keep them out of the
 // locator depth test, while still occluding traces on the far side.
 const solid=locator?faces.filter(f=>f.part!=='Windows and door guides'):faces
 const guides=locator&&!locator.hideGuides
 c.drawImage(raster(W,H,pixels,gap?faces.filter(f=>f.part==='Fuselage'):guides?faces:solid,shade,null,false,guides?null:buffer),0,0,w,h);c.restore()
 if(guides)raster(W,H,pixels,solid,null,null,true,buffer)
 if(gap&&showPiece&&texture){
  const tr=DATA.gapFits[alternate].transform
  const pixels=panel.map(p=>{
   const [x,y,z]=project(tr.map(r=>dot(r,p)+r[3]))
   return [d*x,d*y,z]
  })
  c.drawImage(raster(W,H,pixels,triangles,null,texture,false,buffer),0,0,w,h)
 }
 // Hide segments behind the reference mesh. A pixel-scale tolerance
 // prevents coplanar guides from flickering against a sampled surface.
 if(buffer)project.visible=([x,y,z])=>{
  const u=Math.round(x*d),v=Math.round(y*d)
  return u>=0&&u<W&&v>=0&&v<H&&z+1.4/(scale*d)>=buffer[v*W+u]
 }
 if(locator)return {project,scale,eye}
 const sz=clamp(w/65,11,18)
 if(gap){
  filmGap(c,w,h,project)
  c.fillStyle='#081725ef';c.fillRect(0,0,w,38);c.fillRect(0,h-37,w,37)
  label(c,['ORIGINAL FIT','OMIT Z97 NOSE','ON SKIN'][alternate],12,25,text,sz+1)
  label(c,alternate===2?'12 / 12 touch by design':DATA.gapFits[alternate].hits+' / 12 axes intersect',w-12,25,gold,sz,'right')
  if(.2*scale<w*.35){
   path(c,[[14,h-21],[14,h-14],[14+.2*scale,h-14],[14+.2*scale,h-21]],text,1.5)
   label(c,'20 cm',22+.2*scale,h-11,text,sz)
  }
  label(c,'Reference shell',w-12,h-12,subtle,sz,'right')
  return
 }else if(mode==='all'){
  allOverlay(c,w,h,project)
 }else if(mode==='shared'){
  sharedOverlay(c,w,h,project,close)
 }else if(near){
  c.fillStyle='#87d8ffaa'
  for(const p of cloud){let [x,y]=project(p);c.fillRect(x-1,y-1,2,2)}
  for(const ring of DATA.guides){
   let pts=[]
   for(const v of [...ring,null]){
    if(v)pts.push(project(v))
    else{if(pts.length>1){path(c,pts,ink,4);path(c,pts,aqua,1.8)}pts=[]}
   }
  }
 }else if(show){
  const [u,v]=project(DATA.family[0].centre),r=clamp(scale*1.8,11,48)
  if(u>0&&v>0&&u<w&&v<h){
   mark(c,[u,v],r)
   const flip=u>w*.65,k=flip?-1:1,j=v>h*.38?-1:1
   const a=clamp(u+k*6,15,w-15),b=clamp(v+j*(r+max(46,4.4*sz)),59,h-53)
   const start=add([u,v],mul(unit2(a-u,b-v),r))
   path(c,[start,[a,b],[a+18*k,b]],'#142435b0',3)
   path(c,[start,[a,b],[a+18*k,b]],gold,1.4)
   const tx=a+23*k,align=flip?'right':'left'
   const len=sz*4.5+13
   c.fillStyle='#0c2032ef';c.beginPath();c.roundRect(tx-(flip?len-8:8),b-sz*.93,len,sz*1.82,6);c.fill()
   c.shadowColor=ink;c.shadowBlur=4
   label(c,'Cockpit',tx,b+sz*.32,gold,sz+1,align,700);c.shadowBlur=0
  }
 }
 if(close||detailLines){c.fillStyle='#091622e0';c.fillRect(0,0,w,36);c.fillRect(0,h-34,w,34)}
 label(c,close?'COCKPIT   /   '+['TIP FIT','J007 RIMS','J012 RIMS','J015 RIMS'][choice]:near?'MOUNTED COCKPIT   /   TRIAL FIT':'MH17    /    9M-MRD',16,25,text,sz+1,'left',700)
 if(!mobile)label(c,close?'TRIAL PLACEMENT':near?'2,101 PHOTO POINTS':'BOEING 777-200ER',w-16,25,subtle,sz-1,'right',600)
 const spanM=(near||close||detailLines?.5:(scale*10>w*.22?5:10))
 const bar=spanM*scale
 if(bar<w*.32){
  path(c,[[17,h-21],[17,h-15],[17+bar,h-15],[17+bar,h-21]],subtle,1.35)
  label(c,spanM+' m',23+bar,h-12,subtle,sz-1)
 }
 label(c,mode==='all'?(fitLines?'Fitted trial paths':'Projected axes'):close?'Hypothetical paths':near?'Window rims  /  camera fit':'Intact reference',w-15,h-14,subtle,sz,'right')
 return project
}
function unit2(x,y){return mul([x,y],1/Math.hypot(x,y))}
