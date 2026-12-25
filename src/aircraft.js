const el=id=>document.getElementById(id)
const {collection,images,windows,marks,mode}=data
const amber='#ffd180',aqua='#83ede1'
const model=el('model'),photo=el('photo')
const short=mode==='small'
if(location.protocol==='about:'&&location.href==='about:srcdoc')el('top').hidden=true
if(short)el('edition').textContent='Preview · sampled points and photos'
el('save').hidden=mode!=='full'
el('sourceNote').textContent='J numbers identify Jeroen Akkermans’s July 23 photographs. H numbers refer to photographs in the local news archive. D and N identify individual photographs extracted from the DSB and NLR PDFs. '+(short?'This preview includes a sample of the 3D points and small image previews. Use the full file for pixel inspection.':mode==='medium'?'The main viewer uses reduced previews. The standalone aircraft file embeds the working JPEGs.':'This file embeds the working photographs. Save JPEG preserves the exact image used for the fit.')
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
const sub=(a,b)=>a.map((x,i)=>x-b[i])
const fmt=n=>n.toLocaleString('en-US')
const wrap=(c,p)=>[c.M[0],c.M[1],c.M[2]].map(t=>dot(t,p)+t[3])
function project(c,p){
 const [x,y,z]=wrap(c,p),s=c.focal*(1+c.k*(x*x+y*y)/(z*z))/z
 return [c.size[0]*.5+x*s,c.size[1]*.5+y*s]
}
function button(text,action,pressed){
 const b=document.createElement('button')
 b.type='button';b.textContent=text;b.onclick=action
 if(pressed!=null)b.setAttribute('aria-pressed',pressed)
 return b
}
let align=false,scene,tab=0,selected,visible=[],cloud=[],matches=[],cam,frame,R,centre,scale,yaw=0,pitch=0,zoom=1,drag,queue=0,detail=false,index=0,photoMap
const assets={}
function get(id){
 if(!assets[id]){
  const im=new Image();im.onload=redraw;im.src=pics[id];assets[id]=im
 }
 return assets[id]
}
function decode(row){
 const [id,key,x,y,z,color,angle,err]=row
 const obs=[]
 for(let i=8;i<row.length;i+=3)obs.push([scene.keys[row[i]],row[i+1]/100,row[i+2]/100])
 return {id,key,p:[x/1e6,y/1e6,z/1e6],color,angle:angle/100,err:err/100,obs}
}
const rims=windows.map(g=>g.points.map((t,j)=>t.keep?{guide:g.name+' · '+(j+1),p:t.x,obs:t.obs,err:Math.max(...t.obs.slice(0,3).map(o=>o[3]))}:null))
const guides=rims.flat().filter(Boolean)
const comparing=()=>tab===3
const showGuides=()=>tab===0&&el('trace').checked
const obs=(p,id)=>p.obs.find(x=>x[0]===id)
const countObs=p=>p.guide?3:p.obs.length
const current=()=>comparing()?marks.points[index]:obs(selected,cam)
function pose(on){
 align=on
 el('angle').textContent=on?'Free orbit':'Photo pose'
 el('angle').setAttribute('aria-pressed',on)
 el('hint').textContent=on?'Reprojection · drag to orbit':'Drag to rotate · Select a point'
 el('scale').textContent=on?'In '+cam:'Unscaled'
}
function reset(rot){
 pose(false)
 yaw=pitch=0;zoom=1
 R=rot||scene.R;centre=scene.centre.slice()
 const q=scene.ref.map(p=>R.map(t=>dot(t,sub(p,centre))))
 const span=[0,1].map(i=>q.map(p=>p[i]).sort((a,b)=>a-b))
 const bound=span.map(s=>[s[Math.floor(s.length*.002)],s[Math.floor(s.length*.998)]])
 const d=bound.map(([l,h])=>(h+l)/2)
 centre=centre.map((x,i)=>x+R[0][i]*d[0]+R[1][i]*d[1])
 scale=bound.map(([l,h])=>Math.max(.01,h-l))
 redraw()
}
function choosePoint(p,preferred){
 selected=p
 cam=obs(p,preferred)?preferred:p.obs[0][0]
 refresh()
}
function pickView(id){
 if(!comparing()&&!obs(selected,id)){
  const seen=visible.filter(p=>obs(p,id))
  if(!seen.length)return
  const {size}=images[id]
  const rank=p=>{const o=obs(p,id);return Math.min(4,p.obs.length)*2+(scene.test.get(p.id)<=300?1:0)-Math.hypot(o[1]/size[0]-.5,o[2]/size[1]-.5)-p.err*.15}
  selected=seen.reduce((a,b)=>rank(a)>rank(b)?a:b)
 }
 cam=id;refresh()
}
function filter(){
 visible=cloud.filter(p=>(!el('seeds').checked||p.key)&&(!el('multi').checked||p.obs.length>=3)&&(!el('stable').checked||scene.test.get(p.id)<=300))
 if(!visible.length){
  if(el('seeds').checked)el('seeds').checked=false
  else if(el('stable').checked)el('stable').checked=false
  else el('multi').checked=false
  return filter()
 }
 const allowed=new Set(visible.flatMap(p=>p.obs.map(t=>t[0])))
 el('photoId').replaceChildren(...scene.keys.map(k=>{const o=new Option(k,k);o.disabled=!allowed.has(k);return o}))
 if(!selected||(selected.guide?!showGuides():!visible.includes(selected))){
  const base=['H07','J012','J046'][tab]
  selected=visible.find(p=>!obs(p,base))||visible[0]
  pickView(allowed.has(base)?base:visible[0].obs[0][0])
 }else refresh()
}
function change(t){
 tab=t;detail=false;selected=null
 const comp=comparing()
 for(const [i,b] of [...el('tabs').querySelectorAll('button')].entries())b.setAttribute('aria-pressed',i===t)
 el('traceLabel').hidden=t!==0;el('filters').hidden=el('modelTools').hidden=el('angle').hidden=el('home').hidden=comp
 el('compareBar').hidden=!comp
 el('modelName').textContent=['Cockpit · as displayed','Roadside panel','Fenced yard · fragment','Field · J012'][t]
 if(comp)pose(false)
 el('hint').textContent=comp?'23 July 2014 · J. Akkermans':'Drag to rotate · Select a point'
 el('scale').textContent=comp?'':'Unscaled'
 model.style.cursor=comp?'default':'grab';photo.style.cursor=comp?'default':'crosshair'
 if(comp){
  el('photoId').replaceChildren(...marks.fields.slice(1).map(k=>new Option(k,k)))
  cam='H03';refresh();return
 }
 el('stable').checked=el('multi').checked=el('seeds').checked=el('overlay').checked=false
 scene=collection[tab];scene.test=new Map(scene.trials);cloud=scene.packed.map(decode)
 scene.ref=cloud.filter((p,i)=>i%Math.ceil(cloud.length/6000)===0).map(p=>p.p)
 reset();filter()
}
function refresh(){
 const comp=comparing(),mark=marks.points[index]
 let views
 if(comp){
  el('count').textContent='Visual comparison only'
  el('compareBar').replaceChildren(...marks.points.map(([id],i)=>button(id,()=>{index=i;refresh()},i===index)))
  el('label').textContent=mark[0]+' · '+mark[1]
  el('metrics').textContent='Proposed visual correspondence · no shared 3D position'
  el('explain').textContent='Compare the sill, adjacent slots and paint boundary. In H03, red and blue material is visible where the field photo shows a gap. The two configurations cannot be treated as identical. P06 marks a search area.'
  views=marks.fields.slice(1).map((k,i)=>[k,...mark[3+i]])
 }else{
  el('count').textContent=fmt(visible.length)+(short?' shown / '+fmt(scene.total):' samples')+' · '+scene.keys.length+' photos'
  const p=selected
  views=p.obs
  el('label').textContent=p.guide||'Sample '+p.id+' · '+(p.key?'feature match':'patch match')
  el('metrics').textContent=countObs(p)+' photos · '+(p.guide?'':p.angle.toFixed(1)+'° spread · ')+p.err.toFixed(2)+' px max error'
  if(!p.guide)el('metrics').textContent+=scene.test.has(p.id)?' · Worst omission '+(scene.test.get(p.id)/100).toFixed(2)+' px':' · No third view'
  const cap=['The hangar display shows how pieces were mounted. Their original relationship in flight is unresolved.','This field model covers the panel containing P06. Use Panel match to compare it with the hangar photographs.','The yard has the weakest depth evidence. Only six retained samples have three views.'][tab]
  el('explain').textContent=p.guide?'Cyan guides connect hand-picked window edges. A check photo did not set the 3D position. Straight segments between readings are approximate.':cap+(short?' In the full model, ':' ')+fmt(scene.three)+' of '+fmt(scene.total)+' samples have 3+ views.'
 }
 el('strip').replaceChildren(...views.map(o=>{
  const k=o[0],b=button('',()=>pickView(k),k===cam),im=get(k).cloneNode()
  im.alt='';const s=document.createElement('span'),name=document.createElement('b'),small=document.createElement('small')
  name.textContent=k
  if(comp)small.textContent='Compare'
  else{
   const uv=project(images[k],selected.p),res=Math.hypot(uv[0]-o[1],uv[1]-o[2])
   small.textContent=(o[4]?'Check ':'')+res.toFixed(2)+' px'
  }
  s.append(name,small);b.append(im,s);return b
 }))
 if(align&&!comp)pose(true)
 el('photoId').value=cam
 const meta=images[cam]
 el('byline').textContent=cam+' · '+meta.credit+' · '+meta.size.join(' × ')
 el('openPhoto').href=meta.url
 if(mode==='full'){el('save').href=pics[cam];el('save').download=cam+'.jpg'}
 el('photoName').textContent=comp?'Comparison':'Source photo'
 el('crop').textContent=detail?'Context':'Detail'
 const q=comp?mark[2+marks.fields.indexOf(cam)]:current().slice(1,3)
 el('pixel').textContent='x '+q[0].toFixed(1)+'   y '+q[1].toFixed(1)+' px'
 el('relative').textContent=comp?'Manual pick':current()[4]?'Check only':'Observed pixel'
 redraw()
}
function redraw(){if(!queue)queue=requestAnimationFrame(draw)}
function prep(c){
 const w=c.clientWidth,h=c.clientHeight,dpr=Math.min(2,devicePixelRatio||1)
 const W=Math.round(w*dpr),H=Math.round(h*dpr)
 if(c.width!==W||c.height!==H){c.width=W;c.height=H}
 const g=c.getContext('2d')
 g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,w,h)
 return {w,h,dpr,W,H,g}
}
function ring(g,x,y){
 g.save();g.beginPath();g.arc(x,y,9,0,2*Math.PI);g.strokeStyle='#0b141d';g.lineWidth=4;g.stroke();g.lineWidth=2;g.strokeStyle=amber;g.stroke()
 for(let j=0;j<4;j++){
  g.beginPath();g.moveTo(x+6,y);g.lineTo(x+14,y);g.stroke()
  g.translate(x,y);g.rotate(Math.PI/2);g.translate(-x,-y)
 }
 g.restore()
}
function drawModel(){
 const {w,h,W,H,dpr,g}=prep(model)
 if(!W||!H)return
 const ca=Math.cos(yaw),sa=Math.sin(yaw),ct=Math.cos(pitch),st=Math.sin(pitch)
 const ax=R[0].map((x,i)=>ca*x+sa*R[2][i])
 const fz=R[0].map((x,i)=>-sa*x+ca*R[2][i])
 const ay=R[1].map((y,i)=>ct*y-st*fz[i]),az=R[1].map((y,i)=>st*y+ct*fz[i])
 const size=.87*Math.min(w/scale[0],h/scale[1])*zoom
 const lens=images[cam],unit=Math.min(w/lens.size[0],h/lens.size[1])
 const pos=p=>{
  if(align){
   const q=project(lens,p.p)
   p.sx=w/2+(q[0]-lens.size[0]/2)*unit
   p.sy=h/2+(q[1]-lens.size[1]/2)*unit
   p.z=dot(lens.M[2],p.p)+lens.M[2][3]
   return
  }
  const x=p.p[0]-centre[0],y=p.p[1]-centre[1],z=p.p[2]-centre[2]
  p.sx=w/2+(ax[0]*x+ax[1]*y+ax[2]*z)*size
  p.sy=h/2+(ay[0]*x+ay[1]*y+ay[2]*z)*size
  p.z=az[0]*x+az[1]*y+az[2]*z
 }
 const img=g.createImageData(W,H),rgba=new Uint32Array(img.data.buffer),zbuf=new Float32Array(W*H).fill(Infinity)
 const radius=clamp(Math.sqrt(w*h/visible.length)*.32,1.28,3.45)*Math.sqrt(zoom)*dpr
 const d=Math.ceil(radius)
 for(const p of visible){
  if(align&&!obs(p,cam)){p.sx=p.sy=Infinity;continue}
  pos(p)
  const x=Math.round(p.sx*dpr),y=Math.round(p.sy*dpr)
  const col=0xff000000|((p.color&255)<<16)|(p.color&65280)|(p.color>>16)
  for(let j=Math.max(0,y-d);j<=Math.min(H-1,y+d);j++)for(let i=Math.max(0,x-d);i<=Math.min(W-1,x+d);i++){
   const n=j*W+i
   if((i-x)**2+(j-y)**2>radius**2||p.z>zbuf[n])continue
   zbuf[n]=p.z;rgba[n]=col
  }
 }
 g.putImageData(img,0,0)
 if(align){
  const im=get(cam),ww=lens.size[0]*unit,hh=lens.size[1]*unit
  if(im.naturalWidth){g.save();g.globalAlpha=.34;g.drawImage(im,(w-ww)/2,(h-hh)/2,ww,hh);g.restore()}
 }
 if(showGuides()){
  for(const points of rims){
   g.beginPath();let prior=false
   for(const p of points){
    if(!p||(align&&!obs(p,cam))){if(p)p.sx=p.sy=Infinity;prior=false;continue}
    pos(p)
    if(prior)g.lineTo(p.sx,p.sy);else g.moveTo(p.sx,p.sy)
    prior=true
   }
   g.strokeStyle='#092229c9';g.lineWidth=3.5;g.stroke();g.strokeStyle=aqua;g.lineWidth=1.45;g.stroke()
  }
  for(const p of guides){if(!isFinite(p.sx))continue;g.fillStyle=aqua;g.beginPath();g.arc(p.sx,p.sy,2.7,0,Math.PI*2);g.fill();g.strokeStyle='#0e3744';g.lineWidth=.8;g.stroke()}
 }
 ring(g,selected.sx,selected.sy)
 frame={ax,ay,size}
}
function drawImage(canvas,id,xy){
 const {w,h,g}=prep(canvas),image=get(id)
 if(!image.naturalWidth)return
 const [iw,ih]=images[id].size
 const s=Math.min(w/iw,h/ih)*(detail?4:1)
 const offset=(a,b,pos)=>a>=b?(a-b)/2:clamp(a/2-pos*s,a-b,0)
 const x=offset(w,iw*s,xy[0]),y=offset(h,ih*s,xy[1])
 g.imageSmoothingEnabled=!detail
 g.drawImage(image,x,y,iw*s,ih*s)
 if(canvas===photo&&!comparing()){
  photoMap={x,y,s}
  if(el('overlay').checked){
   g.fillStyle='#5aede8db'
   for(const p of visible){const t=obs(p,id);if(t)g.fillRect(x+t[1]*s-.9,y+t[2]*s-.9,1.8,1.8)}
  }
 }
 ring(g,x+xy[0]*s,y+xy[1]*s)
}
function draw(){
 queue=0
 if(comparing()){
  const m=marks.points[index]
  drawImage(model,'J012',m[2].map(v=>v*2))
  drawImage(photo,cam,m[2+marks.fields.indexOf(cam)])
 }else{
  drawModel();drawImage(photo,cam,current().slice(1,3))
 }
}
function pick(c,x,y){
 if(comparing())return
 let pick=null,dist=18
 const is3d=c===model
 for(const p of visible){
  let u=p.sx,v=p.sy
  if(!is3d){
   if(!photoMap)continue
   const t=obs(p,cam);if(!t)continue
   u=photoMap.x+photoMap.s*t[1];v=photoMap.y+photoMap.s*t[2]
  }
  const d=Math.hypot(u-x,v-y)
  if(d<dist-.12||(d<dist+.12&&pick&&is3d&&p.z<pick.z)){dist=d;pick=p}
 }
 if(showGuides())for(const p of guides){
  const t=obs(p,cam)
  if(!is3d&&(!t||!photoMap))continue
  const u=is3d?p.sx:photoMap.x+photoMap.s*t[1],v=is3d?p.sy:photoMap.y+photoMap.s*t[2]
  if(Math.hypot(u-x,v-y)<6){pick=p;break}
 }
 if(pick)choosePoint(pick,cam)
}
function rotate(x,y){if(align)reset(images[cam].M.map(t=>t.slice(0,3)));yaw+=x;pitch=clamp(pitch+y,-1.55,1.55);redraw()}
function mag(f){if(align)reset(images[cam].M.map(t=>t.slice(0,3)));zoom=clamp(zoom*f,.42,12);redraw()}
model.onpointerdown=e=>{if(comparing())return;model.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,false]}
model.onpointermove=e=>{
 if(!drag)return
 const dx=e.clientX-drag[0],dy=e.clientY-drag[1]
 if(Math.abs(dx)+Math.abs(dy)<2)return
 if(e.shiftKey&&frame)centre=centre.map((u,i)=>u-(dx*frame.ax[i]+dy*frame.ay[i])/frame.size)
 else rotate(dx*.009,-dy*.009)
 drag=[e.clientX,e.clientY,true];redraw()
}
model.onpointerup=e=>{if(drag&&!drag[2])pick(model,e.offsetX,e.offsetY);drag=null}
model.onlostpointercapture=()=>drag=null
photo.onclick=e=>pick(photo,e.offsetX,e.offsetY)
model.onwheel=e=>{if(!comparing()){e.preventDefault();mag(Math.exp(-e.deltaY*.001))}}
model.onkeydown=e=>{
 if(comparing())return
 const f={ArrowLeft:()=>rotate(-.14,0),ArrowRight:()=>rotate(.14,0),ArrowUp:()=>rotate(0,.14),ArrowDown:()=>rotate(0,-.14),'+':()=>mag(1.25),'=':()=>mag(1.25),'-':()=>mag(.8),Home:()=>reset(),Enter:()=>choosePoint(visible[(visible.indexOf(selected)+1)%visible.length],cam)}[e.key]
 if(f){f();e.preventDefault()}
}
photo.onkeydown=e=>{if(e.key==='Enter')el('crop').click()}
el('home').onclick=()=>reset()
el('angle').onclick=()=>{pose(!align);redraw()}
el('centre').onclick=()=>{if(align)reset(images[cam].M.map(t=>t.slice(0,3)));centre=selected.p.slice();zoom=Math.max(2,zoom);redraw()}
el('plus').onclick=()=>mag(1.3);el('minus').onclick=()=>mag(1/1.3)
el('crop').onclick=()=>{detail=!detail;refresh()}
el('photoId').onchange=e=>pickView(e.target.value)
for(const k of ['stable','multi','seeds','trace'])el(k).onchange=filter
el('overlay').onchange=redraw
for(const [i,label] of ['Cockpit','Roadside panel','Yard fragment','Panel match'].entries())el('tabs').insertBefore(button(label,()=>change(i)),el('count'))
new ResizeObserver(redraw).observe(el('views'))
change(0)
if(!short&&window.parent!==window){
 window.addEventListener('message',e=>{
  if(e.source!==window.parent||!Number.isInteger(e.data?.openNose))return
  change(0)
  const p=cloud.find(p=>p.id===e.data.openNose)
  if(p){choosePoint(p,'D590');el('centre').click()}
 })
 window.parent.postMessage('local-ready','*')
}
