const $=k=>document.getElementById(k),C=$('scene'),ctx=C.getContext('2d'),E=Object.entries
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],sub=(a,b)=>a.map((x,i)=>x-b[i]),add=(a,b,t=1)=>a.map((x,i)=>x+t*b[i]),len=a=>Math.hypot(...a),unit=a=>a.map(v=>v/len(a)),txt=(k,v)=>$(k).textContent=v
const {min,max,cos,sin,round,floor,ceil}=Math
async function boot(){
 const data=Uint8Array.from(atob(encoded),x=>x.charCodeAt(0))
 const {features:F,mesh,poses,fits,profile,compact}=await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
 await Promise.all(E(pics).map(async([k,p])=>{
  const im=new Image();im.src=p.src;await im.decode()
  const t=document.createElement('canvas');t.width=im.width;t.height=im.height
  const g=t.getContext('2d');g.drawImage(im,0,0);p.im=im;p.w=t.width;p.h=t.height
  if(['J010','D590','D609','H16'].includes(k))p.px=g.getImageData(0,0,t.width,t.height).data
 }))
 const group=n=>n==='Roof'||n==='July panel'?n:n.includes('sill')?'Sills':/plate|cover/i.test(n)?'Plate':'Windows'
 let yaw=-.35,pitch=.19,zoom=1,selected='open',center=[2,0,.33],size=4.6,section='All',mode='front',hits=[],drag=null
 const hidden=new Set()
 const july=k=>F[k].part==='July panel',matrix=(x,d=false)=>poses[mode].map(r=>dot(r,x)+(d?0:r[3]))
 const pos=k=>july(k)?matrix(F[k].x):F[k].x,active=k=>section==='All'||group(k)===section
 const shown=()=>E(F).filter(([k,r])=>active(r.part))
 const colors=['#8bccff','#ffa05a','#c2a1ff','#64ddbc','#76b5ff','#f3bb6e','#add767','#bd8dfc','#f1cd7a','#65bfcf','#bbbbef','#e97864']
 function recenter(){
  let lo=[10,10,10],hi=[-10,-10,-10]
  for(const [name,r] of E(mesh))if(active(name))for(const v of r.vertices){
   const p=name==='July panel'?matrix(v):v
   for(let i=0;i<3;i++){lo[i]=min(lo[i],p[i]);hi[i]=max(hi[i],p[i])}
  }
  center=add(lo,sub(hi,lo),.5);size=max(...sub(hi,lo))*(section==="Roof"?1.47:1.22);zoom=1
  if(section==='All'){center=[2,0,.33];size=4.6}
 }
 function paint(){
  const ratio=min(window.devicePixelRatio||1,2),w=round(C.clientWidth*ratio),h=round(C.clientHeight*ratio)
  if(!w||!h)return
  if(C.width!==w||C.height!==h){C.width=w;C.height=h}
  const sc=min(w,h)*zoom/size,rx=[-sin(yaw),-cos(yaw),0],ry=[-cos(yaw)*sin(pitch),sin(yaw)*sin(pitch),-cos(pitch)],eye=[-cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)]
  function xy(a){let b=sub(a,center);return [w/2+sc*dot(rx,b),h*.5+sc*dot(ry,b),dot(eye,b)]}
  drawSurfaces({ctx,w,h,mesh,xy,matrix,active,hidden,colors,tinted:$('tint').checked})
  function path(a,color,width=1,dash=[]){
   ctx.beginPath();a.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.strokeStyle=color;ctx.lineWidth=ratio*width;ctx.setLineDash(dash.map(t=>t*ratio));ctx.stroke();ctx.setLineDash([])
  }
  function line(x,d,s,color,width,dash){path([xy(add(x,d,-s)),xy(add(x,d,s))],color,width,dash)}
  function circle([x,y],radius,stroke,fill,width=1){
   ctx.beginPath();ctx.arc(x,y,ratio*radius,0,2*Math.PI);ctx.strokeStyle=stroke;ctx.lineWidth=width*ratio;ctx.fillStyle=fill;ctx.fill();ctx.stroke()
  }
  if($('shell').checked){
   const rings=profile.map(([i,a,b,t])=>Array.from({length:33},(_,j)=>xy([(i-356.8)*62.94/541.4,t*3.1/27.4*cos(j*Math.PI/16),(1006.4-(a+b)/2)/8.6+(b-a)/17.2*sin(j*Math.PI/16)])))
   for(const ring of rings)path(ring,'#9ccbe653',.8)
   for(let j=0;j<32;j+=2)path(rings.map(q=>q[j]),'#9ccbe653',.8)
  }
  const target=fits[mode].p,focus=F[selected]
  if($('lines').checked&&active('July panel'))for(const [k,r] of E(F))if(r.axes?.length){
   for(const v of r.axes)line(pos(k),unit(matrix(v,true)),1.85,k===selected?'#ffbc54':'#61dbf480',k===selected?2:.82)
  }
  if($('bearing').checked&&focus.shapes){
   const x=pos(selected),vec=sub(target,x),pr=add(vec,focus.n,-dot(vec,focus.n))
   for(const q of Object.values(focus.shapes))line(x,q.axis,.52,'#15ebeb',2)
   line(x,unit(pr),.65,'#ffb12f',2.4,[6,4])
   path([xy(x),xy(target)],'#fff9',1,[2,5])
  }
  hits=[]
  for(const [k,r] of shown()){
   if(hidden.has(r.part)&&selected!==k)continue
   const a=xy(pos(k));if(a[0]<0||a[1]<0||a[0]>=w||a[1]>=h)continue
   hits.push([k,a[0]/ratio,a[1]/ratio])
   if($('dots').checked&&k!==selected&&(!july(k)||r.axes.length||zoom>1.3||section==='July panel'))circle(a,r.shapes?4.6:r.axes?.length?3.25:2.65,'#091c2c',k==='S2'?'#ff7770':r.shapes?'#44e1db':r.axes?.length?'#a9e6fc':'#e9f4ff',1.2)
  }
  const a=xy(pos(selected));circle(a,9,'#102333','#0000',4);circle(a,9,'#ffc454','#0000',2);circle(a,2,'#18273a','#ffb632')
  if(($('lines').checked&&active('July panel'))||$('bearing').checked){
   const [x,y]=xy(target),q=ratio*9
   if(x>=0&&x<w&&y>=0&&y<h){
    const label='Closest point',m=ratio*12
    ctx.font='bold '+m+'px sans-serif'
    const width=ctx.measureText(label).width+20*ratio
    const left=max(5*ratio,min(w-width-5*ratio,x+(x+width+60*ratio<w?46*ratio:-46*ratio-width)))
    const top=y>145*ratio?y-88*ratio:y+57*ratio
    const lead=[[x,y],[left+width/2,top+12*ratio]]
    path(lead,'#0c1926',4);path(lead,'#fff',1.5)
    ctx.fillStyle='#102233';ctx.fillRect(left,top,width,26*ratio)
    ctx.strokeStyle='#ffffff';ctx.lineWidth=ratio;ctx.strokeRect(left,top,width,26*ratio)
    ctx.fillStyle='#fff';ctx.fillText(label,left+10*ratio,top+17*ratio)
    circle([x,y],13,'#102233','#102233',3);circle([x,y],12,'white','#102233',1.6)
   }
   for(const [color,t] of [['#16222b',4],['white',2]]){
    path([[x-q,y],[x+q,y]],color,t);path([[x,y-q],[x,y+q]],color,t)
   }
  }
  ctx.font=round(11*ratio)+'px monospace'
  const bar=[.01,.02,.05,.1,.2,.5,1,2].filter(v=>v*sc<84*ratio).pop()||.01
  path([[15*ratio,h-39*ratio],[15*ratio+sc*bar,h-39*ratio]],'#c4d9ea',2)
  ctx.fillStyle='#d8e7f2';ctx.fillText(bar+' m',15*ratio,h-46*ratio)
 }
 function tile(v,p,source=false){
  const img=pics[v],a=source?$('source'):document.createElement('canvas'),g=a.getContext('2d'),[ox,oy,sx,sy]=img.z
  const rim=F[selected].shapes?.[v]?.rim
  const extent=rim?max(...rim.map(q=>len(sub(q,p))))*2.55:0
  const side=max(extent,july(selected)?165:85)
  a.width=source?img.w:360;a.height=source?img.h:218
  const mx=source?img.w/sx:a.width/side,my=source?img.h/sy:mx
  const x=source?(p[0]-ox)*mx:a.width/2,y=source?(p[1]-oy)*my:a.height/2
  g.fillStyle='#122233';g.fillRect(0,0,a.width,a.height)
  g.drawImage(img.im,x+(ox-p[0])*mx,y+(oy-p[1])*my,sx*mx,sy*my)
  g.beginPath();g.arc(x,y,source?max(9,img.w/75):31,0,2*Math.PI)
  g.strokeStyle='#14202d';g.lineWidth=5;g.stroke();g.strokeStyle='#ffca5a';g.lineWidth=2.8;g.stroke()
  if(rim&&$('bearing').checked){g.beginPath();rim.forEach(([u,w],i)=>g[i?'lineTo':'moveTo'](x+(u-p[0])*mx,y+(w-p[1])*my));g.closePath();g.strokeStyle='#16ffff';g.lineWidth=2;g.stroke()}
  return a
 }
 function details(){
  const r=F[selected],site=pos(selected),solution=fits[mode],diff=len(sub(solution.p,fits.front.p))
  $('mark').value=selected;txt('name',r.name);txt('piece',section==='All'?'12 SURFACES  /  '+shown().length+' MARKS':section.toUpperCase()+'  /  '+shown().length+' MARKS')
  txt('count',$('bearing').checked?'CYAN AXES  /  GOLD PROJECTION':$('lines').checked?'51 AXES  /  + CLOSEST POINT':r.part+' · '+mesh[r.part].view)
  txt('coord','Nominal metres · '+site[0].toFixed(2)+' aft / '+Math.abs(site[1]).toFixed(2)+(site[1]<0?' left':' right')+' / '+site[2].toFixed(2)+' up')
  const held=Object.values(r.held||{}),test=held.length?' Largest withheld miss '+max(...held).toFixed(1)+' px.':' Only two fitted views.'
  let note=r.shapes?'The outline axis changes by '+r.spread.toFixed(1)+'° between views. ':''
  if(selected==='S2')note+='Disputed match. The D590 reading misses by 16.4 px. Excluded from the surface controls.'
  else if(r.part.includes('screen'))note+='Gap centre estimated on the frame plane. '+(selected==='leftGap'?'Changing the frame controls moves the bearing mismatch from 15° to 72° in the free fit.':'Broken glazing can follow the frame.')
  else if(july(selected))note+=(r.axes.length?'Three outline axes are available.':'This mark has a position only.')+test
  else if(r.held.ABC04!==undefined)note+='Oblique photo ABC04 missed by '+r.held.ABC04.toFixed(1)+' px.'+test
  else note+='Fitted views miss by up to '+r.max.toFixed(1)+' px.'+test
  txt('detail',note)
  txt('point','Closest point · '+solution.p[0].toFixed(2)+' m aft of the nose, '+Math.abs(solution.p[1]).toFixed(2)+' m left of centre, '+solution.p[2].toFixed(2)+' m above datum.')
  txt('metric','51 panel axes · '+(solution.rms*100).toFixed(1)+' cm RMS miss · '+(100*diff).toFixed(1)+' cm shift from free fit')
  txt('fit','P10 group withheld · '+({front:'8.4',fixedScale:'9.7',side:'84.2'})[mode]+' px RMS. Reducing the scale also reduces the miss. The closest point is a geometric comparison only.')
  $('photos').replaceChildren()
  for(const [v,p] of E(r.obs)){
   const b=document.createElement('button'),span=document.createElement('span'),s=r.shapes?.[v]
   span.textContent=v+(s?' · '+s.diff[mode].toFixed(1)+'° off':r.reproject?' · projected':r.held?.[v]!=null?' · '+r.held[v].toFixed(1)+' px':'')
   b.className='photo';b.append(tile(v,p),span)
   b.onclick=()=>{
    txt('credit',v+' · '+pics[v].credit);tile(v,p,true)
    txt('about',(compact?'Working detail':'Working photograph')+' · '+p.map(n=>n.toFixed(1)).join(', ')+' px'+(s?' · Aspect '+s.ratio.toFixed(2)+' · 90th percentile axis change under ±1 px perturbation '+s.perturb.toFixed(1)+'°':''))
    if(!compact){const a=document.createElement('a');a.href='evidence/aircraft/'+v+'.jpg';a.target='_blank';a.rel='noopener';a.textContent=' Open original working image';$('about').append(a)}
    $('dlg').showModal()
   }
   $('photos').append(b)
  }
  txt('caption',r.shapes?'Angles compare each outline to the projected bearing towards the closest point. Tap a crop for the photo.':r.reproject?'Projected onto J010. The full viewer includes the original readings.':'Pixel values show the miss when that view is withheld. Tap a crop for the photo.')
  paint()
 }
 function choose(k){
  selected=k
  if(!active(F[k].part)){$('section').value='All';section='All';recenter()}
  if(!F[k].shapes)$('bearing').checked=false
  if(zoom>1.5)center=pos(k)
  details()
 }
 for(const g of ['Roof','Windows','Sills','Plate','July panel']){
  const a=document.createElement('optgroup');a.label=g
  for(const [k,r] of E(F))if(group(r.part)===g)a.append(new Option((r.shapes?'◇ ':'')+r.name+(r.axes?.length?' · 3 axes':''),k))
  $('mark').append(a)
 }
 $('mark').onchange=e=>choose(e.target.value)
 $('section').onchange=e=>{
  section=e.target.value;recenter();yaw=section==='July panel'?-.98:section==='Roof'?.55:.08;pitch=section==='Roof'?.91:.15
  choose(({Roof:'open',Windows:'rightGap',Sills:'S1',Plate:'middle','July panel':'P10'})[section]||selected)
 }
 $('origin').onclick=()=>{
  section='All';$('section').value='All';$('lines').checked=true;$('bearing').checked=false
  hidden.delete('July panel');toggles[Object.keys(mesh).indexOf('July panel')].checked=true
  recenter();center=fits[mode].p;yaw=-1.06;pitch=.16;zoom=size/1.54;choose('P10');center=fits[mode].p;paint()
 }
 $('pose').onchange=e=>{const atPoint=center===fits[mode].p;mode=e.target.value;if(atPoint)center=fits[mode].p;else if(zoom>1.5)center=pos(selected);else recenter();details()}
 $('focus').onclick=()=>{center=pos(selected);yaw=july(selected)?-1.08:F[selected].part==='Roof'?.67:0;pitch=F[selected].part==='Roof'?.85:.1;zoom=size/(july(selected)?.53:1.35);paint()}
 $('close').onclick=()=>$('dlg').close()
 for(const [id,a,b] of [['home',0,0],['over',0,1.54],['port',-1.42,.1],['right',1.42,.1],['reset',-.35,.19]]){
  $(id).onclick=()=>{yaw=a;pitch=b;recenter();paint()}
 }
 function scale(t){zoom=max(.38,min(15,zoom*t));paint()}
 $('plus').onclick=()=>scale(1.3);$('minus').onclick=()=>scale(1/1.3)
 for(const id of ['dots','tint','shell'])$(id).onchange=paint
 $('lines').onchange=()=>{if($('lines').checked&&!active('July panel')){section='All';$('section').value='All';recenter()}details()}
 $('bearing').onchange=()=>{if($('bearing').checked&&!F[selected].shapes)choose('open');else details()}
 C.onpointerdown=e=>{C.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,pitch]}
 C.onpointermove=e=>{if(!drag)return;yaw=drag[2]+(e.clientX-drag[0])*.009;pitch=max(-1.56,min(1.56,drag[3]+(e.clientY-drag[1])*.009));paint()}
 C.onpointerup=e=>{
  if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){
   let best=15,key=null;for(const [k,x,y] of hits){let d=Math.hypot(x-e.offsetX,y-e.offsetY);if(d<best){key=k;best=d}}
   if(key)choose(key)
  }drag=null
 }
 C.onpointercancel=()=>drag=null
 C.onwheel=e=>{e.preventDefault();scale(Math.exp(-e.deltaY*.0014))}
 C.onkeydown=e=>{if(!e.key.startsWith('Arrow'))return;e.preventDefault();yaw+=e.key==='ArrowRight'?.1:e.key==='ArrowLeft'?-.1:0;pitch=max(-1.56,min(1.56,pitch+(e.key==='ArrowUp'?.1:e.key==='ArrowDown'?-.1:0)));paint()}
 $('sources').textContent=E(pics).map(([v,r])=>v+' · '+r.credit).join(' / ')
 const toggles=[]
 for(const name of Object.keys(mesh)){
  const lbl=document.createElement('label'),b=document.createElement('input');b.checked=true;b.type='checkbox'
  b.onchange=()=>{if(b.checked)hidden.delete(name);else hidden.add(name);paint()}
  toggles.push(b);lbl.append(b,name);$('layers').append(lbl)
 }
 $('restore').onclick=()=>{hidden.clear();for(const b of toggles)b.checked=true;paint()}
 for(const [k,label] of [['front','Front · free'],['fixedScale','Front · fixed'],['side','Side']]){
  const a=document.createElement('div'),d=len(sub(fits[k].p,fits.front.p))*100
  a.innerHTML='<span>'+label+'</span><i style="width:'+max(1,d/55*100)+'%"></i><span>'+d.toFixed(1)+' cm</span>';$('shifts').append(a)
 }
 if(!compact)$('sources').insertAdjacentHTML('afterend','<p><a href="ASSEMBLY.md" target="_blank">Methods</a> · <a href="evidence/assembly/cockpit.glb" download>Download GLB</a> · <a href="evidence/assembly/locations.csv" download>3D coordinates</a></p>')
 new ResizeObserver(paint).observe(C)
 choose(selected)
}
boot().catch(e=>{txt('piece','Unable to load model · '+e.message);console.error(e)})
