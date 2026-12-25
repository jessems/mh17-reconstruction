const $=k=>document.getElementById(k),E=Object.entries,C=$('scene'),ctx=C.getContext('2d')
const {min,max,cos,sin,round,floor,ceil}=Math
const add=(a,b,t=1)=>a.map((v,i)=>v+t*b[i]),sub=(a,b)=>add(a,b,-1),len=a=>Math.hypot(...a),unit=a=>a.map(v=>v/len(a)),dot=(a,b)=>a.slice(0,3).reduce((s,v,i)=>s+v*b[i],0)
const deg=v=>v.toFixed(1)+'°',put=(k,v)=>$(k).textContent=v
async function boot(){
 const bytes=Uint8Array.from(atob(encoded),x=>x.charCodeAt(0))
 const {info,poses,mesh,scenarios,results,windows,omit}=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
 await Promise.all(E(pics).map(async([k,p])=>{
  const im=new Image();im.src=p.src;await im.decode()
  const t=document.createElement('canvas');t.width=p.w=im.width;t.height=p.h=im.height
  const g=t.getContext('2d');g.drawImage(im,0,0);p.px=g.getImageData(0,0,t.width,t.height).data
 }))
 let mode='front',trial='All',sel='P10',photo=0,yaw=.32,pitch=.15,zoom=1,view='all',drag,hits=[]
 const matrix=(x,d=false)=>poses[mode].map(r=>dot(r,x)+(d?0:r[3]))
 const pos=k=>info[k].region==='Panel'?matrix(info[k].x):info[k].x
 const placed=Object.keys(info).filter(k=>info[k].x)
 const groups=['Panel','Roof','Plate','Windows']
 const fit=()=>results[mode][trial]
 const names={'All':'All 31 sites','Original':'Original 17 panel sites','Without extra':'26 without mesh estimates','Balanced':'Equal weight per region','Openings only':'22 panel sites + roof opening','No weak marks':'22 selected sites'}
 for(const k of Object.keys(scenarios))$('fit').append(new Option(names[k]||k.replace('Hide','Exclude'),k))
 function paint(){
  const r=min(2,window.devicePixelRatio||1),w=round(C.clientWidth*r),h=round(C.clientHeight*r)
  if(!w||!h)return
  if(C.width!==w||C.height!==h){C.width=w;C.height=h}
  const p=fit().point.p,eyes=[-cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)]
  const proj=a=>[dot(a,[-sin(yaw),-cos(yaw),0]),dot(a,[-cos(yaw)*sin(pitch),sin(yaw)*sin(pitch),-cos(pitch)]),dot(a,eyes)]
  const alt=trial==='All'&&mode==='front'&&omit[sel]
  const bounds=E(mesh).flatMap(([k,m])=>m.vertices.map(v=>proj(k==='July panel'?matrix(v):v)))
  if(view==='all'&&p)bounds.push(proj(p))
  if(view==='all'&&alt)bounds.push(proj(alt))
  const xs=bounds.map(t=>t[0]),ys=bounds.map(t=>t[1])
  const sc=zoom*(view==='focus'?min(w,h)/.88:min((w-70*r)/(max(...xs)-min(...xs)),(h-75*r)/(max(...ys)-min(...ys))))
  const [cx,cy]=view==='focus'?proj(pos(sel)):[(max(...xs)+min(...xs))/2,(max(...ys)+min(...ys))/2]
  function xy(a){const [u,v,z]=proj(a);return [w/2+(u-cx)*sc,h/2+(v-cy)*sc,z]}
  drawSurfaces({ctx,w,h,mesh,xy,matrix,active:name=>view!=='focus'||name===info[sel].part})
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
  hits=placed.filter(k=>view!=='focus'||info[k].part===info[sel].part).map(k=>[k,xy(pos(k))])
  const used=k=>scenarios[trial].includes(k),target=p&&xy(p)
  if(target&&$('rays').checked)for(const [k,q] of hits)if(info[k].axes){
   if(used(k)||sel===k||trial.startsWith('Hide '))line(q,target,sel===k?'#fff9da':used(k)?'#ffd89743':'#ff938991',sel===k?1.8:.85)
  }
  if($('axes').checked)for(const [k,q] of hits){
   const a=info[k]
   for(let axis of a.axes||[]){
    if(a.region==='Panel')axis=unit(matrix(axis,true))
    const dx=min(.075,16*r/sc)
    line(xy(add(pos(k),axis,dx)),xy(add(pos(k),axis,-dx)),sel===k?'#ff79db':'#ff98dcb0',sel===k?2:1.3)
   }
  }
  for(const [k,q] of hits){
   if(info[k].axes)mark(q,3.45,used(k)?'#55dbd4':'#ff8977','#0a2430')
   else mark(q,2.65,'#07192999',k==='S2'?'#ff8b78':'#c9d3e1')
  }
  if(alt&&target){
   const q=xy(alt)
   line(q,target,'#b6a3f6',1.25);mark(q,5,'#191e36','#c3b3ff',2)
   if(q[0]>0&&q[0]<w&&q[1]>0&&q[1]<h&&Math.hypot(q[0]-target[0],q[1]-target[1])>65*r)label(q,'Without '+sel,'#d3c6ff')
  }
  if(target){
   mark(target,12,'#f5b74b22','#f5b74b77');mark(target,5,'#ffca60','#382810')
   if(target[0]>=0&&target[0]<=w&&target[1]>=0&&target[1]<=h)label(target,'Trial point','#ffca60')
  }
  if(info[sel].x){
   const q=xy(pos(sel));mark(q,7,'transparent','white',1.7)
   if(q[0]>0&&q[0]<w&&q[1]>0&&q[1]<h)label(q,sel,'white')
  }
  label([1*r,30*r],view==='all'?'Overview':view==='focus'?info[sel].part:'Cockpit','#b1c9db')
  const bar=10**floor(Math.log10(w*.15/sc)),m=[5,2,1].find(z=>z*bar*sc<w*.18)*bar
  line([15*r,h-14*r],[15*r+m*sc,h-14*r],'#eef3fa',2)
  ctx.fillStyle='#e3edf5';ctx.fillText((m<1?round(m*100)+' cm':m+' m')+' nominal',15*r,h-21*r)
 }
 function list(filter){
  $('site').replaceChildren()
  const ids=E(info).filter(([k,s])=>filter==='all'||(filter==='angles'?s.axes:filter==='placed'?s.x&&!s.axes:!s.x)).map(([k])=>k).sort()
  for(const k of ids)$('site').append(new Option(k+' · '+info[k].region,k))
  if(!ids.includes(sel))sel=ids[0]
  $('site').value=sel;photo=0
 }
 function detail(){
  const s=info[sel],f=fit(),a=thumbs[sel],used=scenarios[trial].includes(sel)
  $('focus').disabled=!s.x
  put('status',sel+' · '+s.status)
  put('score',s.axes?(used?'Used':'Excluded')+' · '+s.axes.length+' readings. Point '+deg(f.point.errors[sel])+', parallel '+deg(f.parallel.errors[sel])+'.':s.x?'Mapped only. No orientation used.':'No 3D marker or fit contribution.')
  put('influence',trial==='All'&&mode==='front'&&omit[sel]?'Omitting '+sel+' moves the point '+len(sub(omit[sel],f.point.p)).toFixed(2)+' m (violet ring).':'')
  put('note',s.status==='Mesh plane trial'?'Sheet angle estimated from the mesh. Pink shows the hand-traced boundary where available.':s.note||({leftGap:'Left window gap. Sensitive to frame selection.',rightGap:'Right window gap. Four landmarks define the surface.',streak:'One axis from two roof endpoints. A streak may have a different cause.'}[sel]||s.part))
  $('source').href=s.record?'census.html#'+s.record:'assembly.html'
  $('photo').replaceChildren()
  if(a){
   const [v,img,rim]=a[photo]
   $('photo').innerHTML='<img alt="'+v+' crop" src="data:image/webp;base64,'+img+'">'+(rim?'<svg viewBox="0 0 288 288"><polygon points="'+rim.join(' ')+'" fill="none" stroke="#ff8dd8" stroke-width="3"/></svg>':'')+'<button id="next">'+v+(a.length>1?' · '+(photo+1)+'/'+a.length+' ›':'')+'</button>'
   $('next').disabled=a.length===1
   const overlay=$('photo').querySelector?.('svg')
   if(overlay){overlay.style.cursor='pointer';overlay.onclick=()=>{overlay.style.opacity=overlay.style.opacity==='0'?'1':'0'}}
   $('next').onclick=()=>{photo=(photo+1)%a.length;detail()}
  }
 }
 function refresh(){
  const f=fit(),p=f.point.p,count=scenarios[trial].length
  const where=p?[['ahead','aft'],['left','right'],['below','above']].map(([a,b],i)=>Math.abs(p[i]).toFixed(2)+' m '+(p[i]<0?a:b)).join(', ')+' in the nominal aircraft frame':'Parallel limit'
  put('summary',count+' sites fitted · '+deg(f.point.mae)+' point vs '+deg(f.parallel.mae)+' parallel. '+where+'.')
  $('chart').replaceChildren()
  const sums=[0,0]
  for(const group of groups){
   const key='Hide '+group,n=31-scenarios[key].length,q=results[mode][key],errs=[q.point.test,q.parallel.test]
   const row=document.createElement('button');row.className='row'+(trial===key?' on':'')
   row.innerHTML='<strong>'+group+' '+n+'</strong><div>'+errs.map((v,i)=>'<b style="width:'+v*100/90+'%;background:var(--'+(i?'blue':'gold')+')"></b>').join('')+'</div>'+errs.map(v=>'<span>'+deg(v)+'</span>').join('')
   errs.forEach((v,i)=>sums[i]+=v*n)
   row.onclick=()=>{sel=scenarios.All.find(k=>info[k].region===group);$('filter').value='all';list('all');choose(key)}
   $('chart').append(row)
  }
  put('overall','All held-out sites · '+deg(sums[0]/31)+' point vs '+deg(sums[1]/31)+' parallel.')
  put('window','Changing frame landmarks gives point prediction errors of '+['leftGap','rightGap'].map((k,i)=>{
   const v=windows.filter(x=>x.site===k&&x.placement===mode&&x.model==='point').map(x=>+x.mean_deg)
   return deg(min(...v))+'–'+deg(max(...v))+(i?' right':' left')
  }).join(' and ')+'.')
  detail();paint()
 }
 function choose(key){trial=key;$('fit').value=trial;view='all';zoom=1;refresh()}
 $('site').onchange=e=>{sel=e.target.value;photo=0;if(view==='focus'&&info[sel].x){detail();$('focus').onclick();return}if(view==='focus')view='cockpit';detail();paint()}
 $('filter').onchange=e=>{list(e.target.value);view='cockpit';zoom=1;detail();paint()}
 $('focus').onclick=()=>{if(info[sel].x){
   view='focus';zoom=1
   const s=info[sel]
   if(s.n){
    let n=s.region==='Panel'?unit(matrix(s.n,true)):s.n
    if(n[0]>0)n=n.map(x=>-x)
    yaw=Math.atan2(n[1],-n[0]);pitch=Math.asin(max(-1,min(1,n[2])))
   }
   paint()
  }}
 $('fit').onchange=e=>choose(e.target.value)
 $('pose').onchange=e=>{mode=e.target.value;refresh()}
 $('reset').onclick=()=>{view='all';zoom=1;yaw=.32;pitch=.15;paint()}
 $('close').onclick=()=>{view='cockpit';zoom=1;paint()}
 $('axes').onchange=$('rays').onchange=paint
 C.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,pitch];C.setPointerCapture(e.pointerId)}
 C.onpointermove=e=>{if(!drag)return;yaw=drag[2]+(e.clientX-drag[0])*.009;pitch=max(-1.55,min(1.55,drag[3]+(e.clientY-drag[1])*.009));paint()}
 C.onpointercancel=()=>drag=null
 C.onpointerup=e=>{
  if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){
   const d=([k,q])=>Math.hypot(q[0]*C.clientWidth/C.width-e.offsetX,q[1]*C.clientHeight/C.height-e.offsetY)
   const h=hits.slice().sort((a,b)=>d(a)-d(b))[0]
   if(d(h)<14){sel=h[0];$('filter').value='all';list('all');detail();paint()}
  }
  drag=null
 }
 C.onwheel=e=>{e.preventDefault();zoom=min(45,max(.45,zoom*Math.exp(-e.deltaY*.0015)));paint()}
 const start=window.location.hash.slice(1)
 if(Object.hasOwn(info,start))sel=start
 list('all');refresh();new ResizeObserver(paint).observe(C)
}
boot().catch(e=>{put('summary','Viewer error · '+e.message);console.error(e)})
