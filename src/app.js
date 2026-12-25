const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)]
const pastNotes='<p><b>Archive only. These comparisons use published interpretations and are excluded from the photograph analysis.</b></p>'+recorderNotes+notes
const layers={evidence:true,paths:true,pressure:false,fracture:false,labels:true}
const layerInfo=[
  ['evidence','Photo marks',warm],['paths','Possible paths',ice],['pressure','Pressure zone',gold],['fracture','Fractures',coral],['labels','Labels','#c4d6e6']
]
const sites={
 scan:{name:'Direction evidence',ids:['023','022','005','007','010','026','029','031'],title:'Reading the traces',view:'home',text:''},
 origin:{name:'Detonation estimate',layer:'paths',tint:ice,pos:sourcePosition,shift:[42,-53],ids:['023','025','022','035'],title:'Estimated origin',view:'home',
 text:'The impact pattern and recovered fragments support an external detonation above the left side of the cockpit. The strings were joined for display. Their meeting point cannot locate the event precisely.'},
 skin:{name:'Left skin',layer:'evidence',tint:warm,pos:()=>panel[15],shift:[-57,96],ids:['010','005','007'],title:'Penetration from outside',view:'detail',
 text:'In the interior photograph, torn lips protrude into the cabin. A lower-right opening has an outward lip. The photographs do not pair a particular entry and exit.'},
 pane:{name:'Window 2',layer:'evidence',tint:warm,pos:()=>pane[5],shift:[68,-67],ids:['008','015'],title:'Left cockpit window',view:'detail',
 text:'NLR estimated roughly 250 hits per square metre on a recovered layer of left window 2. No comparable penetrations were identified on the two recovered right side panes.'},
 roof:{name:'Roof grazes',layer:'evidence',tint:warm,pos:()=>shell(3.1,-.16,.04),shift:[57,-96],ids:['026','022','025'],title:'Grazing directions',view:'top',
 text:'Two rulers laid along damage on the roof differ by about '+spread.toFixed(1)+'° in projection. The curved surface and camera perspective prevent reading a 3D angle from this photograph.'},
 right:{name:'Right windows',layer:'evidence',tint:warm,pos:()=>glass(1,.55,.52,-1,.05),shift:[-37,-76],ids:['015','008','007'],title:'The opposite side',view:'right',
 text:'These two side panes show no comparable entry damage. The separate lower-right exit is consistent with outward travel after crossing the cockpit.'},
 pressure:{name:'Pressure damage',layer:'pressure',tint:gold,pos:()=>shell((pressureBounds[0]+pressureBounds[1])/2,-2,.045),shift:[32,90],ids:['dsb51','035'],title:'Pressure loading',view:'underside',
 text:'The skin was depressed between supports. A pressure wave can travel around the nose. The two lines mark the station limits of the recovered right panel, not a measured blast footprint.'},
 failure:{name:'Fractures',layer:'fracture',tint:coral,pos:()=>shell(view[1]>0?7.5:8.2,view[1]>0?-1.50:1.64,.043),shift:[48,86],ids:['fig67','dsb51'],title:'Forward structural failure',view:'wide',
 text:'The pressure shell was breached. Fractures near floor level and around station 655 preceded separation of the forward structure. The traces include edges of recovered parts. The first crack and exact timing are unresolved.'},
 station:{name:'STA 655',layer:'fracture',tint:coral,pos:()=>shell(station(655),view[1]>0?-.66:.66,.05),shift:[32,-69],ids:['fig67'],title:'Circumferential failure',view:'wide',
 text:'The mapped fractures at station 655 indicate complete separation of the part ahead of it. The remaining forward section later separated in the region of stations 888–930.'}
}
let cam,control=0,choice=4,trace=1,photoId,highlight=-1,showMarks=true,mag=1,current='',moving=false
let pendingFrame=0,settle=0,playStart=0,animation=0
const mobile=matchMedia('(max-width:630px)')
function positionInspector(){
  const el=$('aside')
  ;(mobile.matches?$('#scene'):$('.stage')).append(el)
}
positionInspector()
mobile.addEventListener('change',positionInspector)
function toggle(b,on){b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on))}
function refresh(geometry=true){
  if(geometry)baseReady=false
  if(!pendingFrame)pendingFrame=requestAnimationFrame(()=>{pendingFrame=0;if(baseReady)decorate();else draw()})
}
function move(){
  moving=true
  clearTimeout(settle);settle=setTimeout(()=>{moving=false;refresh()},120)
  refresh()
}
const cameras={
 home:[-17,14,[5.26,-.52,1.42],13.1,10.75],
 wide:[-9,11,[10.15,-.31,.97],26.2,12.4],
 left:[0,0,[4.2,-.2,1.04],12.7,10.7],
 right:[180,0,[4.4,0,1.02],12.9,10.4],
 top:[0,90,[4.6,-.62,.7],13.9,11.4],
 front:[-90,0,[2.5,-.62,.7],11.9,10.9],
 detail:[-12,10,[2.5,-1.45,1.14],4.2,3.9],
 underside:[-157,-25,[4.9,.4,.41],12.6,10.6]
}
function setView(v='home',instant=false){
  const [az,el,center,span,height]=photographic&&v==='home'?[-11,10,[2.65,-1.33,.62],6.7,5.8]:recording&&v==='home'?audioCamera():tracking&&v==='home'?[-9,11,[2.85,-1.16,2.14],12.3,12]:
    tracking&&v==='cluster'?[-34,21,add(fitNow().point,[.21,0,.015]),1.58,1.42]:cameras[v]
  if(v==='cluster'){trace=1;stop();$('#trace').value=100;$('#trace').setAttribute('aria-valuetext','8.5 metres')}
  $('#near').textContent=v==='cluster'?'Cockpit':'Inspect fit'
  const target={az,el,center,span,height,zoom:1,pan:[0,0]}
  $('#view').value=v
  cancelAnimationFrame(animation)
  if(!cam||instant||matchMedia('(prefers-reduced-motion: reduce)').matches){
    cam=target;refresh();return
  }
  const from=cam,begin=performance.now(),turn=((az-from.az)%360+540)%360-180
  function animate(now){
    const t=clamp((now-begin)/475,0,1),u=t*t*(3-2*t)
    cam={az:from.az+turn*u,el:mix(from.el,el,u),center:lerp(from.center,center,u),span:mix(from.span,span,u),height:mix(from.height,height,u),zoom:mix(from.zoom,1,u),pan:lerp(from.pan,[0,0],u)}
    if(t<1){move();animation=requestAnimationFrame(animate)}
    else{cam=target;moving=false;refresh()}
  }
  animation=requestAnimationFrame(animate)
}
function getSVG(overlay,large=false){
  const [,w,h,,,,data]=pics[photoId]
  let annotations=''
  if(data&&overlay){
    annotations=data.map((p,i)=>Array.isArray(p[0])?
      '<line x1="'+p[0][0]+'" x2="'+p[1][0]+'" y1="'+p[0][1]+'" y2="'+p[1][1]+'" stroke="#08ecff" stroke-width="3" stroke-dasharray="10 5"/>':
      '<circle data-point="'+i+'" cx="'+p[0]+'" cy="'+p[1]+'" r="'+(large?13:16)+'" fill="#fb913c22" stroke="#ffaf56" stroke-width="'+(large?2.4:4)+'" style="cursor:pointer"/>').join('')
  }
  if(overlay&&tracking&&photoId==='023')annotations=scanOverlay()
  if(overlay&&tracking&&photoId==='010')annotations=shapeOverlay()
  if(overlay&&!tracking&&photoId==='023'){
    annotations+=twoView.centres.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="14" fill="none" stroke="#ffb757" stroke-width="4"/><circle cx="'+x+'" cy="'+y+'" r="3" fill="#ffb757"/>').join('')
  }
  return '<svg viewBox="0 0 '+w+' '+h+'" xmlns="http://www.w3.org/2000/svg"><image width="'+w+'" height="'+h+'" href="'+photos[photoId]+'"/>'+annotations+'</svg>'
}
function source(id){
  const p=pics[id]
  return link(p[3].startsWith('NLR')?'nlr':'dsb',p[4],p[3])
}
function setPhoto(id){
  highlight=-1;photoId=id
  const p=pics[id]
  $('#photo').innerHTML=getSVG(true)+'<span class="expand">Enlarge ⤢</span>'
  $('.credit').innerHTML=source(id)+' · '+(id==='023'?'Amber rings show the two-view fit':p[6]?(id==='022'||id==='026'?'Cyan traces added':'Select a circle to locate it'):'Source image')
  if(tracking){
    $('.credit').innerHTML=source(id)
    $('#finding').innerHTML='<p>'+traceCaption(id)+'</p>'
  }
  all('[data-pic]').forEach(b=>toggle(b,b.dataset.pic===id))
  refresh()
}
function selectPoint(e){
  const i=e.target.dataset.point
  if(i===undefined)return false
  highlight=Number(i)+(photoId==='008'?panel.length:0)
  all('#photo circle').forEach(c=>c.setAttribute('fill',c.dataset.point===i?'white':'#fb913c22'))
  if($('#viewer').open)$('#viewer').close()
  const point=[...panel,...pane][highlight]
  if(!layers.evidence){layers.evidence=true;update()}
  if(!visible(point))setView("detail")
  refresh()
  return true
}
function showImage(){
  const [title,w,h,c,page,info,marks]=pics[photoId]
  $('#photoTitle').textContent=c
  $('#zoomPhoto').innerHTML=getSVG(showMarks,true)
  const svg=$('#zoomPhoto svg')
  svg.style.width=svg.style.height=mag*100+'%'
  $('#bigger').textContent=mag===1?'Zoom +':'Fit'
  $('#overlay').hidden=!marks
  $('#overlay').textContent=showMarks?'Hide marks':'Show marks'
  $('#scanSelect').hidden=!(tracking&&photoId==='023')
  $('#caption').innerHTML='<p>'+(tracking?traceCaption(photoId):info)+'</p>'+source(photoId)
}
$('#photo').onclick=e=>{
  if(selectPoint(e))return
  showMarks=true;mag=1;showImage();$('#viewer').showModal()
}
$('#overlay').onclick=()=>{showMarks=!showMarks;showImage()}
$('#bigger').onclick=()=>{mag=mag===1?2.4:1;showImage()}
$('#zoomPhoto').onclick=selectPoint
$('#reader').innerHTML=photoNotes
$('#notes').onclick=()=>{$('#reader').innerHTML=photographic?photoNotes:pastNotes;$('#method').showModal();$('#method').scrollTop=0}
all('[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close())
function closeInspector(){
  $('#readout').hidden=!tracking
  current='';highlight=-1;$('aside').hidden=true;$('#archive').textContent='Photos'
  all('.pin').forEach(b=>toggle(b,false))
  refresh(false)
}
function inspect(key){
  current=key
  const s=sites[key]
  if(s.layer&&!layers[s.layer])layers[s.layer]=true
  $('#readout').hidden=true
  $('aside').hidden=false
  $('#catalog').value=key
  $('.tag').textContent=key==='origin'?'Model comparison':'Photographic evidence'
  $('#headline').textContent=s.title
  $('.photos').innerHTML=s.ids.length===1?'':s.ids.map(id=>'<button data-pic="'+id+'">'+pics[id][0]+'</button>').join('')
  all('[data-pic]').forEach(b=>b.onclick=()=>setPhoto(b.dataset.pic))
  $('#finding').innerHTML='<p>'+s.text+'</p>'
  if(key==='origin')$('#finding').innerHTML+='<p id="coord"></p>'
  setPhoto(key==='origin'&&choice!==4?'025':s.ids[0])
  $('aside').scrollTop=0
  all('.pin').forEach(b=>toggle(b,b.id==='pin-'+key))
  update()
}
$('#pins').innerHTML=Object.entries(sites).map(([key,s])=>'<button hidden class="pin" id="pin-'+key+'" style="--tint:'+s.tint+'" data-site="'+key+'">'+s.name+'</button>').join('')
$('#catalog').innerHTML=Object.entries(sites).map(([key,s])=>'<option value="'+key+'">'+s.name+'</option>').join('')
$('#estimate').innerHTML=models.map(([name],i)=>'<option value="'+i+'">'+name+'</option>').join('')
$('#estimate').value=choice
all('.pin').forEach(b=>b.onclick=()=>inspect(b.dataset.site))
$('#catalog').onchange=e=>inspect(e.target.value)
$('#origin').onclick=()=>inspect('origin')
$('#close').onclick=closeInspector
$('#archive').onclick=()=>current?closeInspector():inspect(tracking?'scan':'skin')
$('#focus').onclick=()=>{
  const s=sites[current]
  layers[s.layer]=true;layers.labels=true
  setView(s.view);update()
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!document.querySelector('dialog[open]'))closeInspector()
})
$('#layers').innerHTML=layerInfo.map(([id,title,tint])=>'<button class="layer" style="--tint:'+tint+'" data-layer="'+id+'">'+title+'</button>').join('')
function update(){
  all('.layer').forEach(b=>toggle(b,layers[b.dataset.layer]))
  $('#archive').textContent=current?'Close':'Photos'
  if(photographic){showPhotoPair();refresh();return}
  if(recording){updateRecorder();refresh();return}
  if(tracking){updateTracks();refresh();return}
  const [name]=models[choice], [x,y,z]=sourcePosition(), n=countClear(checks[choice][control])
  $('#summary').innerHTML='<b>'+n+' / 36</b> clear paths'+(control?' · Mirror test':' · '+name+' fit')
  $('#pin-origin').textContent=control?'Mirror test':name+' estimate'
  $('#test option').textContent=choice===4?'Two-view fit':'Published fit'
  if(current==='origin'&&$('#coord')){
    $('#coord').previousElementSibling.textContent=choice===4?'The two-view fit uses six projected lines in each scan view. The amber rings mark the fitted origin. The camera calibration is approximate.':sites.origin.text
    $('#coord').innerHTML=(control?'Mirrored control. ':'')+name+' · '+Math.abs(y).toFixed(1)+' m '+(y<0?'left':'right')+', '+Math.abs(z).toFixed(1)+' m '+(z<0?'below':'above')+' the nose tip, '+(x?(-x).toFixed(choice===4?1:2)+' m ahead.':'at its station.')+' '+(choice===4?link('nlr',27,'Input figure'):link('dsb',142,'DSB Table 20'))
  }
  $('.note').textContent=control?'Mirror test only. Hollow marks are blocked by the shell.':'Possible paths only. The slider traces distance along each line, not elapsed time.'
  if(choice===4&&!control)$('.note').textContent='Two-view estimate · 0.9 m ahead, 4.5 m left, 5.3 m up from the nose tip. Paths are illustrative.'
  refresh()
}
all('[data-layer]').forEach(b=>b.onclick=()=>{
  const k=b.dataset.layer
  layers[k]=!layers[k]
  if(k==='paths'&&!layers.paths)stop()
  update()
})
function choose(i){
  choice=i;$('#estimate').value=i;layers.paths=true
  if(current==='origin')setPhoto(choice===4?'023':'025')
  update()
}
$('#estimate').onchange=e=>choose(+e.target.value)
$('#test').onchange=e=>{control=+e.target.value;choose(choice)}
$('#view').onchange=e=>setView(e.target.value)
$('#reset').onclick=()=>{highlight=-1;setView()}
let playback=0
function stop(){cancelAnimationFrame(playback);playStart=0;$('#play').innerHTML='▶ &nbsp;Trace back'}
function play(now){
  if(!playStart)return
  trace=clamp((now-playStart)/3200,0,1)
  $('#trace').value=Math.round(trace*100)
  if(tracking)$('#trace').setAttribute('aria-valuetext',(trace*extent).toFixed(1)+' metres')
  refresh(false)
  if(trace<1)playback=requestAnimationFrame(play);else stop()
}
$('#play').onclick=()=>{
  if(playStart){stop();return}
  if(!layers.paths){layers.paths=true;update()}
  if(trace===1)trace=0
  playStart=performance.now()-trace*3200
  $('#play').innerHTML='Ⅱ &nbsp; Pause'
  playback=requestAnimationFrame(play)
}
$('#trace').oninput=e=>{
  stop();trace=Number(e.target.value)/100
  if(tracking)$('#trace').setAttribute('aria-valuetext',(trace*extent).toFixed(1)+' metres')
  if(!layers.paths){layers.paths=true;update()}
  refresh(false)
}
function zoom(k,x=cw*.5,y=ch*.51){
  cancelAnimationFrame(animation)
  const next=clamp(cam.zoom*k,.32,8),r=next/cam.zoom
  cam.pan=add(mul(cam.pan,r),mul([x-cw*.5,y-ch*.51],1-r))
  cam.zoom=next;move()
}
$('#plus').onclick=()=>zoom(1.3);$('#minus').onclick=()=>zoom(1/1.3)
function orbit(dx,dy){
  cancelAnimationFrame(animation)
  cam.az+=dx*.34;cam.el=clamp(cam.el+dy*.34,-90,90)
  $('#view').value='free';$('#near').textContent='Inspect fit';move()
}
function hit(x,y){
  let nearest,dist=11
  for(const h of hits){
    const d=Math.hypot(h[0][0]-x,h[0][1]-y)
    if(d<dist){nearest=h;dist=d}
  }
  return nearest
}
function pick(x,y){
  const found=hit(x,y)
  if(!found){if(current)closeInspector();return}
  const [,type,id]=found
  if(type==='feature')selectFeature(id)
  if(type==='mic')openRecord(id)
  if(type==='axis')chooseAxis(id===selectedAxis?-1:id)
  if(type==='cluster')setView('cluster')
  if(type==='estimate'){if(id===choice)inspect('origin');else choose(id)}
  if(type==='site')inspect(id)
  if(type==='point'){
    const onPane=id>=panel.length
    inspect(onPane?'pane':'skin')
    selectPoint({target:{dataset:{point:String(onPane?id-panel.length:id)}}})
  }
}
let start=null
const pointers=new Map()
canvas.onpointerdown=e=>{
  cancelAnimationFrame(animation)
  canvas.setPointerCapture(e.pointerId)
  start=pointers.size||e.button!==0?null:[e.clientX,e.clientY]
  pointers.set(e.pointerId,[e.clientX,e.clientY])
}
canvas.onpointerup=e=>{
  canvas.style.cursor='grab'
  if(start&&Math.hypot(e.clientX-start[0],e.clientY-start[1])<5)pick(e.offsetX,e.offsetY)
  pointers.delete(e.pointerId);start=null
}
canvas.onlostpointercapture=e=>pointers.delete(e.pointerId)
canvas.onpointermove=e=>{
  const p=pointers.get(e.pointerId)
  if(!p){canvas.style.cursor=hit(e.offsetX,e.offsetY)?'pointer':'grab';return}
  const q=[e.clientX,e.clientY],[dx,dy]=sub(q,p)
  if(start&&Math.hypot(...sub(q,start))<4)return
  start=null;canvas.style.cursor='grabbing'
  if(pointers.size===2){
    const other=[...pointers.values()].find(a=>a!==p)
    const box=canvas.getBoundingClientRect()
    zoom(Math.hypot(...sub(q,other))/Math.max(1,Math.hypot(...sub(p,other))),(p[0]+other[0])/2-box.left,(p[1]+other[1])/2-box.top)
    cam.pan=add(cam.pan,[dx/2,dy/2])
  }else if(e.shiftKey||e.buttons===2){cam.pan=add(cam.pan,[dx,dy]);move()}
  else orbit(-dx,dy)
  pointers.set(e.pointerId,q)
}
canvas.oncontextmenu=e=>e.preventDefault()
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0012),e.offsetX,e.offsetY)},{passive:false})
canvas.onkeydown=e=>{
  const op={ArrowLeft:()=>orbit(-20,0),ArrowRight:()=>orbit(20,0),ArrowUp:()=>orbit(0,20),ArrowDown:()=>orbit(0,-20),'+':()=>zoom(1.25),'=':()=>zoom(1.25),'-':()=>zoom(.8),Home:()=>setView()}[e.key]
  if(op){op();e.preventDefault()}
}
initPhotographs()
initTracks()
initIssues()
initLayerStudy()
new ResizeObserver(()=>refresh()).observe(canvas)
