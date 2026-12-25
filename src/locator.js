// Each new opening has three independently drawn photo contours and a trial placement.
const extraIDs=DATA.holes.slice(3).map(h=>h.id)
const extraNames=['Upper opening','Broad upper notch','Vertical opening','Jagged neighbour','Paint boundary','Red panel']
const notes=[
 'The dark area narrows in the oblique photo. The bright material along its left side becomes more prominent.',
 'The broad opening includes the grey area below the dark upper band. Its boundary agrees best across these three views.',
 'A narrow strand crosses the opening in all three views. The outline follows the rim around it.',
 'A bright lip interrupts the lower edge. The round mark immediately below is excluded.',
 'The opening straddles the paint boundary. Much less dark area remains visible from the side.',
 'A bright strip appears along the lower edge from the side. This opening has the largest centre mismatch in J015.'
]
let predicted=false
for(const item of DATA.holes.slice(3))for(const photo of item.images)names[photo.n]=photo.v+' · '+item.id
const imageList=()=>DATA.holes[hole].images?.map(p=>p.n)||[3,2]
const stops=[0,100,150,200]
const holeNames=['P10','Below P10','P11',...extraIDs],keys=['p10','below','p11',...extraIDs.map(s=>s.toLowerCase())]
const pinButtons=['pin10','pinBelow','pin11',...extraIDs.map(id=>'pin'+id)].map(get)
let finding=false,hole=0,distance=100,shownPhoto=3,markPhoto=true,targets=[],mini=null,miniBox=null
const locViews=['Aircraft','Cockpit','All nine','Detail']
function leaveLocator(){
 finding=false
 get('prev').textContent='← Back'
 get('zoomrow').hidden=true
 get('pinSmall').innerHTML=''
 pinButtons.forEach(b=>b.setAttribute('aria-pressed','false'))
}
function paintPhoto(){
 const rearPhoto=!finding&&step===9&&shownPhoto===10
 const ext=finding&&DATA.holes[hole].images?.find(q=>q.n===shownPhoto)
 const show=rearPhoto||finding&&imageList().includes(shownPhoto)
 get('photoCheck').hidden=!ext
 get('projectRim').hidden=!ext?.pred||!markPhoto
 get('projectRim').textContent=predicted?'Hide projection':'Compare projection'
 if(ext)get('photoCheck').textContent=(markPhoto?'Gold marks the traced outline. ':'')+(ext.pred?(predicted&&markPhoto?'Dashed teal projects J007 onto this view. ':'')+'The two areas overlap by '+ext.overlap+'% of their union.':'J007 supplies the trial outline on the aircraft. Select J012 or J015 to compare it.')
 get('clearMark').hidden=!show
 get('clearMark').textContent=markPhoto?'Hide mark':'Show mark'
 if(rearPhoto&&markPhoto)rearPhotoGuide('pinLarge')
 else if(show&&markPhoto)tracePhoto('pinLarge',shownPhoto)
 else get('pinLarge').innerHTML=''
}
function rearPhotoGuide(id){
 const svg=get(id)
 svg.setAttribute('viewBox','0 0 310 270')
 svg.innerHTML=DATA.rear.photo.map(([x,y],i)=>variant!==2&&i!==variant?'':'<g fill="none" transform="translate('+x+' '+y+')"><circle r="12" stroke="#081a27" stroke-width="5"/><circle r="12" stroke="'+(i?aqua:gold)+'" stroke-width="2"/></g>').join('')
}
get('projectRim').onclick=()=>{predicted=!predicted;paintPhoto()}
function tracePhoto(id,n){
 const svg=get(id),source=DATA.holes[hole],mounted=n===2
 if(source.images){
  const {w,h,ring,pred}=source.images.find(p=>p.n===n)
  const line=(points,color,width,extra='')=>'<polygon fill="none" stroke-linejoin="round" stroke="'+color+'" stroke-width="'+width+'" '+extra+' points="'+points.map(([x,y])=>(x+.5)+','+(y+.5)).join(' ')+'"/>'
  svg.setAttribute('viewBox','0 0 '+w+' '+h)
  svg.innerHTML=line(ring,ink,2.2)+line(ring,gold,1.15)+(pred&&predicted&&id==='pinLarge'?line(pred,aqua,1.3,'stroke-dasharray="3 2"'):'')
  return
 }
 const [w,h]=mounted?[785,536]:[606,364]
 const [x,y]=source.mounted
 const shape=mounted?'<circle cx="'+x+'" cy="'+y+'" r="10"':'<polygon points="'+source.photo.map(p=>p.join(',')).join(' ')+'"'
 svg.setAttribute('viewBox','0 0 '+w+' '+h)
 svg.innerHTML='<g fill="none" stroke-linejoin="round">'+shape+' stroke="#081a27" stroke-width="6"/>'+shape+' stroke="#ffca64" stroke-width="3"/>'+(mounted?'<circle cx="'+x+'" cy="'+y+'" r="2" fill="#ffca64"/>':'')+'</g>'
}
get('clearMark').onclick=()=>{markPhoto=!markPhoto;paintPhoto()}
function locateHole(i,reset=false){
 const start=!finding
 if(start)window.scrollTo?.(0,0)
 predicted=false
 hole=i;finding=true;pan=[0,0];mini=null;markPhoto=true
 nav.forEach(b=>b.setAttribute('aria-pressed','false'))
 pinButtons.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
 layout(true)
 get('status').hidden=true
 get('resume').textContent='↩ Resume tour · '+(stop+1)
 get('zoomrow').hidden=false
 get('options').replaceChildren(...locViews.map((name,k)=>btn(name,()=>setDistance(stops[k],true))))
 get('type').textContent='Estimated position · left side'
 get('heading').textContent=holeNames[i]+' · '+['Wide opening','Smaller opening','Narrow slot',...extraNames][i]
 get('what').textContent=['Look below the left cockpit windows. P10 is the wide opening above the smaller mark and forward of the narrow slot.','This smaller opening sits immediately below P10 on the left cockpit panel.','P11 is the narrow opening aft of P10 on the same panel, to the right in J007.',...notes][i]
 get('open').textContent='We traced the opening in J007 and used the side photo H03 to place it on the model’s skin. The front photos give a different fit. The exact position remains uncertain.'
 if(i>=3){
  const [,second,third]=DATA.holes[i].images
  get('open').textContent='Projecting J007 onto the local sheet gives '+second.overlap+'% overlap in J012 and '+third.overlap+'% in J015. '+(i<5?'This trial position overlaps a schematic window guide. The photo shows sheet metal.':'The aircraft position assumes the panel touches the reference shell.')
 }
 const first=imageList()[0]
 get('thumb').src=pics[first];get('thumb').alt='J007 · '+holeNames[i]+' highlighted'
 tracePhoto('pinSmall',first)
 get('caption').textContent='J007 · '+holeNames[i]+' in gold · Jeroen Akkermans'
 setDistance(start||reset?(i>=3?150:100):distance,start||reset)
}
function setDistance(value,reset=false){
 distance=clamp(Math.round(value),0,200)
 if(reset)orbit=distance===0?[-30,17]:[-23,12]
 get('range').value=String(distance)
 Array.from(get('options').children).forEach((b,i)=>b.setAttribute('aria-pressed',String(distance===stops[i])))
 get('prev').disabled=false
 get('prev').textContent=distance>0?'← Wider':'← Overview'
 get('next').textContent=distance<100?'Cockpit →':distance<200?'Detail →':'Photo ↗'
 get('count').textContent=holeNames[hole]
 get('hint').textContent=get('compareFit').checked&&distance>155?'Violet dots omit one window corner each. They show sensitivity to this fit alone.':distance===150?'Select any outline · Gold marks the selected opening · Detail zooms in':distance===200?'Select an opening to locate it · Select the gold outline to inspect the photo':'Drag to rotate · Select the gold marker to move closer · Adjust the slider to zoom'
 queue()
}
get('range').oninput=()=>setDistance(+get('range').value)
get('compareFit').onchange=()=>get('compareFit').checked?setDistance(200,true):setDistance(distance)
pinButtons.forEach((b,i)=>b.onclick=()=>locateHole(i))
const overviewNext=get('next').onclick,overviewPrev=get('prev').onclick
get('next').onclick=()=>!finding?overviewNext():distance===200?get('photo').onclick():setDistance(distance<100?100:200,true)
get('prev').onclick=()=>!finding?overviewPrev():distance===0?select(0):setDistance(distance>150?150:distance>100?100:0,true)
function locationMini(){
 const tile=paper(420,218),c=tile.getContext('2d')
 const saveAngle=orbit;orbit=[-30,17]
 const view=plane(c,420,218,1,false,true,{target:DATA.holes[hole].at,wide:1,scale:span=>min(362/span[0],176/span[1])})
 orbit=saveAngle
 const p=view.project(DATA.holes[hole].at)
 mark(c,p,15,gold);disk(c,p,5,gold)
 return tile
}
function drawLocation(c,w,h,d){
 mode='locate'
 const point=DATA.holes[hole],k=distance/100
 const wideCell=span=>min((w-64)/span[0],(h-84)/span[1])
 const group=distance>=144&&distance<=156
 const spread=max(0,1-abs(distance-150)/50)
 const hideGuides=distance>120&&(distance<180||hole===3||hole===4)
 const camera={target:add(point.at,mul(sub([2.93,-1.75,.15],point.at),spread)),hideGuides,wide:0,scale(span){
  const a=wideCell(span),b=min(w/6.1,(h-80)/3.45),end=min(w/.26,(h-84)/.146)
  const area=min((w-44)/.64,(h-110)/.53)
  const s=k<=1?a*(b/a)**k:k<=1.5?b*(area/b)**(2*k-2):area*(end/area)**(2*k-3)
  this.wide=max(0,1-k)*a/s
  return s
 }}
 const {project,scale}=plane(c,w,h,d,false,true,camera)
 const p=project(point.at),exposed=project.visible(p)
 const detail=group||scale>420
 targets=[]
 if(exposed){
  if(detail){
   for(const i of holeNames.map((_,i)=>i).filter(i=>i!==hole).concat(hole)){
    const r=DATA.holes[i],q=project(r.at)
    if(!project.visible(q))continue
    const poly=r.ring.map(project)
    const col=i===hole?gold:'#89eee2'
    path(c,[...poly,poly[0]],'#071625',4)
    c.fillStyle=i===hole?'#633e12cb':'#0b364cb0';c.fill()
    path(c,[...poly,poly[0]],col,i===hole?2.4:1.3)
    if(group){
     disk(c,q,i===hole?4:2.3,col)
     if(w>480||i===hole){
      const dx=[-42,-39,35,-31,28,-37,36,-37,29][i],dy=[-29,30,27,-24,-26,-28,-29,19,16][i]
      tag(c,w,h,q,holeNames[i],col,dx,dy)
     }
    }else if(scale>900){
     const sz=rect(poly)[1]
     tag(c,w,h,q,holeNames[i],col,i===2?16:-16,(i===1?1:-1)*(sz[1]*.55+26))
    }
    targets.push([q[0],q[1],i,poly])
   }
  }
  if(finding&&get('compareFit').checked)for(const v of point.variants)disk(c,project(v),3.3,'#dfacff')
  if(!group&&scale<=900){
   const r=clamp(scale*.038,12,35)
   mark(c,p,r,gold)
   tag(c,w,h,p,holeNames[hole],gold,p[0]<w/2?64:-64,p[1]>h*.6?-54:54)
  }
  disk(c,p,3.3,gold)
  targets.push([p[0],p[1],hole])
 }else{
  const x=w/2,y=h*.54
  c.fillStyle='#061824ec';c.fillRect(0,y-26,w,52)
  label(c,holeNames[hole]+' is out of sight',x,y-3,gold,14,'center')
  label(c,'Select Reset to face the left cockpit',x,y+15,text,12,'center')
 }
 c.fillStyle='#081724dc';c.fillRect(0,0,w,33);c.fillRect(0,h-31,w,31)
 label(c,holeNames[hole].toUpperCase()+'   /   LEFT COCKPIT',11,22,gold,12)
 if(w>380)label(c,'TRIAL PLACEMENT',w-12,22,subtle,11,'right')
 const length=[10,5,2,1,.5,.2,.1,.05,.02,.01,.005].find(x=>x*scale<w*.21)||.005
 path(c,[[14,h-18],[14,h-12],[14+length*scale,h-12],[14+length*scale,h-18]],subtle,1.5)
 label(c,(length>=1?length+' m':Math.round(length*1000)+' mm'),20+length*scale,h-11,subtle,11)
 label(c,hideGuides?(w<400?'Guides hidden':'Window guides hidden'):detail?'J007 outlines':'Reference shell',w-12,h-11,subtle,11,'right')
 miniBox=null
 if(k>=.62&&k<1.28){
  if(!mini)mini=locationMini()
  const width=min(170,w*.28),height=width*218/420
  miniBox=[w-width-10,h-height-40,width,height]
  c.drawImage(mini,...miniBox);c.strokeStyle='#6c8798';c.lineWidth=1;c.strokeRect(...miniBox)
 }
}
function hitLocation(x,y){
 if(!finding){
  if(miniBox&&x>=miniBox[0]&&x<=miniBox[0]+miniBox[2]&&y>=miniBox[1]&&y<=miniBox[1]+miniBox[3])return choose(step===7?3:0)
  const hit=targets.map(([u,v,i])=>[Math.hypot(u-x,v-y),i]).sort((a,b)=>a[0]-b[0])[0]
  if(hit&&hit[0]<40){const saved=distance;locateHole(hit[1]);setDistance(saved)}
  return
 }
 if(miniBox&&x>=miniBox[0]&&x<=miniBox[0]+miniBox[2]&&y>=miniBox[1]&&y<=miniBox[1]+miniBox[3])return setDistance(0,true)
 for(const [,,i,poly] of targets){
  if(!poly)continue
  let inside=false
  for(let j=0,l=poly.length-1;j<poly.length;l=j++){
   const [u,v]=poly[j],[a,b]=poly[l]
   if((v>y)!==(b>y)&&x<u+(a-u)*(y-v)/(b-v))inside=!inside
  }
  if(inside)return i===hole?get('next').onclick():locateHole(i)
 }
 const candidates=targets.map(([u,v,i])=>[Math.hypot(u-x,v-y),i]).sort((a,b)=>a[0]-b[0])
 if(candidates.length&&candidates[0][0]<35){
  const i=candidates[0][1]
  if(i!==hole&&distance>=144)locateHole(i)
  else get('next').onclick()
 }
}
function fromHash(){
 const key=(window.location?.hash?.slice(1)||document.body?.dataset?.start||'').toLowerCase()
 const i=keys.indexOf(key)
 if(i>=0)locateHole(i,true)
 else select(max(0,slugs.indexOf(key)))
}
window.addEventListener('hashchange',fromHash)
fromHash()
