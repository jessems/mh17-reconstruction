// Orthographic, depth-tested triangle rasterizer. Works offline without WebGL or a GPU.
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d',{alpha:true})
let W,H,dpr,buf,depth,proj,view,scale,offset,project,screen,screenUp
const maxVerts=Math.max(...meshList.map(m=>m.p.length))
const verts=new Float32Array(maxVerts),lights=new Float32Array(maxVerts/3)
const light=norm([-.55,-.46,1])
function raster(m){
  const {p,n,idx,color}=m, metal=m===hull||m===rear, glazing=m===glassMat||m===pass
  let [R,G,B]=color
  const luminous=['fracture','evidence','pressure','estimates'].includes(m.layer)
  const pixels=buf.data
  let len=longEnd
  for(let i=0,j=0;i<p.length;i+=3,j++){
    let x=p[i],y=p[i+1],z=p[i+2]
    verts[i]=offset[0]+scale*(x*screen[0]+y*screen[1])
    verts[i+1]=offset[1]-scale*(x*screenUp[0]+y*screenUp[1]+z*screenUp[2])
    verts[i+2]=x*view[0]+y*view[1]+z*view[2]
    const a=n[i],b=n[i+1],c=n[i+2],nv=a*view[0]+b*view[1]+c*view[2],f=nv>0?1:-1
    const nd=f*(a*light[0]+b*light[1]+c*light[2]),up=f*c
    const refl=Math.max(0,2*nd*Math.abs(nv)-dot(view,light))
    lights[j]=luminous?1:glazing?.65+Math.max(0,up)*.9+1.8*refl**10:
      .53+.35*Math.max(0,nd)+.12*up+.14*(1-Math.abs(nv))**3+.15*refl**24
  }
  for(let t=0;t<idx.length;t+=3){
    const i=idx[t]*3,j=idx[t+1]*3,k=idx[t+2]*3
    if(p[i]>len+.001) continue
    let ax=verts[i],ay=verts[i+1],bx=verts[j],by=verts[j+1],cx=verts[k],cy=verts[k+1]
    let x0=Math.max(0,Math.ceil(Math.min(ax,bx,cx))),x1=Math.min(W-1,Math.floor(Math.max(ax,bx,cx)))
    let y0=Math.max(0,Math.ceil(Math.min(ay,by,cy))),y1=Math.min(H-1,Math.floor(Math.max(ay,by,cy)))
    if(x1<x0||y1<y0)continue
    const det=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
    if(Math.abs(det)<1e-7)continue
    const ux=(cy-ay)/det,uy=(ax-cx)/det,vx=(ay-by)/det,vy=(bx-ax)/det
    const l=lights[idx[t]],lu=lights[idx[t+1]]-l,lv=lights[idx[t+2]]-l
    const dz=verts[i+2],du=verts[j+2]-dz,dv=verts[k+2]-dz
    for(let y=y0;y<=y1;y++){
      let u=(x0-ax)*ux+(y-ay)*uy,v=(x0-ax)*vx+(y-ay)*vy
      for(let x=x0,o=y*W+x;x<=x1;x++,o++,u+=ux,v+=vx){
        if(u<-.00001||v<-.00001||u+v>1.00001)continue
        const z=dz+du*u+dv*v
        if(z<=depth[o])continue
        depth[o]=z
        let f=l+lu*u+lv*v, r=R,g=G,b=B
        if(metal){
          const h=p[i+2]+(p[j+2]-p[i+2])*u+(p[k+2]-p[i+2])*v
          // Schematic livery bands, excluded from evidence.
          if(h>.46&&h<.81){r=180;g=52;b=61}
          if(h>.105&&h<=.46){r=33;g=66;b=128}
          if(h<.105){r=166;g=181;b=193}
          if(det<0)f*=.47
        }
        let s=o*4
        pixels[s]=r*f;pixels[s+1]=g*f;pixels[s+2]=b*f;pixels[s+3]=255
      }
    }
  }
}
function path(points,color,w=1,dash=[]){
  ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=w;ctx.setLineDash(dash)
  points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y))
  ctx.stroke();ctx.setLineDash([])
}
function visible(pt){let [x,y,z]=project(pt),j=Math.round(y*dpr)*W+Math.round(x*dpr)
  return x>=0&&x<cw&&y>=0&&y<ch&&depth[j]<z+.073}
function circle([x,y],r,fill,line,width=1){
  ctx.beginPath();ctx.arc(x,y,r,0,tau)
  if(fill){ctx.fillStyle=fill;ctx.fill()}
  if(line){ctx.strokeStyle=line;ctx.lineWidth=width;ctx.stroke()}
}
let cw,ch
function draw(){
  const box=canvas.getBoundingClientRect()
  cw=box.width;ch=box.height
  if(!cw||!ch)return
  dpr=moving?Math.min(1,940/cw):clamp(1640/cw,1,2)
  let w=Math.round(cw*dpr),h=Math.round(ch*dpr)
  if(w!==W||h!==H){
    canvas.width=W=w;canvas.height=H=h
    buf=ctx.createImageData(w,h)
    depth=new Float32Array(w*h)
  }else buf.data.fill(0)
  depth.fill(-Infinity)
  let {az,el,center,span,zoom,pan}=cam, a=az*rad,e=el*rad
  view=[Math.sin(a)*Math.cos(e),-Math.cos(a)*Math.cos(e),Math.sin(e)]
  screen=[Math.cos(a),Math.sin(a),0];screenUp=cross(view,screen)
  scale=Math.min(W/span,H/cam.height)*zoom
  offset=[(cw*.5+pan[0])*dpr-dot(center,screen)*scale,(ch*.51+pan[1])*dpr+dot(center,screenUp)*scale]
  project=p=>[(offset[0]+dot(p,screen)*scale)/dpr,(offset[1]-dot(p,screenUp)*scale)/dpr,dot(p,view)]
  for(const m of meshList){
    if(m.layer==='all'||m.layer==='long'||(!tracking&&!recording&&!photographic&&layers[m.layer]))raster(m)
  }
  baseReady=true
  decorate()
}
function decorate(){
  if(!baseReady)return
  ctx.putImageData(buf,0,0)
  ctx.setTransform(dpr,0,0,dpr,0,0)
  marks()
  const metres=[.1,.2,.5,1,2,5,10].find(i=>i*scale/dpr>45)||10, px=metres*scale/dpr
  path([[21,ch-29],[21,ch-23],[21+px,ch-23],[21+px,ch-29]],'#b3c6d6',1.3)
  ctx.font='11px monospace';ctx.fillStyle='#d8e4ed';ctx.fillText(metres+' m',21,ch-35)
  ctx.setTransform(1,0,0,1,0,0)
}
const ice='#78e7f0',warm='#ffb366',coral='#ff8065',gold='#ffd388'
const points=[...panel,...pane]
let hits=[],baseReady=false
function sourcePosition(){
  const [x,y,z]=models[choice][1]
  return [x,control===1?-y:y,control===2?-z:z]
}
// Clip the schematic rays to the depth buffer of the same shell used for the photo marks.
function drawRays(source,mask){
  const end=project(source)
  for(let i=0;i<points.length;i++){
    if(!mask[i])continue
    const start=project(points[i])
    const chosen=i===highlight
    const alpha=highlight<0?'61':chosen?'ff':'1c'
    const n=Math.max(3,Math.min(400,Math.ceil(Math.hypot(start[0]-end[0],start[1]-end[1])*trace/3)))
    ctx.beginPath()
    let pen=false,tip
    for(let j=0;j<=n;j++){
      const t=trace*j/n,x=mix(start[0],end[0],t),y=mix(start[1],end[1],t),z=mix(start[2],end[2],t)
      const pass=x>=0&&y>=0&&x<cw&&y<ch&&depth[Math.floor(y*dpr)*W+Math.floor(x*dpr)]<z+.013
      if(pass){
        if(pen)ctx.lineTo(x,y);else ctx.moveTo(x,y)
        if(j===n)tip=[x,y]
      }
      pen=pass
    }
    ctx.lineWidth=chosen?2.2:.87
    ctx.strokeStyle=(chosen?'#fff7dc':'#56dce8')+alpha
    ctx.stroke()
    if(tip&&trace<1)circle(tip,chosen?4:1.6,chosen?'#fffce9':'#97f8ff')
  }
}
function marks(){
  hits=[]
  if(photographic)return drawPhotoMarks()
  if(recording)return drawRecorder()
  if(tracking)return drawTracks()
  const source=sourcePosition(),mask=checks[choice][control]
  if(layers.paths&&trace>0)drawRays(source,mask)
  if(layers.evidence){
    points.forEach((p,i)=>{
      if(!visible(p))return
      const loc=project(p),selected=i===highlight
      circle(loc,selected?5:clamp(scale/dpr*.03,2,4.4),selected?'white':!mask[i]?'#172538':warm,mask[i]?'#573328':'white',1)
      if(selected)circle(loc,9,null,warm,1.8)
      hits.push([loc,'point',i])
    })
  }
  if(layers.paths){
    if(!control)models.forEach(([,p],i)=>{
      if(i===choice||!visible(p))return
      circle(project(p),4,'#162c41',ice,1.5)
      hits.push([project(p),'estimate',i])
    })
    if(visible(source)){
      const q=project(source)
      circle(q,17,'#48def51a','#8deaf75a')
      circle(q,9,'#0c2638',ice,1.5)
      circle(q,4,ice)
      hits.push([q,'estimate',choice])
    }
  }
  const taken=[]
  for(const [loc,type] of hits){
    if(type==='estimate'||type==='point'){
      const [x,y]=loc,r=type==='point'?5:13
      taken.push([x-r,y-r,x+r,y+r])
    }
  }
  const obstructed=(x,y,w,h)=>taken.some(([u,v,r,b])=>x+w+5>u&&y+h+5>v&&x<r+5&&y<b+5)
  if(cw>630&&!$('aside').hidden)taken.push([cw-$('aside').offsetWidth-20,60,cw,ch])
  for(const key of Object.keys(sites)){
    const site=sites[key],button=$('#pin-'+key)
    if(key==='scan')continue
    const pt=site.pos(),pos=project(pt),[x,y]=pos
    const hide=!layers.labels||!layers[site.layer]||!visible(pt)||x<3||x>cw-3||y<45||y>ch-42
    if(hide){button.hidden=true;continue}
    button.hidden=false
    const w=button.offsetWidth,h=button.offsetHeight
    const [dx,dy]=site.shift
    let located=false
    for(const [u,v] of [[dx,dy],[dx,dy*1.52],[-dx,dy],[dx,-dy],[-dx,-dy],[-dx,dy*1.6]]){
      const endX=x+u*(cw<540?.65:1),endY=y+v*(cw<540?.74:1)
      const left=clamp(endX-(u<0?w:0),8,cw-w-8),top=clamp(endY-h/2,61,ch-h-60)
      if(obstructed(left,top,w,h)||x>left-5&&x<left+w+5&&y>top-10&&y<top+h+10)continue
      const tx=clamp(x,left+3,left+w-3),ty=clamp(y,top+2,top+h-2)
      taken.push([left,top,left+w,top+h])
      const joint=[mix(tx,x,.28),ty]
      path([pos,joint,[tx,ty]],'#08111cbc',2.6)
      path([pos,joint,[tx,ty]],site.tint,1)
      if(!['origin','skin','pane'].includes(key))circle(pos,3.5,site.tint,'#0d1d30',1.4)
      if(!['origin','skin','pane'].includes(key))hits.push([pos,'site',key])
      button.style.transform='translate('+Math.round(left)+'px,'+Math.round(top)+'px)'
      located=true
      break
    }
    button.hidden=!located
  }
}
