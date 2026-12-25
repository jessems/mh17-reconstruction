const elem=id=>document.getElementById(id)
const canvas=elem('scene'), ctx=canvas.getContext('2d')
const geo=data.geo, n=geo.n, side=geo.side
const rad=Math.PI/180, clamp=(v,a,b)=>Math.min(b,Math.max(a,v))
const teal='#7ce9e5',gold='#ffca80',ink='#0c1924'
const placeNames=['Road junction','Southern field','Roofs']
const dates={oct12:'Oct 2012',jul20:'20 Jul · QB',wv1:'20 Jul · WV1',jul21:'21 Jul · WV2'}
const cache=new Map()
let site='terrain',date='jul20',pick=0,frame=0,photo=true,filter=false,zoom=1,az=0,tilt=0,drawRequest=0
if(self!==top&&location.protocol==='about:')elem('ground').classList.add('inApp')
const gps=()=>site==='gps'
const mapMode=()=>site==='terrain'||gps()
function buttons(id,list,active,callback){
  elem(id).replaceChildren(...list.map((label,i)=>{
    const b=document.createElement('button')
    b.type='button'
    b.textContent=label
    b.setAttribute('aria-pressed',i===active)
    b.onclick=()=>{callback(i);update()}
    return b
  }))
}
function reset(){
  az=mapMode()?13*rad:0
  tilt=mapMode()?52*rad:0
  zoom=1;pick=0;photo=true
}
function status(){
  const d=data[site]
  let legend,desc
  if(gps()){
    legend=['275–320 m · '+(filter?'4× height':'True vertical scale'),pick?'A  70 photos  ·  B  24  ·  C  3':'1.50 km across · 5 m contours']
    desc=pick?'These three GPS values fall only 21–37 m apart. The 97 tagged photos share four GPS timestamps. The values cannot resolve individual camera stops or wreckage positions.':'This relief shows the area around the November camera tags, roughly 6 km west of the July satellite scene. The marker groups all three recorded positions. No wreckage has been placed here.'
  }else if(mapMode()){
    legend=[(side/1000).toFixed(2)+' km across · '+(filter?'4× height':'True vertical scale'),'Elevation samples ≈ 20–31 m']
    desc=[
      'Compare the dark patch at 1 across the two 20 July images. The parallel roofs at 3 are already visible in 2012. The images differ in season and lighting.',
      'Both 20 July images show a dark patch crossing the track west of the junction. I cannot see the same outline in 2012. The photographs alone cannot date the change more precisely.',
      'Bright patches appear along the road farther south. The terrain shows their setting, but the image alone cannot identify the objects or establish where they first landed.',
      'The two rows of pale roofs are already visible in 2012. They provide a check on the alignment and illustrate how an older feature could be mistaken for new debris.'
    ][pick]
    if(date==='jul21')desc='Clouds obscure sections of this image. A feature that disappears here may still have been present on the ground.'
    else if(date==='oct12')desc='The track, junction and parallel roofs already existed in 2012. All 20 image matches are in the western half, so use the junction for broad comparisons only.'
  }else{
    const m=d.counts
    legend=['● '+m.three+' in 3+ views',filter?'Two-view points hidden':'● '+(m.kept-m.three)+' in two views']
    desc=site==='post'?'The panel is visible beside a pole. Most matches lie on the metal. The road and surroundings remain largely unmeasured.':'Only 13 points appear in all three views. Many others lie on distant buildings or trees. The yard model gives much weaker evidence about wreckage shape.'
    if(photo&&showDots)desc+=' The photo shows only its own observations.'
    else if(!photo)desc+=' The point cloud has no metre scale.'
  }
  elem('legend').replaceChildren(...legend.map(l=>{const s=document.createElement('span');s.textContent=l;return s}))
  elem('desc').textContent=desc
}
function update(){
  const map=mapMode(),d=data[site]
  elem('choose').value=site
  elem('filter').checked=filter
  elem('filterName').textContent=map?'Exaggerate height 4×':'Only 3+ views'
  elem('location').textContent=gps()?'November · camera area':map?'Hrabove · road and fields':site==='post'?'Roadside panel · P06':'Fenced yard · partial model'
  elem('capture').textContent=gps()?'10 & 12 Nov 2014 · EXIF and shaded relief':map?({oct12:'WorldView-1 · 2012',jul20:'QuickBird · 2014',wv1:'WorldView-1 · 2014',jul21:'WorldView-2 · 2014'}[date]+' · DigitalGlobe'):'23 Jul 2014 · '+d.registered+' views · Location unverified'
  if(gps()){
    elem('views').replaceChildren()
    buttons('places',['Area','GPS tags'],pick,i=>{reset();pick=i;if(i){zoom=7;tilt=18*rad;az=0}})
  }else if(map){
    buttons('views',Object.values(dates),Object.keys(dates).indexOf(date),i=>date=Object.keys(dates)[i])
    buttons('places',['Area',...placeNames.map((s,i)=>(i+1)+' '+s)],pick,i=>{
      reset();pick=i
      if(i){zoom=2.55;tilt=38*rad;az=0}
    })
  }else{
    buttons('views',d.frames.map(f=>f[0]),frame,i=>{frame=i;reset()})
    buttons('places',['Photo','Photo + points','3D points'],photo?showDots?1:0:2,i=>{reset();photo=i!==2;showDots=i===1})
  }
  status();request()
}
function request(){
  if(!drawRequest)drawRequest=requestAnimationFrame(draw)
}
// Hypsometric shading of the November grid. Use the same diagonal as the mesh.
function relief(){
  const w=n*12,tex=new Uint32Array(w*w),vals=data.nov
  for(let y=0;y<w;y++)for(let x=0;x<w;x++){
    const u=x/12,v=y/12,i=u|0,j=v|0,s=u-i,t=v-j,h=j*(n+1)+i
    const a=vals[h]/10,b=vals[h+1]/10,c=vals[h+n+1]/10,d=vals[h+n+2]/10
    const z=s+t<1?a+(b-a)*s+(c-a)*t:d+(b-d)*(1-t)+(c-d)*(1-s)
    const light=clamp(4*(d-a),-32,32),q=clamp((z-275)/45,0,1)
    const band=Math.abs(z-5*Math.round(z/5))<.11?.60:1
    const colors=[36+171*q,91+108*q,109+38*q].map(c=>Math.round((c+light)*band))
    tex[y*w+x]=0xff000000|(colors[2]<<16)|(colors[1]<<8)|colors[0]
  }
  return {image:{width:w},tex,ready:true}
}
function asset(k){
  if(k==='gps'&&!cache.has(k))cache.set(k,relief())
  if(!cache.has(k)){
    const image=new Image()
    const entry={image}
    cache.set(k,entry)
    image.onload=()=>{
      if(k in dates){
        const a=document.createElement('canvas')
        a.width=image.width;a.height=image.height
        const c=a.getContext('2d')
        c.drawImage(image,0,0)
        entry.tex=new Uint32Array(c.getImageData(0,0,a.width,a.height).data.buffer)
      }
      entry.ready=true;request()
    }
    image.src=pics[k]
  }
  return cache.get(k)
}
function draw(){
  drawRequest=0
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(!w||!h)return
  const dpr=Math.min(devicePixelRatio||1.5,2,1450/w)
  const W=Math.round(w*dpr),H=Math.round(h*dpr)
  if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H}
  ctx.setTransform(dpr,0,0,dpr,0,0)
  ctx.clearRect(0,0,w,h)
  const a=asset(gps()?'gps':mapMode()?date:data[site].frames[frame][0])
  if(!a.ready)return
  if(mapMode())terrain(w,h,W,H,dpr,a)
  else scene(w,h,a.image)
}
// Orthographic z-buffer. The three textures use the same measured surface.
function terrain(w,h,W,H,dpr,a){
  const sa=Math.sin(az),ca=Math.cos(az),st=Math.sin(tilt),ct=Math.cos(tilt)
  const scale=zoom*Math.min(w*.777,h*1.095),factor=filter?4:1
  const origin=pick&&!gps()?geo.targets[pick-1]:[.5,.5]
  const z=(i,j)=>gps()?data.nov[j*(n+1)+i]*.1:data.surface[j*(n+1)+i]*.01
  const level=z(Math.round(n*origin[0]),Math.round(n*origin[1]))
  function project(u,v,e){
    const x=u-origin[0],y=v-origin[1],r=x*sa+y*ca,t=(e-level)*factor/side
    return [(w/2+(ca*x-sa*y)*scale)*dpr,(h*.478+(r*ct-t*st)*scale)*dpr,r*st+t*ct,u,v]
  }
  const grid=[]
  for(let j=0;j<=n;j++)for(let i=0;i<=n;i++)grid.push(project(i/n,j/n,z(i,j)))
  const img=ctx.createImageData(W,H),pix=new Uint32Array(img.data.buffer)
  const depths=new Float32Array(W*H).fill(-Infinity),s=a.image.width,tex=a.tex
  function tri(A,B,C,color){
    const x0=Math.max(0,Math.ceil(Math.min(A[0],B[0],C[0]))),x1=Math.min(W-1,Math.floor(Math.max(A[0],B[0],C[0])))
    const y0=Math.max(0,Math.ceil(Math.min(A[1],B[1],C[1]))),y1=Math.min(H-1,Math.floor(Math.max(A[1],B[1],C[1])))
    if(x0>x1||y0>y1)return
    const bx=B[0]-A[0],by=B[1]-A[1],cx=C[0]-A[0],cy=C[1]-A[1],det=bx*cy-by*cx
    if(Math.abs(det)<1e-7)return
    for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
      const dx=x-A[0],dy=y-A[1],b=(dx*cy-dy*cx)/det,c=(dy*bx-dx*by)/det,o=1-b-c
      if(b< -1e-6||c< -1e-6||o< -1e-6)continue
      const dep=A[2]*o+B[2]*b+C[2]*c,at=y*W+x
      if(dep<=depths[at])continue
      depths[at]=dep
      if(color){pix[at]=color;continue}
      const u=clamp(Math.floor((o*A[3]+b*B[3]+c*C[3])*s),0,s-1)
      const v=clamp(Math.floor((o*A[4]+b*B[4]+c*C[4])*s),0,s-1)
      pix[at]=tex[v*s+u]
    }
  }
  function edge(a,b,color){
    const base=gps()?262:193,c=project(a[3],a[4],base),d=project(b[3],b[4],base)
    tri(a,b,c,color);tri(b,c,d,color)
  }
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){
    const k=j*(n+1)+i,b=grid[k],c=grid[k+1],d=grid[k+n+1],e=grid[k+n+2]
    tri(b,c,d);tri(d,c,e)
    if(j===0)edge(b,c,0xff4c3c30)
    if(j===n-1)edge(d,e,0xff4c3c30)
    if(i===0)edge(b,d,0xff5e5044)
    if(i===n-1)edge(c,e,0xff5e5044)
  }
  ctx.putImageData(img,0,0)
  ctx.lineWidth=1.5;ctx.textAlign='center';ctx.textBaseline='middle'
  ctx.font='bold 12px system-ui'
  const targets=gps()?(pick?geo.gps:[geo.gps[0]]):geo.targets
  targets.forEach(([u,v],i)=>{
    if(!gps()&&pick&&pick!==i+1)return
    const ii=Math.floor(u*n),jj=Math.floor(v*n),s=u*n-ii,t=v*n-jj
    const a=z(ii,jj),b=z(ii+1,jj),c=z(ii,jj+1),d=z(ii+1,jj+1)
    const p=project(u,v,s+t<1?a+(b-a)*s+(c-a)*t:d+(b-d)*(1-t)+(c-d)*(1-s))
    const x=p[0]/dpr,y=p[1]/dpr
    const h1=gps()&&i===1?-26:Math.min(y-14,26)
    ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x,y-h1)
    ctx.strokeStyle=gold;ctx.stroke()
    disc(x,y,3,gold)
    disc(x,y-h1,10,ink);ctx.strokeStyle=gold;ctx.stroke()
    ctx.fillStyle=gold;ctx.fillText(gps()?(pick?'ABC'[i]:'•'):i+1,x,y-h1)
  })
  ctx.save()
  ctx.translate(29,33)
  const ang=az+(gps()?0:geo.north)
  ctx.rotate(Math.atan2(Math.sin(ang),ct*Math.cos(ang)))
  ctx.fillStyle='#f5fcff';ctx.beginPath();ctx.moveTo(0,-12);ctx.lineTo(6,8);ctx.lineTo(0,4);ctx.lineTo(-6,8);ctx.closePath();ctx.fill()
  ctx.restore()
  ctx.fillStyle='#f5fcff';ctx.fillText('N',29,11)
  const meters=[500,250,100,50,20,10].find(v=>v/side*scale<Math.min(w*.34,120))||10
  const bar=meters/side*scale
  ctx.fillStyle='#0a1721de';ctx.fillRect(8,h-41,bar+20,35)
  ctx.fillStyle='#d2e8f2';ctx.fillText(meters+' m',18+bar/2,h-30)
  ctx.strokeStyle='#d2e8f2';ctx.beginPath();ctx.moveTo(18,h-20);ctx.lineTo(18,h-15);ctx.lineTo(18+bar,h-15);ctx.lineTo(18+bar,h-20);ctx.stroke()
}
function disc(x,y,r,color){
  ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=color;ctx.fill()
}
function median(v){return v.sort((a,b)=>a-b)[Math.floor(v.length/2)]}
let showDots=true
function scene(w,h,img){
  const d=data[site],M=d.frames[frame][1],[f,cx,cy,k]=d.camera
  const pts=d.cloud.map(([x,y,z,n,mask])=>[...M.map(t=>1e-4*(t[0]*x+t[1]*y+t[2]*z)+t[3]),n,mask&(1<<frame)])
  const matched=pts.filter(p=>p[4])
  const ca=Math.cos(az),sa=Math.sin(az),ct=Math.cos(tilt),st=Math.sin(tilt)
  const origin=[0,1,2].map(i=>median(matched.map(p=>p[i])))
  const scale=Math.min(w/2048,h/1152)*zoom
  if(photo)ctx.drawImage(img,w/2-1024*scale,h/2-576*scale,2048*scale,1152*scale)
  const sorted=[]
  for(const [x,y,z,t,seen] of pts){
    if(filter&&t<3)continue
    if(photo&&(!seen||!showDots))continue
    let u,v,depth=z
    if(photo){
      const a=x/z,b=y/z,s=f*(1+k*(a*a+b*b))
      u=cx-1024+a*s;v=cy-576+b*s
    }else{
      const p=x-origin[0],q=y-origin[1],r=z-origin[2]
      const d=p*sa+r*ca
      depth=origin[2]+d*ct+q*st
      if(depth<=0)continue
      u=f*(p*ca-r*sa)/depth;v=f*(q*ct-d*st)/depth
    }
    sorted.push([w*.5+scale*u,h*.5+scale*v,depth,t])
  }
  sorted.sort((a,b)=>b[2]-a[2])
  for(const [x,y,z,t] of sorted){
    const size=(w<500?1.55:2.3)*(t>=3?1:.79)
    disc(x,y,size+.7,'#06121bea');disc(x,y,size,t>=3?teal:gold)
  }
}
function orbit(dx,dy){
  if(!mapMode()&&photo){photo=false;update()}
  az+=dx*.008
  tilt=clamp(tilt+dy*.008,mapMode()?0:-1.4,mapMode()?1.37:1.4)
  request()
}
function magnify(t){zoom=clamp(zoom*t,.48,7);request()}
let start
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);start=[e.clientX,e.clientY]}
canvas.onpointermove=e=>{
  if(!start||!canvas.hasPointerCapture(e.pointerId))return
  const dx=e.clientX-start[0],dy=e.clientY-start[1]
  if(Math.abs(dx)+Math.abs(dy)<2)return
  start=[e.clientX,e.clientY];orbit(dx,dy)
}
canvas.onlostpointercapture=()=>start=null
canvas.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.001))}
canvas.onkeydown=e=>{
  const act={ArrowLeft:()=>orbit(-20,0),ArrowRight:()=>orbit(20,0),ArrowUp:()=>orbit(0,-20),ArrowDown:()=>orbit(0,20),'+':()=>magnify(1.25),'=':()=>magnify(1.25),'-':()=>magnify(.8),Home:()=>elem('home').click()}[e.key]
  if(act){act();e.preventDefault()}
}
elem('home').onclick=()=>{reset();showDots=true;update()}
elem('plus').onclick=()=>magnify(1.25)
elem('minus').onclick=()=>magnify(.8)
elem('choose').onchange=e=>{site=e.target.value;frame=0;filter=false;showDots=true;reset();update()}
elem('filter').onchange=e=>{filter=e.target.checked;status();request()}
new ResizeObserver(request).observe(canvas)
reset();update()
