function detail(c,w,h,i,d=2){
 fill(c,w,h)
 const im=images[i]
 if(!im)return
 if(i===1){
  const [a,b]=rotate.map(x=>x*rad)
  function turn(p){
   const [x,y,z]=p,u=x*cos(a)-z*sin(a),z1=z*cos(a)+x*sin(a)
   return [u,y*cos(b)-z1*sin(b),-(z1*cos(b)+y*sin(b))]
  }
  const v=panel.map(turn),[center,size]=rect(v),s=min((w-16)/size[0],(h-15)/size[1])
  const uv=q=>[(q[0]-center[0])*s+w/2,(q[1]-center[1])*s+h/2,q[2]]
  const pix=v.map(q=>{const [x,y,z]=uv(q);return [x*d,y*d,z]})
  c.drawImage(raster(Math.round(w*d),Math.round(h*d),pix,triangles,null,texture),0,0,w,h)
  if(show){
   const q=DATA.field.flat().map(p=>uv(turn(p))),[ctr,sz]=rect(q)
   mark(c,ctr,max(9,Math.hypot(...sz)*.64),gold)
  }
 }else{
  const [x,y,W,H]=DATA.corners[i===0?0:1]
  const s=i===2?min(w/W,h/H):min(w/W*1.11,h/H*1.09)
  const dx=(w-W*s)/2,dy=(h-H*s)/2
  c.drawImage(im,dx,dy,W*s,H*s)
  const xy=([u,v])=>[dx+s*(u+.5-x),dy+s*(v+.5-y)]
  if(show&&i===0){
   const q=DATA.left.map(xy)
   mark(c,rect(q)[0],max(9,s*40))
  }
  if(show&&i===2){
   const fs=clamp(w/26,10,17)
   DATA.ends.forEach((ends,k)=>{
    const arr=ends.map(xy),[x,y]=mid(...arr)
    path(c,arr,'#072128',4);path(c,arr,aqua,1.9)
    const tx=x,ty=y+(k===1?34:-32)*s
    c.shadowColor=ink;c.shadowBlur=3
    const t=['P10','Lower','P11'][k]
    c.font='bold '+fs+'px Lato,system-ui,sans-serif';c.textAlign='center';c.strokeStyle='#071b26';c.lineWidth=3;c.strokeText(t,tx,ty)
    label(c,t,tx,ty,aqua,fs,'center',700);c.shadowBlur=0
   })
   const p=DATA.pale.map(xy);path(c,p,'#241704',3.6);path(c,p,gold,2)
  }
 }
}
function poster(d){
 const w=1440,h=1134,g=paper(w*d,h*d),c=g.getContext('2d')
 c.scale(d,d);c.fillStyle='#091622';c.fillRect(0,0,w,h)
 function tile(x,y,b,k,fn){
  c.save();c.beginPath();c.rect(x,y,b,k);c.clip();c.translate(x,y);fn(b,k);c.restore()
 }
 tile(0,0,w,694,(a,b)=>plane(c,a,b,1.6*d))
 path(c,[[0,694],[w,694]],'#355063')
 const captions=['Mounted cockpit','Recovered panel','Openings below the sill']
 const notes=['H03   /   Bloomberg','J010   /   Field mesh','J007   /   Photo detail']
 for(let i=0;i<3;i++){
  const x=22+i*470
  label(c,'0'+(i+1),x,734,gold,16)
  label(c,captions[i],x+34,734,text,21)
  tile(x,750,454,244,(a,b)=>detail(c,a,b,i,d))
  label(c,notes[i],x,1018,subtle,16)
 }
 path(c,[[22,1042],[1418,1042]],'#355063')
 label(c,'The ring locates the study area. The detached panel has no exact in-flight placement.',23,1074,text,19)
 label(c,'Teal spans lie 44–47° from the row of round marks. The gold stripe beside P11 has no verified second strike.',23,1103,subtle,18)
 label(c,'FIELD PHOTOS',1415,1073,subtle,13,'right')
 label(c,'Jeroen Akkermans   /   23 July 2014',1415,1101,text,16,'right')
 return g
}
// Interactive controls
const $=id=>document.getElementById(id)
function draw(id,fn,quick=false){
 const node=$(id),w=node.clientWidth,h=node.clientHeight
 if(!w||!h)return
 const d=quick?1:min(max(2,window.devicePixelRatio||1),3,2420/w)
 node.width=Math.round(w*d);node.height=Math.round(h*d)
 const c=node.getContext('2d');c.scale(d,d)
 fn(c,w,h,d)
}
function magnify(quick=false){
 draw('enlarge',(c,w,h,d)=>plane(c,w,h,d,true),quick)
}
function scan(redraw=true){
 const rows=visibleReadings()
 $('station').value=station
 $('spread').textContent='At '+signed(station)+'  ·  width '+widthAt(rows,station).toFixed(2)+' spacings'
 draw('sectionPlot',drawCrossing)
 if(redraw&&nearLines&&!fitLines)draw('plane',plane)
}
function main(quick=false){
 const fit=mode==='origin',depthView=mode==='depth'
 $('gapTools').hidden=mode!=='gap'
 if(mode==='gap'){
  $('skinFit').setAttribute('aria-pressed',String(alternate===2))
  $('initialFit').setAttribute('aria-pressed',String(!alternate))
  $('otherFit').setAttribute('aria-pressed',String(alternate===1))
  $('gapRead').textContent=alternate===2?'Contact is imposed on the reference skin. The side fit predicts the three withheld openings within 2.3 px in H03. It disagrees with both front views. The chart below shows the original fit and 25 earlier alternatives.':alternate?'Omitting the nose point in the 1997 photograph moves the group inside the shell. All 12 axes then cross it. This is a sensitivity test.':'Gold measures the shortest distance from the opening group to the modeled skin. The closest of the 12 extended axes still misses the skin by 14.5 cm.'
  draw('gapChart',gapSummary)
 }
 $('compare').hidden=mode!=='all'
 if(mode==='all'){
  $('swapScale').textContent=nearLines?'Full aircraft':'Cockpit close-up'
  $('commonDepth').hidden=!fitLines
  $('trialRead').textContent=trial.toFixed(2)+' m'
  $('lineInfo').textContent=(fitLines?'Each set of paths is forced through its own test point and extended past it. The chart keeps the original axes for comparison.':'The 12 axes touch the skin by construction. Each color measures the same three openings. The new placement uses the side photo and conflicts with both front views.')+(loci?' Dashed lines show the free depth through each adjusted fit.':'')
  scan(false)
 }
 $('paired').hidden=mode!=='shared'
 if(mode==='shared'){
  $('metres').textContent=(trial>0?'+':'')+trial.toFixed(2)+' m'
  $('offset').textContent='From the opening group, '+positionText()+'.'
  $('checksLabel').hidden=!!choice
  magnify(quick)
 }
 $('originTools').hidden=!fit
 $('depthTools').hidden=!depthView
 $('out').hidden=$('in').hidden=fit
 $('limit').textContent=' ±'+allowance.toFixed(2)+'°'
 $('plane').style.cursor=fit?'default':'grab'
 draw('plane',fit?originPlot:depthView?depthPlot:plane,quick)
 for(const id in angles)$(id).setAttribute('aria-pressed',String(id===mode))
 $('explain').textContent=mode==='gap'?
 'Drag to orbit. Toggle Field mesh to see the opening axes against the bare shell. The guides stay visible through the panel. The skin constraint applies locally at the openings, and the torn edges can still extend through the model.':mode==='all'?
 'Drag the plane to rotate it. Move the white cross-section to measure the distance between the outermost lines. The chart enlarges that distance. A spacing is the typical gap between adjacent round marks. The plane fit is provisional and depth is unknown.':mode==='shared'?
 'Drag either view to orbit. The openings are placed on the skin by construction using the side photograph. The front views conflict with this placement. The seven checks omit one window corner at a time. All paths and source positions are hypothetical.':
 fit?
 'If the long axes follow projected paths, the tips favor the P10 side (−) and the rims favor the P11 side (+). White minimizes squared misses. Gold marks the smallest rotations for a common point and shades the area allowed by the slider. Units are gaps between round marks. The vertical scale is enlarged. Depth is unknown.':
 depthView?'Drag to orbit. Move the gold point along the dashed line. Every depth gives the same −41.0 projection with the adjusted tip axes. White marks zero depth. Teal lines are hypothetical and drawn through the mesh. The slider limits are for display only.':mode==='nose'?
 'Teal traces the measured window rims. The mounted cockpit fit uses the right-side windows. Changing one landmark moved a fitted corner by up to 31 cm.':
 'Drag to orbit. The ring locates the cockpit region. The field panel below has no exact in-flight placement. The lines span 44–47° from the row of round marks on the panel. They give no direction of travel.'
 $('plane').setAttribute('aria-label',fit?$('explain').textContent+' '+rangesText(feasible(DATA.series[reading].lines,allowance)):$('explain').textContent)
}
function panels(){
 for(const [i,id] of ['mounted','field','closeup'].entries())draw(id,(c,w,h,d)=>detail(c,w,h,i,d))
}
function preset(id){
 mode=id;orbit=angles[id].slice();zoom=1;main()
}
for(const key of Object.keys(angles))$(key).onclick=()=>preset(key)
$('in').onclick=()=>{zoom=min(zoom*1.25,3);main()}
$('out').onclick=()=>{zoom=max(.65,zoom/1.25);main()}
$('marks').onchange=()=>{show=$('marks').checked;main();panels()}
$('measure').onchange=()=>{choice=$('basisChoice').selectedIndex=reading=$('measure').selectedIndex;main()}
$('turn').oninput=()=>{allowance=+$('turn').value;main()}
$('depthSlider').oninput=()=>{depth=+$('depthSlider').value;main()}
$('standOff').oninput=()=>{trial=+$('standOff').value;$('allDepth').value=trial;main(true)}
$('standOff').onchange=()=>main()
$('basisChoice').onchange=()=>{reading=$('measure').selectedIndex=choice=$('basisChoice').selectedIndex;main()}
$('shifts').onchange=()=>{scatter=$('shifts').checked;magnify()}
$('skinFit').onclick=()=>{alternate=2;main()}
$('inspect').onclick=()=>{alternate=2;preset('gap')}
$('initialFit').onclick=()=>{alternate=0;main()}
$('otherFit').onclick=()=>{alternate=1;main()}
$('edgeView').onclick=()=>preset('gap')
$('faceView').onclick=()=>{orbit=[-23,13];zoom=1;main()}
$('piece').onchange=()=>{showPiece=$('piece').checked;main()}
$('extensions').onchange=()=>{drawAxes=$('extensions').checked;main()}
function restoreSeries(){
 groupOn=groupOn.map((_,i)=>$('g'+i).checked=true)
 opening=-1;$('holePick').selectedIndex=0
}
for(let g=0;g<4;g++)$('g'+g).onchange=()=>{
 groupOn[g]=$('g'+g).checked
 if(!groupOn.some(Boolean))groupOn[g]=$('g'+g).checked=true
 main()
}
$('holePick').onchange=()=>{opening=$('holePick').selectedIndex-1;main()}
$('extensionMode').onchange=()=>{fitLines=$('extensionMode').selectedIndex===1;main()}
$('normals').onchange=()=>{loci=$('normals').checked;main()}
$('allDepth').oninput=()=>{trial=+$('allDepth').value;$('standOff').value=trial;main(true)}
$('allDepth').onchange=()=>main()
$('swapScale').onclick=()=>{nearLines=!nearLines;orbit=nearLines?[-34,16]:angles.all.slice();zoom=1;main()}
$('station').oninput=()=>{station=+$('station').value;scan()}
$('atTips').onclick=()=>{station=DATA.series[0].point[0];scan()}
$('atZero').onclick=()=>{station=0;scan()}
$('atMin').onclick=()=>{restoreSeries();station=DATA.narrowest;main()}
function moveSection(e){
 const box=$('sectionPlot').getBoundingClientRect()
 station=clamp(110*(e.clientX-box.left-17)/(box.width-34)-55,-55,55)
 scan()
}
$('sectionPlot').onpointerdown=e=>{$('sectionPlot').setPointerCapture(e.pointerId);moveSection(e)}
$('sectionPlot').onpointermove=e=>{if(e.buttons)moveSection(e)}
const contactStart=document.body.dataset.start==='contact'
const first=contactStart?'gap':document.body.dataset.start||'all'
alternate=first==='gap'&&!contactStart?0:2
$('reset').onclick=()=>{
 alternate=first==='gap'&&!contactStart?0:2;showPiece=$('piece').checked=drawAxes=$('extensions').checked=true
 restoreSeries();loci=$('normals').checked=fitLines=nearLines=false
 $('extensionMode').selectedIndex=0;$('allDepth').value=1;station=DATA.series[0].point[0]
 rotate=[-6,5];show=$('marks').checked=true;reading=$('measure').selectedIndex=0;allowance=$('turn').value=1;depth=$('depthSlider').value=12
 trial=$('standOff').value=1;choice=$('basisChoice').selectedIndex=0;scatter=$('shifts').checked=false;closeOrbit=[-22,82]
 preset(first);panels()
}
function bind(id){
 const node=$(id)
 let drag=null,frame=0
 function turn(x,y,quick=false){
  if(id==='enlarge'){
   closeOrbit=[closeOrbit[0]+x,clamp(closeOrbit[1]+y,-89,90)];magnify(quick)
  }else if(id==='field'){
   rotate=[rotate[0]+x,clamp(rotate[1]+y,-85,85)]
   draw(id,(c,w,h,d)=>detail(c,w,h,1,d),quick)
  }else if(mode!=='origin'){
   orbit=[orbit[0]+x,clamp(orbit[1]+y,-89,90)];main(quick)
  }
 }
 node.onpointerdown=e=>{node.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY]}
 node.onpointermove=e=>{
  if(!drag||frame)return
  frame=requestAnimationFrame(()=>{frame=0;if(!drag)return;turn((drag[0]-e.clientX)*.42,(e.clientY-drag[1])*.35,true);drag=[e.clientX,e.clientY]})
 }
 node.onpointerup=node.onpointercancel=node.onlostpointercapture=()=>{if(drag){drag=null;turn(0,0)}}
 node.onkeydown=e=>{
  const v={ArrowRight:[-6,0],ArrowLeft:[6,0],ArrowUp:[0,6],ArrowDown:[0,-6]}[e.key]
  if(v){e.preventDefault();turn(...v)}
 }
}
bind('plane');bind('field');bind('enlarge')
window.addEventListener('resize',()=>{main();panels()})
preset(first)
Promise.all(DATA.pics.map(b=>new Promise((ok,err)=>{const img=new Image();img.onload=()=>ok(img);img.onerror=err;img.src='data:image/webp;base64,'+b}))).then(list=>{setup(list);panels();if(mode==='depth'||mode==='gap')main()})
