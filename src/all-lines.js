// Dashed depth loci, measured panel-plane axes and artificially converged
// trial paths are distinct constructions. The chart always uses the first
// two coordinates of the unaltered panel readings.
const palette=['#57f4ce','#ffb45f','#80b6ff','#ff86ae'],setNames=['Tips','J007','J012','J015']
let groupOn=[true,true,true,true],opening=-1,nearLines=false,fitLines=false,loci=false,station=DATA.series[0].point[0]
function visibleReadings(){
 return DATA.drawing.flatMap((group,g)=>groupOn[g]?group.flatMap(({line,vector},i)=>{
  if(opening>=0&&opening!==i)return []
  const [x,y,slope]=line
  return [{g,i,root:DATA.family[g].holes[i],vector,x,y,slope,at:s=>y+slope*(s-x)}]
 }):[])
}
function widthAt(rows,s){
 const v=rows.map(r=>r.at(s))
 return max(...v)-min(...v)
}
// Split projected lines into unobscured intervals at the same depth as the model.
function frontParts([p,q],project){
 const delta=sub(q,p),steps=clamp(ceil(Math.hypot(delta[0],delta[1])*2),1,16000)
 const visible=[]
 let start=null,last=null
 for(let j=0;j<=steps;j++){
  const v=add(p,mul(delta,j/steps))
  if(project.visible(v)){start??=v;last=v}
  else if(start){visible.push([start,last]);start=null}
 }
 if(start)visible.push([start,last])
 return visible
}
function allOverlay(c,w,h,project){
 const rows=visibleReadings(),z=nearLines
 const trialPos=g=>add(DATA.family[g].foot,mul(DATA.normal,trial))
 const extend=(o,v,length)=>[-1,1].map(t=>project(add(o,mul(v,t*length))))
 const halo=(pts,col,sz,dash=[])=>{path(c,pts,'#031523dd',sz+2.4,dash);path(c,pts,col,sz,dash)}
 const segments=rows.flatMap(({g,root,vector})=>frontParts(extend(root,fitLines?unit(sub(trialPos(g),root)):vector,10),project).map(line=>({g,line})))
 c.save();c.beginPath();c.rect(0,36,w,h-70);c.clip()
 if(loci)DATA.family.forEach(({foot},g)=>{
  if(groupOn[g])halo(extend(foot,DATA.normal,z?5:9),palette[g],1.15,[5,5])
 })
 for(const {line} of segments)path(c,line,'#081425cd',z?3.2:2.3)
 for(const {line,g} of segments)path(c,line,palette[g]+(z?'d9':'bb'),z?1.35:1.05)
 const center=project(DATA.family[0].centre)
 if(z)for(const r of rows){
  const p=project(r.root)
  if(!project.visible(p))continue
  const [u,v]=p
  disk(c,u,v,3,ink);disk(c,u,v,1.9,palette[r.g])
 }
 if(!fitLines&&z&&project.visible(center)){
  const pts=rows.map(r=>project(add(r.root,mul(r.vector,(station-r.x)*Math.hypot(1,r.slope)*DATA.spacing))))
  const ys=rows.map(r=>r.at(station))
  halo([pts[ys.indexOf(min(...ys))],pts[ys.indexOf(max(...ys))]],text,1.3)
  for(const [x,y] of pts)disk(c,x,y,1.9,text)
 }
 if((!z||rows.length===12)&&project.visible(center))mark(c,center,z?8:6,text)
 if(loci||fitLines)for(const [g,{foot}] of DATA.family.entries())if(groupOn[g]){
  const [u,v]=project(fitLines?trialPos(g):foot)
  disk(c,u,v,5,ink);disk(c,u,v,3.4,palette[g])
 }
 c.restore()
 if(!z&&show&&project.visible(center)){
  const [x,y]=center,s=clamp(w/55,11,17),k=x>w*.55?-1:1
  const tx=clamp(x+k*38,12,w-12),ty=clamp(y+(y>h*.45?-1:1)*s*5.4,55,h-47)
  const desc=rows.length+(fitLines?' trial paths':rows.length===1?' axis':' axes')
  c.font='600 '+s+'px Lato,system-ui,sans-serif'
  const b=c.measureText(desc).width+15
  halo([[x,y],[tx,ty]],text,1.05)
  c.fillStyle='#081b2ef2';c.beginPath();c.roundRect(tx-(k===1?0:b),ty-s,b,s*2,6);c.fill()
  label(c,desc,tx+k*7,ty+s*.35,text,s,k===1?'left':'right')
 }
}
function drawCrossing(c,w,h){
 fill(c,w,h)
 const pad=17,fs=clamp(w/56,10.5,17),small=w<530
 const top=fs*4.4,base=h-2.65*fs,X=x=>pad+(x+55)*(w-2*pad)/110,Y=y=>(top+base)/2+y*(base-top)/18
 const rows=visibleReadings()
 label(c,'UNADJUSTED AXES',pad,fs*1.65,text,fs+1)
 label(c,small?'Vertical scale enlarged':'Panel plane   /   vertical scale enlarged',w-pad,fs*1.65,subtle,fs-1,'right')
 for(let g=0;g<4;g++){
  const x=pad+g*(w-2*pad)/4,col=groupOn[g]?palette[g]:'#637786'
  path(c,[[x,fs*3.12],[x+fs*1.4,fs*3.12]],col,2)
  label(c,setNames[g],x+fs*1.8,fs*3.47,col,fs)
 }
 for(let k=-50;k<=50;k+=10){
  path(c,[[X(k),top],[X(k),base]],k?'#64899f52':'#aed6eea0',1,k?[3,3]:[])
  if(!small||k%20===0)label(c,k>0?'+'+k:String(k).replace('-','−'),X(k),base+fs*1.36,subtle,fs-1,'center')
 }
 for(const k of [-6,-3,0,3,6])path(c,[[pad,Y(k)],[w-pad,Y(k)]],k?'#61819a45':'#91b1c59c')
 for(const {g,at} of rows)path(c,[[X(-55),Y(at(-55))],[X(55),Y(at(55))]],palette[g]+'e6',small?1:1.45)
 for(const {g,x,y} of rows)disk(c,X(x),Y(y),2.6,palette[g])
 const v=X(station),ys=rows.map(r=>Y(r.at(station)))
 path(c,[[v,top],[v,base]],text,1,[3,3])
 path(c,[[v,min(...ys)],[v,max(...ys)]],text,2.25)
 for(const [i,y] of ys.entries()){
  disk(c,v,y,3.4,ink);disk(c,v,y,2.35,palette[rows[i].g])
 }
 label(c,'P10 side',pad,h-3,subtle,fs-1)
 label(c,'Row spacings',w/2,h-3,text,fs-1,'center')
 label(c,'P11 side',w-pad,h-3,subtle,fs-1,'right')
}
function linesPoster(d){
 const w=1400,h=1390,g=paper(w*d,h*d),c=g.getContext('2d')
 c.scale(d,d);c.fillStyle=ink;c.fillRect(0,0,w,h)
 const old=mode,oldOrbit=orbit
 mode='all'
 function tile(x,y,b,k,fn){
  c.save();c.translate(x,y);c.beginPath();c.rect(0,0,b,k);c.clip();fn(c,b,k,d);c.restore()
 }
 tile(0,0,w,658,plane)
 nearLines=true;orbit=[-34,16]
 tile(0,669,692,416,plane)
 tile(704,669,696,416,drawCrossing)
 nearLines=false;mode=old;orbit=oldOrbit
 label(c,'MH17    /    Three openings, four readings each',28,1141,text,28)
 label(c,'Each colour extends the long axes of P10, the lower opening and P11 in both directions on the same reference plane.',28,1185,subtle,21)
 label(c,'The twelve lines span '+widthAt(visibleReadings(),station).toFixed(2)+' row spacings at the tip-based candidate (−41.0). Their narrowest span is '+widthAt(visibleReadings(),DATA.narrowest).toFixed(2)+' near the openings.',28,1231,gold,21)
 label(c,'These are repeated measurements of the same damage. The lines carry no travel direction or measured depth.',28,1275,text,20)
 label(c,'Contact is imposed on the reference skin using the side view. Front photos conflict with this placement. Chart distances are enlarged vertically.',28,1315,subtle,18)
 label(c,'J007, J012 and J015   /   Jeroen Akkermans, 23 July 2014',28,1360,subtle,17)
 return g
}
