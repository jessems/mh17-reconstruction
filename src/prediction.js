const $=k=>document.getElementById(k),E=Object.entries,C=$('scene'),ctx=C.getContext('2d')
const {min,max,cos,sin,round,floor,ceil}=Math
const add=(a,b,t=1)=>a.map((v,i)=>v+t*b[i]),sub=(a,b)=>add(a,b,-1),len=a=>Math.hypot(...a),unit=a=>a.map(v=>v/len(a)),dot=(a,b)=>a.slice(0,3).reduce((s,v,i)=>s+v*b[i],0)
const deg=v=>v.toFixed(1)+'°',put=(k,v)=>$(k).textContent=v
async function boot(){
 const bytes=Uint8Array.from(atob(encoded),x=>x.charCodeAt(0))
 const {fits,poses,mesh,sites,zones,ids,normals,scores,alternates}=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
 await Promise.all(E(pics).map(async([k,p])=>{
  const im=new Image();im.src=p.src;await im.decode()
  const t=document.createElement('canvas');t.width=p.w=im.width;t.height=p.h=im.height
  const g=t.getContext('2d');g.drawImage(im,0,0);p.px=g.getImageData(0,0,t.width,t.height).data
 }))
 let model='point',zone='All',mode='front',yaw=.21,pitch=.05,zoom=1,drag=null
 const matrix=(x,d=false)=>poses[mode].map(r=>dot(r,x)+(d?0:r[3]))
 const pos=k=>matrix(sites[k].x),buttons={}
 const shapes={point:'Bearing fit',surface:'Closest point',tilt:'Free tilt'}
 const results=()=>fits[zone][model]
 const others=()=>model!=='parallel'&&$('others').checked
 const active=()=>true
 function paint(){
  const r=min(2,window.devicePixelRatio||1),w=round(C.clientWidth*r),h=round(C.clientHeight*r)
  if(!w||!h)return
  if(C.width!==w||C.height!==h){C.width=w;C.height=h}
  const fit=results(),cross=matrix(fits.All.surface.p),target=fit.p?matrix(fit.p):null
  const eyes=[-cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)]
  const proj=a=>[dot(a,[-sin(yaw),-cos(yaw),0]),dot(a,[-cos(yaw)*sin(pitch),sin(yaw)*sin(pitch),-cos(pitch)]),dot(a,eyes)]
  const bounds=[[1,0,-1.4],[3,1,2.1],[2,1.8,.72],[1,-1,.3],[2.3,-1.6,1.1],...ids.map(pos)]
  if(target)bounds.push(target)
  if(others())for(const q of Object.values(fits))bounds.push(matrix(q[model].p))
  const q=bounds.map(proj),xs=q.map(t=>t[0]),ys=q.map(t=>t[1])
  const sc=zoom*min((w-84*r)/(max(...xs)-min(...xs)),(h-94*r)/(max(...ys)-min(...ys)))
  const cx=(max(...xs)+min(...xs))/2,cy=(max(...ys)+min(...ys))/2
  function xy(a){const [u,v,z]=proj(a);return [w/2+(u-cx)*sc,h/2+(v-cy)*sc,z]}
  drawSurfaces({ctx,w,h,mesh,xy,matrix,active})
  function path([x,y],[u,v],color,t=1,dash=[]){
   ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.lineWidth=t*r;ctx.strokeStyle=color;ctx.setLineDash(dash.map(n=>n*r));ctx.stroke();ctx.setLineDash([])
  }
  function circle([x,y],rad,color,edge='#0b1c2a'){
   ctx.beginPath();ctx.arc(x,y,rad*r,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();ctx.strokeStyle=edge;ctx.lineWidth=1.4*r;ctx.stroke()
  }
  const axes=(x,d,l,c,t)=>path(xy(add(x,d,-l)),xy(add(x,d,l)),c,t)
  const held=zones[zone]||[]
  for(const k of ids){
   const x=pos(k),skip=held.includes(k),color=skip?'#ffbd4d':'#6dd9ed85'
   if(model==='parallel')axes(x,unit(matrix(fit.dir,true)),1.7,color,skip?2:1)
   else if(model==='point')path(xy(x),xy(target),color,skip?2:1,skip?[5,4]:[])
   else for(const axis of sites[k].axes){
    let d=unit(matrix(axis,true))
    if(model==='tilt'){
     const n=unit(matrix(normals[ids.indexOf(k)],true)),v=sub(target,x)
     d=unit(add(d.map(z=>z*dot(v,d)),n,dot(v,n)))
    }
    axes(x,d,.87,color,skip?1.6:.8)
   }
   if($('rims').checked)for(const a of sites[k].axes)axes(x,unit(matrix(a,true)),.19,'#ff9db6',1.1)
  }
  for(const k of ids)circle(xy(pos(k)),held.includes(k)?4:2.4,held.includes(k)?'#ffbc4a':'#7be5ff')
  if(others())for(const k of Object.keys(zones))if(k!==zone)circle(xy(matrix(fits[k][model].p)),4.8,'#c0a2ff')
  const [a,b]=xy(cross)
  circle([a,b],7,'#11202c','white')
  path([a-5*r,b],[a+5*r,b],'white',1.6);path([a,b-5*r],[a,b+5*r],'white',1.6)
  if(target){
   const [x,y]=xy(target),title=shapes[model]
   circle([x,y],10,'#0000','#ffc469')
   if(len(sub(target,cross))*sc>10*r)circle([x,y],4,'#ffbf57')
   ctx.font='bold '+12*r+'px system-ui'
   const tw=ctx.measureText(title).width+16*r
   const u=max(4*r,min(w-tw-4*r,x+(x+tw+40*r<w?28*r:-tw-28*r))),v=y>115*r?y-59*r:y+39*r
   path([x,y],[u+tw/2,v+12*r],'#ffd478',1.2)
   ctx.fillStyle='#ffce76';ctx.fillRect(u,v,tw,24*r);ctx.fillStyle='#151f2b';ctx.fillText(title,u+8*r,v+16*r)
  }
  const step=[.05,.1,.25,.5,1,2,5].filter(d=>sc*d<85*r).pop()||.01
  path([15*r,h-36*r],[15*r+step*sc,h-36*r],'white',2)
  ctx.font=11*r+'px monospace';ctx.fillStyle='white';ctx.fillText(step+' m',15*r,h-43*r)
 }
 function update(){
  const fit=results(),p=fit.p?matrix(fit.p):null
  const held=zones[zone],key=held?'Withheld · '+held.join(', '):'17 sites · 51 readings'
  put('info',key+(others()?'    /    Violet = area omitted':''))
  $('others').disabled=model==='parallel'
  const shift=p&&held?len(sub(p,matrix(fits.All[model].p))):null
  const val=held?'Mean hidden error '+deg(fit.test)+' · '+held.map(k=>k+' '+deg(fit.errors[ids.indexOf(k)])).join(' / '):'Mean fitted error '+deg(fit.mae)
  const delta=p?len(sub(p,matrix(fits.All.surface.p))):null
  put('story',val+'. '+(p?(model==='surface'&&zone==='All'?'The original cross lies close to the panel.':'This fit lies '+delta.toFixed(2)+' m from the original cross.'):'Parallel lines have no shared point.')+(shift===null?'':' Hiding this area moved the fit '+shift.toFixed(2)+' m.')+(fit.gap==null?'':' RMS distance '+(fit.gap*100).toFixed(1)+' cm.'))
  for(const [k,b] of E(buttons))b.setAttribute('aria-pressed',String(k===zone))
  paint()
 }
 for(const k of Object.keys(zones)){
  $('zone').append(new Option('Hide '+k,k))
  const b=buttons[k]=document.createElement('button'),q=fits[k].point.test,d=fits[k].parallel.test
  b.className='row';b.innerHTML='<span>'+k+'</span><span class="tracks"><b class="p" style="width:'+2.5*q+'%"></b><b class="d" style="width:'+2.5*d+'%"></b></span><span class="score">'+deg(q)+'</span><span class="score">'+deg(d)+'</span>'
  b.onclick=()=>{zone=zone===k?'All':k;$('zone').value=zone;if(model!=='parallel')model=$('model').value='point';zoom=1;update()}
  $('chart').append(b)
 }
 const error=m=>scores.find(q=>q.planes==='baseline'&&q.model===m).test
 put('total','Across all 17 hidden predictions, the point averages '+deg(error('point'))+' of error and parallel lines average '+deg(error('parallel'))+'. The ranking changes when we refit the local sheet planes.')
 function change(k,f){$(k).onchange=e=>{f(e.target.value);zoom=1;update()}}
 change('zone',v=>zone=v);change('model',v=>model=v);change('pose',v=>mode=v)
 $('others').onchange=update;$('rims').onchange=paint
 $('reset').onclick=()=>{yaw=.21;pitch=.05;zoom=1;paint()}
 function scale(t){zoom=min(7,max(.45,zoom*t));paint()}
 $('plus').onclick=()=>scale(1.3);$('minus').onclick=()=>scale(1/1.3)
 C.onwheel=e=>{e.preventDefault();scale(Math.exp(-e.deltaY*.001))}
 C.onpointerdown=e=>{C.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,pitch]}
 C.onpointermove=e=>{if(!drag)return;yaw=drag[2]+(e.clientX-drag[0])*.009;pitch=max(-1.55,min(1.55,drag[3]+(e.clientY-drag[1])*.009));paint()}
 C.onpointerup=C.onpointercancel=()=>drag=null
 C.onkeydown=e=>{if(!e.key.startsWith('Arrow'))return;e.preventDefault();yaw+=e.key==='ArrowLeft'?-.1:e.key==='ArrowRight'?.1:0;pitch+=e.key==='ArrowDown'?-.1:e.key==='ArrowUp'?.1:0;paint()}
 put('sensitivity','Recomputing every local plane with three different radii gives these hidden errors for point versus parallel. '+Object.keys(alternates).filter(k=>k!=='baseline').map(k=>k+' local units · '+scores.filter(s=>s.planes===k&&['point','parallel'].includes(s.model)).map(s=>deg(s.test)).join(' vs ')).join(' / ')+'.')
 new ResizeObserver(paint).observe(C);update()
}
boot().catch(e=>{put('info',e.message);console.error(e)})
