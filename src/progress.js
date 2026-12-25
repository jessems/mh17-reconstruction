const get=id=>document.getElementById(id),canvas=get('scene')
const palette=[gold,aqua,'#d3abff']
const names=['N13 · Aircraft before the crash','J010 · Roadside panel','H03 · Mounted cockpit','J007 · Three openings','64 · Panel on timber supports','J007 · P10 close-up','J014 · P10 at an angle','J008 · Oblique view','J012 · P10 from the front','J015 · P10 from the side','J058 · Rear strip']
const pics=DATA.pics.map(s=>'data:image/webp;base64,'+s)
const skin=unpack(DATA.dense,Uint8Array),samples=[]
for(let i=0;i<skin.length;i+=4)samples.push([skin[i]*.04-2.5,skin[i+1]*.04-1.8,(skin[i+2]-128)*.005,skin[i+3]])
let fitView=false,step=0,variant=0,pan=[0,0],pointer,queued=false,hot=null
function home(){orbit=presets[step].slice();zoom=1;pan=[0,0];queue()}
function queue(){if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;draw()})}}
function tag(c,w,h,p,title,col=gold,dx=0,dy=-25){
 const [x,y]=p
 if(x<0||x>w||y<0||y>h)return
 c.font='600 12px system-ui'
 const l=c.measureText(title).width+16,X=clamp(x+dx,l/2+3,w-l/2-3),Y=clamp(y+dy,40,h-40)
 path(c,[[x,y],[X,Y]],col,1)
 c.fillStyle='#071523ee';c.beginPath();c.roundRect(X-l/2,Y-11,l,22,5);c.fill()
 label(c,title,X,Y+4,col,12,'center')
}
function disk(c,q,size,color){
 c.beginPath();c.arc(q[0],q[1],size,0,2*PI);c.fillStyle=color;c.fill();c.strokeStyle='#0b1722';c.lineWidth=1;c.stroke()
}
function fieldView(c,w,h,d){
 const [a,b]=orbit.map(x=>x*rad)
 function turn([x,y,z]){
  const u=x*cos(a)-z*sin(a),z1=z*cos(a)+x*sin(a)
  return [u,y*cos(b)-z1*sin(b),-(z1*cos(b)+y*sin(b))]
 }
 const vv=panel.map(turn),[ctr,sz]=rect(vv),s=zoom*min((w-22)/sz[0],(h-67)/sz[1])
 const project=q=>[(q[0]-ctr[0])*s+w/2,(q[1]-ctr[1])*s+h/2,q[2]]
 const pix=vv.map(q=>{const [x,y,z]=project(q);return [x*d,y*d,z]})
 if(texture&&!variant)c.drawImage(raster(Math.round(w*d),Math.round(h*d),pix,triangles,null,texture),0,0,w,h)
 else{
  c.beginPath()
  for(const [i,j,k] of triangles){c.moveTo(pix[i][0]/d,pix[i][1]/d);c.lineTo(pix[j][0]/d,pix[j][1]/d);c.lineTo(pix[k][0]/d,pix[k][1]/d)}
  c.strokeStyle='#9ad3d993';c.lineWidth=.52;c.stroke()
 }
 const [pt,span]=rect(DATA.field.flat().map(q=>project(turn(q))))
 const r=max(10,Math.hypot(...span)*.7)
 mark(c,pt,r);tag(c,w,h,pt,'Sill openings',gold,-45,-r-28)
 hot=[...pt,r]
}
function panelView(c,w,h){
 const [a,b]=orbit.map(x=>x*rad),near=step>=5
 const far=step===3&&fitView,target=DATA.targets[variant]||DATA.targets[0],dist=abs(target[2])
 const ctr=far?[...mid(DATA.origin,target.slice(0,2)),0]:near?[.025,.23,.145]:[.67,.57,.05]
 const f=step===3?1:step===5&&variant===1?1:3
 const size=far?min(w/(dist+7),h/(dist*.45+6)):step===3?min(w/15.4,h/6.7):near?min(w/2.48,h/1.95):min(w/7.45,h/5.55)
 const s=size*zoom
 function project([X,Y,Z=0]){
  const x=X-ctr[0],y=Y-ctr[1],z=(Z-ctr[2])*f
  const v=x*sin(a)+y*cos(a)
  return [w/2+s*(x*cos(a)-y*sin(a)),h/2+s*(v*cos(b)-z*sin(b)),v*sin(b)+z*cos(b)]
 }
 function segment(pts,color,width=1,dash=[]){path(c,pts.map(p=>project(p)),color,width,dash)}
 const grid=step===3?8:near?1:3
 if(!near)for(let i=-grid;i<=grid;i++){
  for(const z of [false,true])segment([-grid,grid].map(q=>z?[q,i]:[i,q]),'#9ed9ff16')
 }
 if(step===3){
  DATA.polys.forEach((ring,i)=>{
   segment([...ring,ring[0]],palette[i],1.6)
   c.fillStyle=palette[i]+'2b';c.fill()
  })
  for(const [x,y,deg,k,id] of DATA.lines){
   if(variant===0&&id!=='tips'||variant===1&&!id.startsWith('J'))continue
   const points=(far?(target[2]<0?[-dist-3,3]:[-3,dist+3]):[-9,9]).map(l=>[x+l*cos(deg*rad),y+l*sin(deg*rad)])
   segment(points,palette[k]+(variant===2?'ad':'eb'),variant===2?1.2:1.55)
   disk(c,project([x,y]),3.1,palette[k])
  }
  if(far){
   const p=project(target.slice(0,2)),o=project(DATA.origin)
   mark(c,p,9,white);tag(c,w,h,p,'Fit  '+(target[2]>0?'+':'')+target[2].toFixed(1),white,0,-63)
   tag(c,w,h,o,'Openings',gold,0,56)
   label(c,'Distance along mean axis in mark spacings',w-13,h-12,subtle,11,'right')
  }else DATA.tip.forEach(([p,q],i)=>tag(c,w,h,project([...mid(p,q).slice(0,2),0]),['P10','Lower','P11'][i],palette[i],[-17,5,21][i],[-35,40,-38][i]))
  return
 }
 const side=s*.039
 const pts=samples.map(q=>[...project(q),q[2],q[3]]).filter(([x,y])=>x>-side&&x<w+side&&y>-side&&y<h+side).sort((u,v)=>u[2]-v[2])
 for(const [x,y,depth,z,g] of pts){
  const k=clamp((z+.13)/.38,0,1)
  c.fillStyle=near?'rgb('+[.50*g,.73*g,.80*g].map(Math.round)+')':'rgb('+[64+146*k*k,115+122*k,191-45*k].map(Math.round)+')'
  c.fillRect(x-side*.5,y-side*.5,side,side)
 }
 if(step===4){
  const [p,l,u,v]=DATA.height
  for(const [i,r] of [p,l,u,v].entries()){
   const end=r.slice(0,3),base=[r[0],r[1],variant?r[3]:0]
   segment([base,end],white,2)
   disk(c,project(base),3,white);disk(c,project(end),4,gold)
   const amount=end[2]-base[2]
   tag(c,w,h,project(end),['P10','Lower','P11 top','P11 base'][i]+' '+(amount>=0?'+':'')+amount.toFixed(3),gold,[-35,-28,30,32][i],[-38,35,-39,38][i])
  }
  return
 }
 if(step===6&&variant<2)for(const row of DATA.rim){
  const pts=row[variant+1]
  segment(pts.slice(0,2),'#f2fafb94',1,[3,4])
  segment(pts.slice(1,3),aqua,2.2)
 }
 for(const [q] of DATA.rim)disk(c,project(q),3.7,gold)
 const ends=[DATA.rim[0][0],DATA.rim[14][0]]
 ends.forEach((q,i)=>tag(c,w,h,project(q),'+'+q[2].toFixed(3),gold,i?-52:-57,i?36:-28))
 if(step===6){
  for(const q of DATA.features)disk(c,project(q),4.1,'#ffb0ed')
  tag(c,w,h,project(DATA.features[1]),'Dark spot','#ffb0ed',46,35)
 }
}
const white='#f0faff'
function draw(){
 const w=canvas.clientWidth,h=canvas.clientHeight
 if(!w||!h)return
 const d=min(pointer?1:1.7,window.devicePixelRatio||1.35)
 canvas.width=Math.round(w*d);canvas.height=Math.round(h*d)
 const c=canvas.getContext('2d')
 c.scale(d,d);fill(c,w,h);c.save();c.translate(...pan);hot=null
 if(finding||step===7||step===10){drawLocation(c,w,h,d);c.restore();return}
 if(step===9){rearView(c,w,h);c.restore();return}
 if(step===8){c.restore();return}
 if(step<2){
  mode=step?'nose':'three'
  const project=plane(c,w,h,d,false,variant===0)
  if(!step)hot=[...project(DATA.family[0].centre).slice(0,2),30]
 }else{
  if(step===2)fieldView(c,w,h,d)
  else panelView(c,w,h)
 }
 c.restore()
 if(step>=2){
  const title=['Panel mesh','Projected axes','Surface relief','P10 upper arc','P10 junction'][step-2]
  label(c,title.toUpperCase(),13,23,text,12)
  const right=step===2?'J010':step===3?['3 AXES','9 AXES','18 AXES'][variant]:(step===5&&variant===1?'TRUE SCALE':'HEIGHT ×3')
  label(c,right,w-14,23,subtle,11,'right')
  if(step>2)label(c,'Local coordinates',13,h-12,subtle,11)
 }
}
function btn(title,click){
 const b=document.createElement('button');b.textContent=title;b.onclick=click;return b
}
let stop=0
const nav=route.map((id,i)=>{
 const b=btn(stages[id][0],()=>select(i)),badge=document.createElement('b')
 badge.textContent=String(i+1).padStart(2,'0');b.prepend(badge)
 b.setAttribute('aria-label','Stop '+(i+1)+' · '+stages[id][2])
 b.title=stages[id][2]
 get('steps').append(b);return b
})
function describe(){
 const s=stages[step]
 get('type').textContent=s[1];get('heading').textContent=s[2]
 get('what').textContent=s[3];get('open').textContent=s[4]
 get('cue').textContent=guidance[step][step===3?+fitView:variant]||guidance[step][0]
 if(step===3)get('what').textContent=[
  'Extending the three lines between the tips gives the closest fit about 41 mark spacings toward P10. The lines do not intersect at one point.',
  'Tracing the full rims in three July photos moves the fit to the opposite side, about 25 mark spacings toward P11.',
  'Adding six readings from the mounted panel moves the fit again. The 18 lines need adjustments of up to '+DATA.turn.toFixed(2)+'° to meet.'
 ][variant]
 if(step===4)get('what').textContent+=variant?' P10 stands 0.162 spacing above the nearby sheet.':' P10 stands 0.260 spacing above a flat plane through 13 nearby marks.'
 if(step===8)comparePhotos()
 if(step===9)rearPhotoGuide('pinSmall')
 get('hint').textContent=s[8]
 Array.from(get('options').children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===variant)))
 if(step===3){
  const b=get('options').lastElementChild
  b.setAttribute('aria-pressed',String(fitView));b.textContent=fitView?'Hide fit':'Show fit'
 }
}
function choose(v){
 variant=v
 if(step===0){orbit=[[-35,24],[0,0],[0,90]][v].slice();pan=[0,0];zoom=1}
 if(step===7||step===10){
  distance=step===7?[200,150,100,0][v]:v*100
  orbit=distance===0?[-30,17]:[-23,12];pan=[0,0]
 }
 describe();queue()
}
function layout(locator){
 const paired=!locator&&step===8
 get('finder').setAttribute('data-active',String(locator))
 get('findSlot').append(get('finder'))
 get('compare').hidden=!paired;get('stage').hidden=paired;get('tools').hidden=paired
 get('resume').hidden=!locator;get('cue').hidden=locator
 get('steps').hidden=locator
 get('latest').hidden=locator||step===10
 get('position').textContent=locator?'Opening finder':'Stop '+(stop+1)+' of '+route.length
}
function select(i){
 if(i!==stop||finding)window.scrollTo?.(0,0)
 leaveLocator()
 stop=i;step=route[i];fitView=false;variant=initial[step];home();layout(false)
 const s=stages[step],pic=s[6][0]
 nav.forEach((b,n)=>{
  b.setAttribute('aria-pressed',String(i===n))
  b.setAttribute('data-earlier',String(n<i))
 })
 get('options').replaceChildren(...s[5].map((title,n)=>btn(title,()=>choose(n))))
 if(step===3)get('options').append(btn('Show fit',()=>{fitView=!fitView;home();describe()}))
 if(step===7||step===10){hole=0;mini=null;get('compareFit').checked=false}
 get('caption').textContent=names[pic]
 get('thumb').src=pics[pic];get('thumb').alt=names[pic]
 get('prev').disabled=i===0;get('count').textContent=(i+1)+' / '+route.length
 get('next').textContent=i===route.length-1?'Restart tour ↺':i===0?'Visit the cockpit →':stages[route[i+1]][0]+' →'
 get('status').textContent=i===0?'Follow the photographs from the whole aircraft to a single opening in the cockpit.':''
 get('status').hidden=i!==0
 choose(variant)
}
get('prev').onclick=()=>select(max(0,stop-1))
get('next').onclick=()=>select((stop+1)%route.length)
get('latest').onclick=()=>select(route.length-1)
get('resume').onclick=()=>{const v=variant,f=fitView;select(stop);fitView=f;choose(v)}
get('reset').onclick=()=>finding?setDistance(100,true):select(stop)
window.addEventListener('keydown',e=>{
 if(get('lightbox').open||e.target===canvas||e.target===get('range')||e.altKey||e.metaKey||e.ctrlKey)return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
  e.preventDefault()
  get(e.key==='ArrowRight'?'next':'prev').onclick()
 }
})
function magnify(q){if(finding){setDistance(distance+Math.log(q)*45);return}if(step===7||step===10){distance=clamp(distance+Math.log(q)*45,0,200);Array.from(get("options").children).forEach(b=>b.setAttribute("aria-pressed","false"));queue();return}zoom=clamp(zoom*q,.55,5);queue()}
get('in').onclick=()=>magnify(1.23)
get('out').onclick=()=>magnify(1/1.23)
function spin(x,y){
 orbit=[orbit[0]+x,clamp(orbit[1]+y,-89,89)]
 queue()
}
canvas.onpointerdown=e=>{
 canvas.setPointerCapture(e.pointerId)
 pointer={x:e.clientX,y:e.clientY,d:0,shift:e.shiftKey}
}
canvas.onpointermove=e=>{
 if(!pointer)return
 const dx=e.clientX-pointer.x,dy=e.clientY-pointer.y
 pointer.d+=Math.hypot(dx,dy);pointer.x=e.clientX;pointer.y=e.clientY
 if(pointer.shift&&!finding&&step!==7&&step!==10){pan=add(pan,[dx,dy]);queue()}
 else spin(dx*.45,-dy*.4)
}
canvas.onpointerup=e=>{
 if((finding||step===7||step===10)&&pointer&&pointer.d<5)hitLocation(e.offsetX,e.offsetY)
 else if(pointer&&pointer.d<5&&hot&&Math.hypot(e.offsetX-hot[0]-pan[0],e.offsetY-hot[1]-pan[1])<max(hot[2],30))select(stop+1)
 pointer=null;queue()
}
canvas.onlostpointercapture=()=>{pointer=null;queue()}
canvas.onkeydown=e=>{
 const move={ArrowLeft:[-6,0],ArrowRight:[6,0],ArrowUp:[0,6],ArrowDown:[0,-6]}[e.key]
 if(move){e.preventDefault();spin(...move)}
 else if(e.key==='+'||e.key==='=')magnify(1.2)
 else if(e.key==='-')magnify(1/1.2)
 else if(e.key==='Home')get('reset').onclick()
}
canvas.addEventListener('wheel',e=>{if(e.ctrlKey||e.metaKey)return;e.preventDefault();magnify(Math.exp(-clamp(e.deltaY,-90,90)*.002))},{passive:false})
function source(id){
 shownPhoto=id;paintPhoto()
 get('large').src=pics[id];get('large').alt=get('subject').textContent=names[id]
 get('credit').textContent=['Masakatsu Ukon · Resized and re-encoded · ','Jeroen Akkermans · July 2014','Bloomberg · Side view of the display','Jeroen Akkermans · July 2014','Timber-jig photograph · NLR image 64, cropped'][id]||'Jeroen Akkermans · July 2014'
 if(id===0)for(const [k,u] of [['Source',DATA.n13],['CC BY-SA 2.0','https://creativecommons.org/licenses/by-sa/2.0/']]){
  const link=document.createElement('a');link.href=u;link.textContent=k;link.target='_blank';link.rel='noopener';get('credit').append(link,' ')
 }
 get('photos').replaceChildren(...(finding?imageList():stages[step][6]).map(p=>{
  const node=btn(p===5?'J007 detail':names[p].split(' · ')[0],()=>source(p))
  node.setAttribute('aria-pressed',String(p===id));return node
 }))
}
get('photo').onclick=()=>{if(!finding)markPhoto=true;source(finding?imageList()[0]:stages[step][6][0]);get('lightbox').showModal()}
get('close').onclick=()=>get('lightbox').close()
if(window.parent!==window){
 window.addEventListener('message',e=>{
  if(e.source===window.parent&&e.data==='progress-embedded')get('inspect').hidden=get('nineStudy').hidden=get('convergenceStudy').hidden=false
 })
 get('convergenceStudy').onclick=()=>window.parent.postMessage({study:'convergence'},'*')
 get('nineStudy').onclick=()=>window.parent.postMessage({study:'nine',opening:finding?hole:2},'*')
 get('inspect').onclick=()=>window.parent.postMessage({study:finding?(['p10','skinmap','p11'][hole]||'repeat'):stages[step][7]},'*')
 window.parent.postMessage('progress-ready','*')
}
const im=new Image()
im.onload=()=>{setup([null,im]);queue()}
im.src=pics[1]
new ResizeObserver(queue).observe(get('stage'))
