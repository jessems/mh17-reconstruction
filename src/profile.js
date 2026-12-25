const $=k=>document.getElementById(k),E=Object.entries,C=$('scene'),ctx=C.getContext('2d')
const {min,max,cos,sin,round,floor,ceil}=Math
const add=(a,b,t=1)=>a.map((v,i)=>v+t*b[i]),sub=(a,b)=>add(a,b,-1),len=a=>Math.hypot(...a),unit=a=>a.map(v=>v/len(a)),dot=(a,b)=>a.slice(0,3).reduce((s,v,i)=>s+v*b[i],0)
const deg=v=>v.toFixed(1)+'°',put=(k,v)=>$(k).textContent=v
async function boot(){
 const bytes=Uint8Array.from(atob(encoded),x=>x.charCodeAt(0))
 const {ids,views,x,obs,results,poses,scale,mesh,photos}=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
 await Promise.all(E(pics).map(async([k,p])=>{
  const im=new Image();im.src=p.src;await im.decode()
  const t=document.createElement('canvas');t.width=p.w=im.width;t.height=p.h=im.height
  const g=t.getContext('2d');g.drawImage(im,0,0);p.px=g.getImageData(0,0,t.width,t.height).data
 }))
 const avg=a=>a.avg??a.test.flat().reduce((s,v)=>s+v,0)/51,pct=a=>(100*a).toFixed(1)+'%'
 const labels={'9N314M':'9N314M set','9N314':'9N314 set','3 boxes':'3 boxes','3 disks':'3 disks',Square8:'8 mm square',Filler6:'6 mm filler',Box13:'13 mm block',Bow13:'Bow-tie',Bow35:'Bow-tie 35%',Bow75:'Bow-tie 75%',Mix35:'Set · 35% waist',Mix75:'Set · 75% waist','20mm':'20 mm · M61','23mm':'23 mm · GSh-23','25mm':'25 mm · AV-8B','27mm':'27 mm · BK27','30mm':'30 mm · GSh / ADEN',Circle:'All round calibres',Capsule:'Rounded slot',Taper:'Trapezoid',disk6:'Small disk',disk8:'Medium disk',disk13:'Large disk'}
 const name=k=>labels[k]||k
 let mode='front',family='9N314M',method='point',sel=ids.indexOf('P10'),view=0,drag,hits=[],yaw=.23,pitch=.17,zoom=1,close=false
 const fit=()=>results[mode][family][method]
 const matrix=v=>poses[mode==='shape'?'front':mode].map(r=>dot(r,v)+r[3])
 function paint(){
  if(!mesh)return
  const r=min(2,window.devicePixelRatio||1),w=round(C.clientWidth*r),h=round(C.clientHeight*r)
  if(!w||!h)return
  C.width=w;C.height=h
  const {p,d}=fit()
  const proj=a=>[dot(a,[-sin(yaw),-cos(yaw),0]),dot(a,[-cos(yaw)*sin(pitch),sin(yaw)*sin(pitch),-cos(pitch)]),dot(a,[-cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)])]
  const bounds=E(mesh).flatMap(([k,m])=>m.vertices.map(v=>proj(k==='July panel'?matrix(v):v)))
  if(!close&&p)bounds.push(proj(p))
  const xs=bounds.map(t=>t[0]),ys=bounds.map(t=>t[1])
  const sc=zoom*(min((w-70*r)/(max(...xs)-min(...xs)),(h-75*r)/(max(...ys)-min(...ys))))
  const [cx,cy]=[(max(...xs)+min(...xs))/2,(max(...ys)+min(...ys))/2]
  function xy(a){const [u,v,z]=proj(a);return [w/2+(u-cx)*sc,h/2+(v-cy)*sc,z]}
  drawSurfaces({ctx,w,h,mesh,xy,matrix,active:()=>true})
  function line([x,y],[u,v],color,t=1){
   ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.lineWidth=t*r;ctx.strokeStyle=color;ctx.stroke()
  }
  function mark([x,y],size,col,border,t=1){
   ctx.beginPath();ctx.arc(x,y,size*r,0,Math.PI*2);ctx.fillStyle=col;ctx.fill();ctx.strokeStyle=border;ctx.lineWidth=t*r;ctx.stroke()
  }
  function label([x,y],str,c){
   ctx.font='600 '+12*r+'px system-ui,sans-serif'
   const l=ctx.measureText(str).width+12*r,u=max(3*r,min(w-l-3*r,x+9*r)),v=max(3*r,min(h-23*r,y-25*r))
   ctx.fillStyle='#07111ede';ctx.fillRect(u,v,l,20*r);ctx.fillStyle=c;ctx.fillText(str,u+6*r,v+14*r)
  }
  hits=x.map(v=>xy(matrix(v)))
  for(const [i,v] of x.entries()){
   const q=matrix(v),ink=i===sel?'#fff9d9':'#ffc16688'
   if(p)line(hits[i],xy(p),ink,i===sel?2:1)
   else line(xy(add(q,d,-1.7)),xy(add(q,d,1.7)),ink,i===sel?2:1)
  }
  hits.forEach((q,i)=>mark(q,i===sel?6:3.8,i===sel?'white':'#5bdfd1','#111f2b',1.3))
  if(p){
   const target=xy(p)
   mark(target,12,'#f5b74b22','#f5b74b77');mark(target,5,'#ffca60','#382810')
   if(target[0]>0&&target[0]<w&&target[1]>0&&target[1]<h)label(target,'Trial point','#ffca60')
  }
  const q=hits[sel]
  if(q[0]>0&&q[0]<w&&q[1]>0&&q[1]<h)label(q,ids[sel],'white')
  label([3*r,32*r],p?'All views · finite fit':'All views · parallel','#b1c9db')
  const bar=10**floor(Math.log10(w*.15/sc)),m=[5,2,1].find(z=>z*bar*sc<w*.18)*bar
  line([15*r,h-14*r],[15*r+m*sc,h-14*r],'#eef3fa',2)
  ctx.fillStyle='#e3edf5';ctx.fillText((m<1?round(m*100)+' cm':m+' m')+' nominal',15*r,h-21*r)
 }
 function detail(){
  const k=ids[sel],t=fit(),s=t.sites[sel],o=s.setting,[v,img,rim]=photos[k][view]
  const poly=obs[sel][view],area=Math.abs(poly.reduce((sum,[x,y],i)=>sum+x*poly[(i+1)%poly.length][1]-y*poly[(i+1)%poly.length][0],0))/2
  const a=mode==='shape'?1/Math.sqrt(area):scale[mode],q=poly.map(p=>p.map(z=>a*z))
  const size=max(...[...s.poly,...q].flat().map(Math.abs))
  const pts=arr=>arr.map(p=>p.map(z=>z/size)).join(' ')
  $('photo').innerHTML='<image width="288" height="288" href="data:image/webp;base64,'+img+'"/><polygon points="'+rim.join(' ')+'" fill="none" stroke="#ffde77" stroke-width="2.5"/>'
  $('cut').innerHTML='<path stroke="var(--line)" stroke-width=".008" d="M-1.1 0H1.1 M0 -1.1V1.1"/><polygon points="'+pts(q)+'" stroke="var(--alt)" stroke-width=".026" fill="var(--alt)" fill-opacity=".15"/><polygon points="'+pts(s.poly)+'" fill="none" stroke="var(--point)" stroke-width=".026" stroke-dasharray=".067 .032"/>'
  put('match',k+' · '+name(o.type)+' · '+pct(s.iou[view])+' overlap')
  put('setting',(o.tilt!=null?'Tilt '+o.tilt+'° · roll '+o.roll+'°. ':o.ratio?'Profile ratio '+o.ratio.toFixed(2)+' to 1. ':'')+(mode==='shape'?'Equal areas. Calibres are indistinguishable.':'Observed area '+round(area*a*a)+' mm² at this scale. Centres aligned.'))
  put('info','When '+v+' is left out, the refitted model scores '+pct(t.test[sel][view])+' at this site. '+(o.waist?'The bow-tie waist is assumed at '+round(o.waist*100)+'% of the end width.':''))
  $('site').value=k;paint()
 }
 const menu=['9N314M','9N314','3 boxes','3 disks','20mm','23mm','25mm','27mm','30mm','Circle','Ellipse','Capsule','Square8','Filler6','Bow13','Box13']
 function refresh(){
  const table=results[mode],keys=Array.from(new Set([...menu,...Object.keys(table)])).filter(k=>table[k])
  if(!(family in table))family=mode==='shape'?'Circle':'9N314M'
  $('family').replaceChildren();$('chart').replaceChildren()
  for(const k of keys){
   $('family').append(new Option(name(k),k))
   const row=document.createElement('button'),t=table[k],scores=[avg(t.point),avg(t.parallel)]
   row.className='row';row.setAttribute('aria-pressed',String(k===family))
   row.innerHTML='<b>'+name(k)+'</b><div>'+scores.map((v,i)=>'<i style="background:var(--'+(i?'alt':'point')+');width:'+pct(v)+'"></i>').join('')+'</div>'+scores.map(v=>'<span>'+pct(v)+'</span>').join('')
   row.onclick=()=>{family=k;refresh()};$('chart').append(row)
  }
  $('family').value=family
  const t=fit()
  put('where',t.p?'All-view fit · '+t.range.toFixed(2)+' m from the group centre. Aft, right, up = ('+t.p.map(a=>a.toFixed(2)).join(', ')+') m. Trial coordinates only.':'The parallel model fits one direction across all marks. It has no finite origin.')
  detail()
 }
 for(const k of ids)$('site').append(new Option(k,k))
 $('mode').onchange=e=>{mode=e.target.value;refresh()}
 $('family').onchange=e=>{family=e.target.value;refresh()}
 $('method').onchange=e=>{method=e.target.value;refresh()}
 $('site').onchange=e=>{sel=ids.indexOf(e.target.value);detail()}
 $('view').onchange=e=>{view=views.indexOf(e.target.value);detail()}
 $('photo').onclick=()=>$('photo').classList.toggle('hide')
 $('reset').onclick=()=>{yaw=.23;pitch=.17;zoom=1;close=false;paint()}
 $('zoom').onclick=()=>{zoom=1;close=true;paint()}
 C.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,pitch];C.setPointerCapture(e.pointerId)}
 C.onpointermove=e=>{if(!drag)return;yaw=drag[2]+(e.clientX-drag[0])*.009;pitch=max(-1.55,min(1.55,drag[3]+(e.clientY-drag[1])*.009));paint()}
 C.onpointercancel=()=>drag=null
 C.onpointerup=e=>{
  if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){
   const ds=hits.map(q=>Math.hypot(q[0]*C.clientWidth/C.width-e.offsetX,q[1]*C.clientHeight/C.height-e.offsetY))
   if(min(...ds)<14){sel=ds.indexOf(min(...ds));detail()}
  }
  drag=null
 }
 C.onwheel=e=>{e.preventDefault();zoom=min(40,max(.45,zoom*Math.exp(-e.deltaY*.0015)));paint()}
 refresh();new ResizeObserver(paint).observe(C)
}
boot().catch(e=>{put('where',e.message);console.error(e)})
