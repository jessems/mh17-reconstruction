const $=id=>document.getElementById(id),{abs,min,max,cos,sin,floor,ceil,sqrt,PI}=Math
const mesh=$('mesh'),mode=$('mode'),source=$('photo')
const active=(b,v)=>b.setAttribute('aria-pressed',String(v))
const button=(box,title,cb)=>{const b=document.createElement('button');b.innerHTML=title;b.onclick=cb;$(box).append(b);return b}
const rgb=(s)=>s.toLocaleString('en-US')
let current=-1,yaw=0,pitch=0,zoom=1,offsetX=0,offsetY=0,showPoints=false,chosen,observation,detail=false,scheduled=0,drag,hit=[],pixels=[],boxes=[],front,frame
function redraw(){
 if(!scheduled)scheduled=requestAnimationFrame(()=>{scheduled=0;render();photo()})
}
function loadImage(src,cb){
 const im=new Image()
 im.onload=()=>{if(cb)cb(im);redraw()}
 im.src=src;return im
}
const originals=Object.fromEntries(Object.entries(images).map(([key,value])=>[key,loadImage(value)]))
function local(p,u,v,z){
 const scale=p.ids[0]==='J010'?1:2048/p.w
 const a=(p.origin[0]+u*scale-1024)/p.f,b=(p.origin[1]+v*scale-576)/p.f
 let h=1
 for(let i=0;i<6;i++)h=1/(1+p.k*(a*a+b*b)*h*h)
 return [a*h*z,b*h*z,z]
}
for(const [i,p] of collection.entries()){
 const xyz=p.verts.map(([u,v,z])=>local(p,u,v,z/1e5))
 const lo=[0,1,2].map(j=>Math.min(...xyz.map(a=>a[j]))),hi=[0,1,2].map(j=>Math.max(...xyz.map(a=>a[j])))
 p.centre=lo.map((x,j)=>(x+hi[j])/2)
 p.span=hi.map((x,j)=>x-lo[j])
 p.xyz=xyz
 p.samples=p.points.map(([id,x,y,z,...obs])=>({id,x:x/10,y:y/10,xyz:local(p,x/10,y/10,z/1e5),obs:Array.from({length:obs.length/3},(_,j)=>[p.ids[obs[j*3]],obs[j*3+1],obs[j*3+2]])}))
 p.img=loadImage(pics[i],img=>{
  const c=document.createElement('canvas');c.width=img.naturalWidth;c.height=img.naturalHeight
  const g=c.getContext('2d');g.drawImage(img,0,0);p.tex=g.getImageData(0,0,c.width,c.height).data
 })
}
const tabs=['Together','Roadside','MRD','Yard'].map((name,i)=>button('tabs',(i?'<b>0'+i+'</b>':'')+name,()=>select(i-1)))
const angles=[['3D view',-.24,-.14],['Front',0,0],['Side',PI*.45,0],['Above',0,-1.08]]
const views=angles.map(([title],i)=>button('controls',title,()=>orient(i)))
function orient(i){
 front=i;yaw=angles[i][1];pitch=angles[i][2];zoom=1;offsetX=offsetY=0
 views.forEach((b,j)=>active(b,i===j));redraw()
}
function select(i){
 current=i;chosen=null;detail=false
 tabs.forEach((b,j)=>active(b,j===i+1))
 $('photoPane').hidden=i<0
 $('display').classList.toggle('focus',i>=0)
 $('hint').textContent=i<0?'Drag to rotate · Select a piece':'Drag to turn · Pick a point'
 $('tests').textContent='I withheld blocks of nearby points from the surface fit, then checked the largest miss per point in the other photographs. '+(i<0?'Select a piece for its results.':collection[i].test)+' These checks reuse the camera solution and do not give metric accuracy.'
 $('inspect').textContent=i<0?'Inspect roadside panel':'All three pieces'
 $('name').textContent=i<0?'Three independent reconstructions':'0'+(i+1)+'  ·  '+collection[i].name+'  ·  '+collection[i].day
 $('info').textContent=i<0?'The surfaces come from overlapping field photographs. Each has its own scale. Spacing and orientation are for inspection only.':collection[i].text
 if(i>=0){
  const p=collection[i],x=[.51,.56,.66][i]*p.w,y=[.42,.39,.62][i]*p.h
  nearest(p,x,y)
 }
 orient(0)
}
function nearest(p,x,y,id){
 let best=Infinity,q
 for(const s of p.samples){
  const r=(s.x-x)**2+(s.y-y)**2
  if(r<best&&(!id||s.obs.some(o=>o[0]===id))){best=r;q=s}
 }
 if(q)choose(q,id)
}
function choose(q,id){
 chosen=q
 observation=q.obs.find(o=>o[0]===id)||q.obs[0]
 $('tray').replaceChildren()
 for(const o of q.obs){
  const b=button('tray','',()=>choose(q,o[0]))
  const im=originals[o[0]].cloneNode();im.alt='';b.append(im,o[0]);active(b,o===observation)
 }
 const ref=collection[current].ids[0]
 if(!q.obs.some(o=>o[0]===ref)){
  const b=button('tray',ref+' · Texture',()=>choose(q,'reference'))
  active(b,id==='reference')
  if(id==='reference'){
   observation=[ref,null,null];detail=false
   for(const t of $('tray').children)active(t,t===b)
  }
 }
 const [n,x,y]=observation
 $('url').href=src[n];$('source').textContent=n+' · '+q.obs.length+' views'
 $('pixel').textContent='Point '+(q.id+1)+' · '+x+', '+y+' px'
 $('detail').hidden=x==null
 if(x==null){$('source').textContent=n+' · Texture source';$('pixel').textContent='No observation of this point'}
 $('detail').textContent=detail?'Context':'Detail'
 redraw()
}
function ring(ctx,x,y,r=7){
 ctx.beginPath();ctx.arc(x,y,r,0,2*PI)
 ctx.strokeStyle='#0c1724';ctx.lineWidth=4;ctx.stroke();ctx.strokeStyle='#ffd287';ctx.lineWidth=2;ctx.stroke()
 ctx.beginPath();ctx.arc(x,y,1.5,0,2*PI);ctx.fillStyle='#ffe7a9';ctx.fill()
}
function size(c){
 const w=c.clientWidth,h=c.clientHeight
 if(!w||!h)return
 const d=min(2,max(1.35,devicePixelRatio||1),1630/w)
 c.width=Math.round(w*d);c.height=Math.round(h*d)
 return {ctx:c.getContext('2d'),w,h,d,W:c.width,H:c.height}
}
function photo(){
 if(current<0||!chosen)return
 const v=size(source);if(!v)return
 const {ctx,w,h,d}=v,[n,x,y]=observation,im=originals[n]
 if(!im.naturalWidth)return
 const sc=min(w/2048,h/1152)*(detail?3.8:1)
 const l=w/2-(detail?x:1024)*sc,t=h/2-(detail?y:576)*sc
 ctx.scale(d,d);ctx.drawImage(im,l,t,2048*sc,1152*sc);pixels=[]
 for(const q of collection[current].samples){
  const o=q.obs.find(a=>a[0]===n)
  if(!o)continue
  const u=l+sc*o[1],v=t+sc*o[2]
  pixels.push([u,v,q])
  if(showPoints){ctx.fillStyle='#43ffe5b5';ctx.fillRect(u-1,v-1,2,2)}
 }
 if(x!=null)ring(ctx,l+x*sc,t+y*sc)
}
function layout(w,h){
 if(current>=0)return [[current,0,0,w,h-28]]
 if(w<525)return [[0,0,0,w,h*.5],[1,0,h*.5,w*.5,h*.42],[2,w*.5,h*.5,w*.5,h*.42]]
 return [[0,0,0,w*.54,h-30],[1,w*.54,0,w*.46,(h-30)*.54],[2,w*.54,(h-30)*.54,w*.46,(h-30)*.46]]
}
function render(){
 const s=size(mesh);if(!s)return
 const {w,h,W,H,d,ctx}=s
 const rgba=ctx.createImageData(W,H),dst=rgba.data,depth=new Float32Array(W*H),pick=new Int32Array(W*H)
 depth.fill(-Infinity);pick.fill(-1)
 const kind=mode.value,wire=kind==='wire',tex=kind==='texture',coverage=kind==='coverage'
 const ca=cos(yaw),sa=sin(yaw),cb=cos(pitch),sb=sin(pitch)
 const lines=[],points=[],labels=[]
 boxes=layout(w,h)
 frame={W,d,pick}
 for(const [i,l,t,bw,bh] of boxes){
  const p=collection[i],{xyz,faces,centre:C,verts}=p
  if(!p.tex)continue
  const tw=p.img.naturalWidth,th=p.img.naturalHeight
  const pos=(q)=>{
   const a=q[0]-C[0],b=q[1]-C[1],c=q[2]-C[2]
   const A=a*ca+c*sa,B=b*cb-(c*ca-a*sa)*sb,D=(c*ca-a*sa)*cb+b*sb
   const z=max(C[2]*.16,C[2]+D),u=(A+C[0])/z,v=(B+C[1])/z,r=1+p.k*(u*u+v*v)
   return [u*r,v*r,1/z]
  }
  const q=xyz.map(pos)
  let left=Infinity,right=-Infinity,top=Infinity,bot=-Infinity
  for(const [x,y] of q){left=min(left,x);right=max(right,x);top=min(top,y);bot=max(bot,y)}
  const caption=current<0?30:0,sw=bw*(current<0?.91:.93),sh=(bh-caption)*(current<0?.89:.94)
  const scale=zoom*min(sw/(right-left),sh/(bot-top),max(sw,sh)*C[2]/max(...p.span)*1.55)
  const ox=l+bw/2-scale*(left+right)/2+offsetX,oy=t+(bh+caption)/2-scale*(top+bot)/2+offsetY
  const screen=a=>[(ox+a[0]*scale)*d,(oy+a[1]*scale)*d,a[2]]
  const U=q.map(screen)
  const x0=floor(l*d),x1=min(W-1,ceil((l+bw)*d)-1),y0=floor(t*d),y1=min(H-1,ceil((t+bh+16)*d)-1)
  if(current<0)labels.push([l+bw/2,t+21,'0'+(i+1)+'   '+(w<525?['Roadside panel','MRD fold','Yard ribs'][i]:p.name)])
  if(wire)lines.push([U,faces])
  for(let f=0;f<faces.length;f++){
   const [a,b,c]=faces[f],A=U[a],B=U[b],D=U[c]
   const x=A[0],y=A[1],ax=B[0]-x,ay=B[1]-y,bx=D[0]-x,by=D[1]-y,det=ax*by-ay*bx
   if(abs(det)<.001)continue
   const L=max(x0,ceil(min(x,B[0],D[0]))),R=min(x1,floor(max(x,B[0],D[0]))),T=max(y0,ceil(min(y,B[1],D[1]))),E=min(y1,floor(max(y,B[1],D[1])))
   if(L>R||T>E)continue
   const du=by/det,dv=-bx/det,eu=-ay/det,ev=ax/det
   const u0=verts[a],u1=verts[b],u2=verts[c]
   const o=xyz[a],k=xyz[b],j=xyz[c],r0=k[0]-o[0],r1=k[1]-o[1],r2=k[2]-o[2],s0=j[0]-o[0],s1=j[1]-o[1],s2=j[2]-o[2]
   const nx=r1*s2-r2*s1,ny=r2*s0-r0*s2,nz=r0*s1-r1*s0
   const nx1=nx*ca+nz*sa,ny1=ny*cb-(nz*ca-nx*sa)*sb,nz1=(nz*ca-nx*sa)*cb+ny*sb
   const light=.57+.47*((.35*nx1+.53*ny1+.76*nz1)*(det<0?-1:1))/max(.000000001,sqrt(nx*nx+ny*ny+nz*nz))
   const illum=tex?.91+.11*light:light
   const dist=(u0[3]+u1[3]+u2[3])/3,ratio=min(1,dist/(p.w*.081))
   const red=coverage?68+181*ratio:wire?61:det<0?100:190,green=coverage?227-74*ratio:wire?150:det<0?128:206,blue=coverage?214-140*ratio:wire?172:det<0?146:215
   for(let Y=T;Y<=E;Y++){
    let u=(L-x)*du+(Y-y)*dv,v=(L-x)*eu+(Y-y)*ev
    for(let X=L,m=Y*W+L;X<=R;X++,m++,u+=du,v+=eu){
     if(u<-.00001||v<-.00001||u+v>1.00001)continue
     const a0=(1-u-v)*A[2],a1=u*B[2],a2=v*D[2],z=a0+a1+a2
     if(z<depth[m])continue
     depth[m]=z
     pick[m]=a0>a1?(a0>a2?a:c):(a1>a2?b:c)
     const n=m*4
     if(tex&&det>0){
      const ix=min(tw-1,max(0,floor((a0*u0[0]+a1*u1[0]+a2*u2[0])*tw/(p.w*z))))
      const iy=min(th-1,max(0,floor((a0*u0[1]+a1*u1[1]+a2*u2[1])*th/(p.h*z))))
      const loc=(ix+tw*iy)*4
      dst[n]=p.tex[loc]*illum;dst[n+1]=p.tex[loc+1]*illum;dst[n+2]=p.tex[loc+2]*illum
     }else{
      const level=tex?light:coverage?.68+.32*light:light
      dst[n]=red*level;dst[n+1]=green*level;dst[n+2]=blue*level
     }
     dst[n+3]=255
    }
   }
  }
  if(showPoints||current===i)for(const anchor of p.samples){
   const [x,y]=screen(pos(anchor.xyz))
   if(x/d>=l&&x/d<=l+bw&&y/d>=t&&y/d<=t+bh+18)points.push([x/d,y/d,anchor])
  }
 }
 ctx.putImageData(rgba,0,0)
 if(wire){
  ctx.strokeStyle='#0a223aa0';ctx.lineWidth=.62*d
  for(const [U,faces] of lines){
   ctx.beginPath()
   for(const [a,b,c] of faces){ctx.moveTo(U[a][0],U[a][1]);ctx.lineTo(U[b][0],U[b][1]);ctx.lineTo(U[c][0],U[c][1]);ctx.closePath()}
   ctx.stroke()
  }
 }
 ctx.scale(d,d);ctx.textAlign='center';ctx.font='550 12px system-ui'
 for(const [x,y,name] of labels){
  const tw=ctx.measureText(name).width+18
  ctx.fillStyle='#0a1928de';ctx.strokeStyle='#486172';ctx.beginPath();ctx.roundRect(x-tw/2,y-12,tw,24,6);ctx.fill();ctx.stroke()
  ctx.fillStyle='#b4e8ea';ctx.fillText(name,x,y+4)
 }
 hit=points
 if(showPoints){
  ctx.fillStyle='#46f9e1cf'
  for(const [x,y] of points)ctx.fillRect(x-1.2,y-1.2,2.4,2.4)
 }
 for(const [x,y,p] of points)if(chosen===p)ring(ctx,x,y,8)
 const seen=current<0?collection:[collection[current]]
 const sum=f=>rgb(seen.reduce((v,p)=>v+f(p),0))
 $('status').textContent=sum(p=>p.faces.length)+' triangles · '+sum(p=>p.count)+' depth samples'
 $('legend').hidden=!coverage;$('legend').innerHTML='<span style="color:#69dfd2">Near a sample</span> · <span style="color:#ffbc77">More interpolation</span>'
}
function closest(x,y,list){
 let best=18,result
 for(const [u,v,p] of list){const d=Math.hypot(x-u,y-v);if(d<best){best=d;result=p}}
 return result
}
function click(x,y){
 if(current===-1){
  for(const [i,l,t,w,h] of boxes)if(x>=l&&x<=l+w&&y>=t&&y<=t+h)select(i)
  return
 }
 const p=collection[current],test=closest(x,y,hit)
 if(test){choose(test);return}
 const index=frame.pick[Math.round(y*frame.d)*frame.W+Math.round(x*frame.d)]
 if(index>=0)nearest(p,...p.verts[index].slice(0,2))
}
function rotate(a,b){
 yaw+=a;pitch+=b;views.forEach(v=>active(v,false));redraw()
}
function mag(z){zoom=min(6,max(.52,zoom*z));redraw()}
mesh.onpointerdown=e=>{mesh.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,0]}
mesh.onpointermove=e=>{
 if(!drag)return
 const a=e.clientX-drag[0],b=e.clientY-drag[1]
 drag=[e.clientX,e.clientY,drag[2]+abs(a)+abs(b)]
 if(e.shiftKey){offsetX+=a;offsetY+=b;redraw()}
 else if(drag[2]>3)rotate(-a*.008,b*.008)
}
mesh.onpointerup=e=>{if(drag&&drag[2]<5)click(e.offsetX,e.offsetY);drag=null}
mesh.onpointercancel=()=>drag=null
mesh.onwheel=e=>{e.preventDefault();mag(Math.exp(-e.deltaY*.0015))}
mesh.onkeydown=e=>{
 const act={ArrowLeft:()=>rotate(-.12,0),ArrowRight:()=>rotate(.12,0),ArrowDown:()=>rotate(0,.12),ArrowUp:()=>rotate(0,-.12),'+':()=>mag(1.25),'-':()=>mag(.8),'0':()=>orient(0),Escape:()=>select(-1),Enter:()=>select((current+1)%3)}[e.key]
 if(act){act();e.preventDefault()}
}
source.onclick=e=>{const a=closest(e.offsetX,e.offsetY,pixels);if(a)choose(a,observation[0])}
$('inspect').onclick=()=>select(current<0?0:-1)
$('minus').onclick=()=>mag(.8);$('plus').onclick=()=>mag(1.25);$('home').onclick=()=>orient(0)
$('detail').onclick=()=>{detail=!detail;choose(chosen,observation[0])}
$('marks').onclick=()=>{showPoints=!showPoints;active($('marks'),showPoints);redraw()}
mode.onchange=redraw
$('edition').textContent=(small?'Compact edition. It uses coarser triangles and a subset of the selectable points. Totals for depth samples refer to the underlying fit. ':'Full edition. All retained depth samples are selectable. ')+'Photo coordinates refer to the 2,048 × 1,152 working frames. The MRD fit uses three July 20 views. The roadside and yard fits use July 23 views. The original photos are by Jeroen Akkermans.'
new ResizeObserver(redraw).observe(mesh)
active($('marks'),false)
select(-1)
