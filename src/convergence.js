const get=id=>document.getElementById(id),canvas=get('plane')
const colors=['#ffcb60','#65ffda','#ce9aff','#ff859c','#7cbcff','#aff391','#fca36d','#75f1ff','#f1a0f8','#ffe693','#ff927e','#ffb3ca','#7bdacc','#8aafff','#c4e586','#fe9fef','#daa3ff']
const names=['Aircraft','Cockpit','Panel','Edge on','Fit point'],photos=['J007','J012','J015']
const holes=DATA.openings,chosen=holes.map(()=>true)
const focus=[2.93,-1.75,.15],white='#f8ffff'
let camera=1,fit,drag,queued=false,hover=-1,hits=[],mini,smallBox
function button(name,act){
 const b=document.createElement('button');b.textContent=name;b.onclick=act;return b
}
const views=names.map((name,i)=>button(name,()=>view(i)))
get('views').append(...views)
const buttons=holes.map((r,i)=>{
 const b=button(r.id,()=>{
  if(chosen[i]&&chosen.filter(Boolean).length===1)chosen.fill(true)
  else chosen[i]=!chosen[i]
  hover=-1;calculate()
 })
 const dot=document.createElement('i');dot.style.setProperty('--swatch',colors[i]);b.prepend(dot)
 b.onmouseenter=()=>{if(chosen[i]){hover=i;queue()}}
 b.onmouseleave=()=>{hover=-1;queue()}
 b.title='Toggle '+r.id
 return b
})
const all=button(DATA.extra?'All 17':'All nine',()=>{chosen.fill(true);hover=-1;calculate()})
get('groups').append(all,...buttons)
if(DATA.extra){
 for(const [label,test] of [['Original 9',(_,i)=>i<9],['Original + 3 repeatable',(r,i)=>i<9||r.stable],['Omit red pair',r=>!['E05','E06'].includes(r.id)],['Omit E01',r=>r.id!=='E01']]){
  get('presets').append(button(label,()=>{holes.forEach((r,i)=>chosen[i]=test(r,i));hover=-1;calculate()}))
 }
 get('others').onchange=queue
}
function view(i){
 camera=i;zoom=1
 orbit=[[-33,22],[-27,13],[-21,13],[-111,7],[-21,13]][i].slice()
 views.forEach((b,k)=>b.setAttribute('aria-pressed',String(k===i)))
 queue()
}
function calculate(){
 const sample=get('sample').value, tilt=+get('tilt').value,free=get('free').checked
 const rows=holes.flatMap(({p,n,vectors},index)=>chosen[index]?vectors.flatMap((a,view)=>{
  if(!(sample==='all'?view<3:sample==='means'?view===3:photos[view]===sample))return []
  return [{index,view,a,p,n}]
 }):[])
 fit=closest(rows,tilt,free)
 const current=chosen.filter(Boolean).length
 buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(chosen[i])))
 all.setAttribute('aria-pressed',String(current===holes.length))
 get('degrees').textContent=free?'Fit':tilt+'°'
 get('tilt').disabled=!!free
 const ready=!!fit.point
 get('rms').textContent=ready?cm(fit.rms):'—'
 get('worst').textContent=ready?cm(fit.worst):'—'
 get('point').textContent='—'
 get('summary').textContent='Select more openings to determine a unique point. '+(free?'Showing the measured axes until a fit is available.':'')
 get('location').textContent=''
 if(ready){
  const [x,y,z]=fit.point
  const nearest=holes.map((r,i)=>[Math.hypot(...sub(r.p,fit.point)),i]).filter(([,i])=>chosen[i]).sort((a,b)=>a[0]-b[0])[0]
  get('point').textContent=holes[nearest[1]].id
  get('summary').textContent='The closest point is '+cm(nearest[0])+' from the '+holes[nearest[1]].id+' centre. '+(fit.worst>.0001?'The lines miss one another. ':'')+(free?'Each tilt was chosen to reduce the gaps.':tilt?'All lines use an assumed tilt.':'The lines follow the measured surface directions.')+' The cross does not establish an origin.'
  get('location').textContent='Trial coordinates in metres · '+x.toFixed(2)+' aft of nose · '+abs(y).toFixed(2)+(y<0?' left':' right')+' · '+abs(z).toFixed(2)+(z<0?' below':' above')+' reference level'
 }
 get('distances').replaceChildren(...holes.flatMap((h,i)=>{
  if(!chosen[i])return []
  const tr=document.createElement('tr')
  for(const val of [h.id,...[0,1,2,3].map(j=>fit.lines.find(l=>l.index===i&&l.view===j)?.miss)]){
   const td=document.createElement('td');td.textContent=val==null?'—':typeof val==='number'?cm(val):val;tr.append(td)
  }
  return [tr]
 }))
 queue()
}
function cm(x){return (100*x).toFixed(1)+' cm'}
function queue(){if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;draw()})}}
function circle(c,p,r,col){
 c.beginPath();c.arc(p[0],p[1],r,0,PI*2);c.fillStyle=col;c.fill();c.lineWidth=1.4;c.strokeStyle='#021222';c.stroke()
}
function inset(){
 const tile=paper(400,212),ctx=tile.getContext('2d'),before=orbit
 orbit=[-33,22]
 const m=plane(ctx,400,212,1,false,true,{target:focus,wide:1,scale:span=>min(356/span[0],172/span[1])})
 orbit=before
 mark(ctx,m.project(focus),13,gold)
 return tile
}
function draw(){
 const w=canvas.clientWidth,h=canvas.clientHeight
 if(!w||!h||!fit)return
 const d=min(drag?1:1.8,window.devicePixelRatio||1)
 canvas.width=Math.round(w*d);canvas.height=Math.round(h*d)
 const c=canvas.getContext('2d');c.scale(d,d)
 const target=camera===4&&fit.point?fit.point:focus
 const wide=camera===0,detail=camera>=2
 const loc={target,wide:wide?1/zoom:0,hideGuides:detail,scale(span){
  if(wide)return zoom*min((w-100)/span[0],(h-96)/span[1])
  const field=[[1,1],[6.7,3.8],DATA.extra?[1.93,1.24]:[.93,.68],DATA.extra?[1.6,1.25]:[1.1,.77],[.54,.46]][camera]
  return zoom*min((w-36)/field[0],(h-83)/field[1])
 }}
 const {scale,project}=plane(c,w,h,d,false,true,loc)
 const point=fit.point&&project(fit.point),see=get('hiddenLines').checked
 const inside=([x,y])=>x>=0&&x<w&&y>33&&y<h-31
 const len=max(6,fit.point?Math.hypot(...sub(fit.point,focus))+1:0)
 c.save();c.beginPath();c.rect(0,32,w,h-62);c.clip()
 c.fillStyle=detail?'#061b32a6':wide?'#00132b12':'#00193066';c.fillRect(0,0,w,h)
 const parts=[]
 for(const l of fit.lines){
  const p=project(l.p),diff=sub(project(add(l.p,l.v)),p)
  let lo=-len,hi=len
  for(const [j,limit] of [[0,w-1],[1,h-1]]){
   if(abs(diff[j])<1e-9){if(p[j]<0||p[j]>limit)hi=lo-1;continue}
   const a=-p[j]/diff[j],b=(limit-p[j])/diff[j]
   lo=max(lo,min(a,b));hi=min(hi,max(a,b))
  }
  if(hi<lo)continue
  const n=clamp(ceil(Math.hypot(diff[0],diff[1])*(hi-lo)*d),2,4000)
  let start=null,visible=false
  for(let j=0;j<=n;j++){
   const q=add(p,mul(diff,lo+(hi-lo)*j/n)),front=project.visible(q)
   if(start&&(front!==visible||j===n))parts.push({p:[start,q],i:l.index,visible})
   if(!start||front!==visible){visible=front;start=q}
  }
 }
 parts.sort((a,b)=>(a.i===hover?2:+a.visible)-(b.i===hover?2:+b.visible))
 for(const {p,i,visible} of parts){
  if(!visible&&!see)continue
  const on=hover<0||hover===i
  const width=(hover===i?2.2:detail?1.35:1.05)
  const dash=visible?[]:[4,4]
  c.globalAlpha=(on?1:.13)*(visible?.95:.64)
  path(c,p,'#07182890',width+1.7,dash);path(c,p,colors[i],width,dash)
 }
 c.globalAlpha=1
 if(get('gaps').checked&&point)for(const l of fit.lines){
  if(hover>=0&&l.index!==hover)continue
  const end=project(l.foot)
  path(c,[point,end],ink,2.2);path(c,[point,end],white,1.1,[2,3]);circle(c,end,2,white)
 }
 hits=[]
 const used=[]
 function tag(p,name,color,i){
  if(!inside(p))return
  const [x,y]=p
  c.font='600 11px system-ui'
  const width=c.measureText(name).width+12
  let X,Y
  for(const [dx,dy] of (i<0?[[62,-41],[53,37],[-52,31]]:[]).concat([[0,-29],[0,28],[39,-18],[-40,14],[29,40],[-24,-44],[40,4],[-39,-6]])){
   X=clamp(x+dx,width/2+3,w-width/2-3);Y=clamp(y+dy,46,h-46)
   if(!used.some(([a,b,r])=>abs(X-a)<(width+r)/2+2&&abs(Y-b)<23)&&!holes.some(q=>{const [u,v]=project(q.p);return abs(X-u)<width/2+6&&abs(Y-v)<13}))break
  }
  used.push([X,Y,width])
  path(c,[p,[X,Y]],ink,2.2);path(c,[p,[X,Y]],color,1)
  c.fillStyle='#041421f5';c.beginPath();c.roundRect(X-width/2,Y-10,width,20,4);c.fill()
  label(c,name,X,Y+4,color,11,'center')
  if(i>=0)hits.push([X,Y,i])
 }
 if(point&&(see||project.visible(point)))tag(point,wide?'Trace group':'Closest',white,-1)
 if(DATA.extra&&get('others').checked&&!wide){
  for(const q of DATA.extra){
   const p=project(q.p)
   if(!inside(p)||!see&&!project.visible(p))continue
   c.strokeStyle=ink;c.lineWidth=4;c.strokeRect(p[0]-3,p[1]-3,6,6)
   c.strokeStyle=white;c.lineWidth=1.5;c.strokeRect(p[0]-3,p[1]-3,6,6)
   if(camera===2&&scale>530&&hover<0)tag(p,q.id,white,-2)
  }
 }
 for(const [i,r] of holes.entries()){
  if(!chosen[i])continue
  const p=project(r.p)
  if(!inside(p)||!see&&!project.visible(p))continue
  if(scale>370){
   const ring=r.ring.map(project);path(c,[...ring,ring[0]],ink,3);c.fillStyle='#091523c0';c.fill()
   path(c,[...ring,ring[0]],colors[i],1.3)
  }
  circle(c,p,i===hover?5:wide?1.8:3.2,colors[i]);hits.push([p[0],p[1],i])
  if((camera===2&&scale>290&&hover<0)||i===hover)tag(p,r.id,colors[i],i)
 }
 if(point&&inside(point)&&(see||project.visible(point)))mark(c,point,10,white)
 c.restore()
 c.fillStyle='#071825ec';c.fillRect(0,0,w,32);c.fillRect(0,h-30,w,30)
 label(c,fit.lines.length+' TRACES   /   '+names[camera].toUpperCase(),12,21,white,11)
 if(w>405)label(c,'TRIAL PLACEMENT',w-12,21,subtle,11,'right')
 const bar=[10,5,2,1,.5,.2,.1,.05,.02,.01,.005].find(v=>scale*v<w*.20)||.005
 path(c,[[12,h-17],[12,h-11],[12+bar*scale,h-11],[12+bar*scale,h-17]],subtle,1.5)
 label(c,bar<1?Math.round(bar*100)+' cm':bar+' m',19+bar*scale,h-10,subtle,11)
 label(c,detail?'Window guides hidden':'Reference aircraft',w-12,h-10,subtle,11,'right')
 smallBox=null
 if(!wide&&camera!==3){
  mini??=inset()
  const W=min(w*.245,180),H=W*212/400
  smallBox=[10,h-H-40,W,H]
  c.drawImage(mini,...smallBox);c.strokeStyle='#8ea5b7';c.lineWidth=1;c.strokeRect(...smallBox)
 }
 get('legend').textContent=(hover>=0?holes[hover].id+' highlighted · ':'')+(wide?'Select the group to zoom in':camera===1?'Select Panel to separate the openings · Drag to rotate':'Drag to rotate · Select a hole to highlight it')+(see?' · Dashes show lines behind the skin':' · Hidden sections omitted')+(get('gaps').checked?' · White dots mark nearest points':'')
}
function change(q){zoom=clamp(zoom*q,.45,6);queue()}
get('in').onclick=()=>change(1.28)
get('out').onclick=()=>change(.78)
get('reset').onclick=()=>{chosen.fill(true);get('sample').value='all';get('tilt').value=0;get('hiddenLines').checked=true;get('gaps').checked=get('free').checked=false;hover=-1;view(1);calculate()}
get('sample').onchange=get('free').onchange=get('tilt').oninput=calculate
get('flat').onclick=()=>{get('tilt').value=0;get('free').checked=false;calculate()}
get('hiddenLines').onchange=get('gaps').onchange=queue
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,...orbit]}
canvas.onpointermove=e=>{
 if(!drag)return
 orbit=[drag[2]+.46*(e.clientX-drag[0]),clamp(drag[3]-.44*(e.clientY-drag[1]),-89,89)]
 queue()
}
canvas.onpointerup=e=>{
 if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){
  const x=e.offsetX,y=e.offsetY
  if(smallBox&&x>smallBox[0]&&y>smallBox[1]&&x<=smallBox[0]+smallBox[2]&&y<=smallBox[1]+smallBox[3])view(0)
  else{
   const near=hits.map(([a,b,i])=>[Math.hypot(x-a,y-b),i]).sort((a,b)=>a[0]-b[0])[0]
   hover=near&&near[0]<20&&near[1]!==hover?near[1]:-1
   if(camera===0&&near&&near[0]<22)view(1)
  }
 }
 drag=null;queue()
}
canvas.onlostpointercapture=()=>{drag=null;queue()}
canvas.onkeydown=e=>{
 const a={ArrowLeft:[-5,0],ArrowRight:[5,0],ArrowUp:[0,5],ArrowDown:[0,-5]}[e.key]
 if(a){e.preventDefault();orbit=add(orbit,a);orbit[1]=clamp(orbit[1],-89,89);queue()}
 else if(e.key==='+'||e.key==='=')change(1.25)
 else if(e.key==='-')change(.8)
}
canvas.addEventListener('wheel',e=>{if(e.metaKey||e.ctrlKey)return;e.preventDefault();change(Math.exp(-clamp(e.deltaY,-95,95)*.002))},{passive:false})
new ResizeObserver(queue).observe(get('stage'))
view(DATA.extra?2:1);calculate()
