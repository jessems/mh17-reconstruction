const $=id=>document.getElementById(id),{cos,sin,min,max,floor,ceil,abs,PI}=Math
const button=(box,name,fn)=>{const b=document.createElement('button');b.innerHTML=name;b.onclick=fn;$(box).append(b);return b}
const option=(box,id,name)=>$(box).add(new Option(name,id))
const active=(el,yes)=>el.setAttribute('aria-pressed',String(yes))
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
const parts=airframe(S,fits),pts=[],faces=[],ids=new Map(),paper=document.createElement('canvas')
function id(p){if(!ids.has(p)){ids.set(p,pts.length);pts.push(p)}return ids.get(p)}
for(const [name,list] of Object.entries(parts))for(const [a,b,c,k,n] of list)faces.push([id(a),id(b),id(c),k,n,name.includes('guide')])
let depth=new Float32Array(),surface,xx=new Float32Array(pts.length),yy=xx.slice(),zz=xx.slice()
function paint(ctx,project,eye,guides,alpha=1){
 const {width:w,height:h}=ctx.canvas
 if(paper.width!==w||paper.height!==h||!surface){
  paper.width=w;paper.height=h;surface=paper.getContext('2d').createImageData(w,h);depth=new Float32Array(w*h)
 }
 const dst=surface.data
 depth.fill(-Infinity);dst.fill(0)
 for(let i=0;i<pts.length;i++){const q=project(pts[i]);xx[i]=q[0];yy[i]=q[1];zz[i]=q[2]}
 const light=[-.36,-.3,.88]
 for(const [i,j,k,col,n,trim] of faces){
  if(!guides&&trim)continue
  const x=xx[i],y=yy[i],z=zz[i],a=xx[j]-x,b=yy[j]-y,c=xx[k]-x,d=yy[k]-y
  const det=a*d-b*c
  if(abs(det)<1e-6)continue
  const l=max(0,ceil(min(x,xx[j],xx[k]))),r=min(w-1,floor(max(x,xx[j],xx[k]))),
   t=max(0,ceil(min(y,yy[j],yy[k]))),bottom=min(h-1,floor(max(y,yy[j],yy[k])))
  if(r<l||bottom<t)continue
  const vx=d/det,vy=-c/det,ux=-b/det,uy=a/det,z1=zz[j]-z,z2=zz[k]-z
  const facing=dot(eye,n),sign=facing>=0?1:-1
  const diffuse=dot(light,n)*sign,brightness=.755+.12*sign*n[2]+.22*max(0,diffuse)+.055*(1-abs(facing))
  const red=(col>>16)*brightness,green=((col>>8)&255)*brightness,blue=(col&255)*brightness
  for(let Y=t;Y<=bottom;Y++){
   let v=(l-x)*vx+(Y-y)*vy,u=(l-x)*ux+(Y-y)*uy
   for(let X=l,m=Y*w+l;X<=r;X++,m++,v+=vx,u+=ux){
    if(v<-.00001||u<-.00001||v+u>1.00001)continue
    const z0=z+v*z1+u*z2
    if(z0<=depth[m])continue
    depth[m]=z0
    const p=m*4
    dst[p]=red;dst[p+1]=green;dst[p+2]=blue;dst[p+3]=255
   }
  }
 }
 if(alpha<1)for(let j=w;j<w*h-w;j++)if(depth[j]>-Infinity&&min(depth[j-1],depth[j+1],depth[j+w],depth[j-w])===-Infinity){
  const p=j*4;dst[p]=32;dst[p+1]=255;dst[p+2]=224
 }
 paper.getContext('2d').putImageData(surface,0,0)
 ctx.globalAlpha=alpha;ctx.drawImage(paper,0,0);ctx.globalAlpha=1
}
function screen(el){
 const w=el.clientWidth,h=el.clientHeight,d=min(max(1.65,devicePixelRatio||1),2,1860/w)
 if(!w||!h)return null
 el.width=Math.round(w*d);el.height=Math.round(h*d)
 const ctx=el.getContext('2d')
 ctx.lineJoin='round';ctx.lineCap='round'
 return {w,h,d,ctx}
}
const rad=PI/180,views=[['Orbit',-31,22],['Left',0,0],['Right',180,0],['Top',0,90],['Front',-90,0]]
const zones=[
 ['Overview',[31,0,1],70,'Intact aircraft reference','The outline combines Boeing dimensions with four photographs of 9M-MRD. Select a region to inspect its evidence. The cockpit has a trial placement. The field pieces remain unplaced.','Check against photos'],
 ['Cockpit',[2.15,.68,.32],5.9,'Trial placement · Mounted cockpit','Eight window corners tie the local model to two intact photographs. Dropping one camera landmark moves a corner by up to 31 cm. Select a point for its source photos.','Check windows'],
 ['Wing',[28,-10,0],40,'Wing and engine','The planform follows the manufacturer drawing. A single rigid wing shape misses the two 1998 tip picks by 16.7 and 20.7 pixels. The photo also shows extended flaps.','See wingtip check'],
 ['Aft marking',[50.7,-2.5,.2],12,'Candidate · Left rear fuselage','The December 2013 left-side photo puts the lettering roughly 51–52 m aft of the nose. A wreckage image preserves the same sequence of opening and letters. The exact fit remains unresolved.','Compare fragments'],
 ['Tail',[55.5,0,5.3],27,'Tail surfaces','The stabilizer tips extend behind the fuselage. The photographs constrain the silhouette. Their projected positions depend on the fitted viewpoint. No tail fragment is attached here.','Check tail cone']
]
let az,el,zoom,dx,dy,zone=0,mode='orbit',labels=true,guides=true,shot=0,pick=null,raw=false,schedule=0,hot=[],marks=[]
let samples=[],selectedId=0,extent=false
const moved=cockpit.drop['Z97-nose'].matrix
function displaced(p){
 const M=cockpit.matrix,q=p.map((x,i)=>x-M[i][3])
 const a=[0,1,2].map(i=>(q[0]*M[0][i]+q[1]*M[1][i]+q[2]*M[2][i])/cockpit.metresPerLocalUnit**2)
 return moved.map(row=>dot(row,a)+row[3])
}
function cockpitLayer(ctx,project,d){
 const move=$('stress').checked
 const uv=p=>project(move?displaced(p):p).map(v=>v/d)
 ctx.save();ctx.lineWidth=1.4;ctx.strokeStyle=move?'#ffc774':'#79efe2'
 const outline=()=>{
  for(const group of cockpit.guides){
   let prev=false
   for(const q of group){
    if(!q){prev=false;continue}
    const [x,y]=uv(q)
    if(prev)ctx.lineTo(x,y);else ctx.moveTo(x,y)
    prev=true
   }
  }
 }
 ctx.beginPath();outline();ctx.lineWidth=4;ctx.strokeStyle='#081829';ctx.stroke();ctx.lineWidth=1.6;ctx.strokeStyle=move?'#ffc774':'#79efe2';ctx.stroke()
 if($('cloud').checked){
  ctx.fillStyle=move?'#ffbe74c9':'#72e9ddcc'
  for(const [n,x,y,z] of cockpit.points){
   const [u,v]=uv([x/1000,y/1000,z/1000])
   samples.push([u,v,n]);ctx.fillRect(u-1.25,v-1.25,2.5,2.5)
  }
  const q=samples.find(s=>s[2]===selectedId)
  if(q)symbol(ctx,q[0],q[1],'#ffbe74',true,8)
 }
 ctx.restore()
}
function selected(){
 $('showSource').textContent=selectedId?'Open sample in 3D ↗':'Measured pieces ↗'
 $('showSource').hidden=!embed
 $('support').replaceChildren()
 if(selectedId){
  const mask=cockpit.points.find(p=>p[0]===selectedId)[4]
  $('support').append('Sample '+selectedId+' · ')
  Object.entries(cockpit.links).forEach(([name,url],i)=>{
   if(mask&(1<<i)){
    const a=document.createElement('a');a.textContent=name;a.href=url;a.target='_blank';a.rel='noopener'
    $('support').append(a,' ')
   }
  })
 }
}
$('extent').onclick=()=>{
 extent=!extent;zoom=1;dx=dy=0
 $('extent').textContent=extent?'Focus cockpit':'Show whole plane'
 redraw()
}
$('showSource').onclick=()=>window.parent.postMessage({openNose:selectedId},'*')
for(const k of ['stress','cloud','shell'])$(k).onchange=()=>{if(k==='cloud')selectedId=0;selected();redraw()}
const presets=views.map(([name,a,b],i)=>button('views',name,()=>orient(i)))
function orient(i){
 az=views[i][1]*rad;el=views[i][2]*rad;dx=dy=0;zoom=1
 presets.forEach((b,j)=>active(b,i===j));redraw()
}
function region(i){
 zone=i
 extent=false;$('extent').textContent='Show whole plane'
 tabs.forEach((t,j)=>active(t,i===j))
 const [,,,title,desc,action]=zones[i]
 $('summary').innerHTML='<h2>'+title+'</h2><p>'+desc+'</p>'
 $('next').textContent=action
 $('trial').hidden=i!==1;selected()
 $('guide').textContent=i===1?'Drag to orbit · Select a point':'Drag to orbit · Scroll to zoom · Shift-drag to pan'
 $('next').onclick=()=>{
  if(i===3){$('choice').value='N13';go('compare');return}
  if(i===1){go('nose');return}
  shot=i===2?2:0;pick=[null,'nose','wingBack',null,'cone'][i];raw=false;go('photo')
 }
 orient([0,2,0,1,0][i])
 if(i===1){turn(.62,.1)}
}
const tabs=zones.map(([name],i)=>button('regions',i?'<b>0'+i+'</b>'+name:name,()=>region(i)))
function toggle(label,checked,fn){
 const l=document.createElement('label'),b=document.createElement('input');b.type='checkbox';b.checked=checked;b.onchange=()=>{fn(b.checked);redraw()}
 l.append(b,' '+label);$('regions').append(l)
}
toggle('Labels',true,x=>labels=x);toggle('Detail guides',true,x=>guides=x)
function orbit(){
 const screenData=screen($('air'));if(!screenData)return
 const {ctx,w,h,d}=screenData
 const eye=[sin(az)*cos(el),-cos(az)*cos(el),sin(el)],right=[cos(az),sin(az),0],down=[sin(az)*sin(el),-cos(az)*sin(el),-cos(el)]
 const [,centre,width]=zones[zone]
 let scale=zoom*min(w/width,h/(width*.66)),cx=w/2+dx,cy=h/2+dy
 if(zone===0||extent){
  let l=1e9,r=-l,t=l,b=r
  for(const p of pts){const x=dot(right,p),y=dot(down,p);l=min(l,x);r=max(r,x);t=min(t,y);b=max(b,y)}
  scale=zoom*min(.9*w/(r-l),(h-78)/(b-t))
  cx+=scale*(dot(right,centre)-(l+r)/2);cy+=scale*(dot(down,centre)-(t+b)/2)
 }
 const u=cx-dot(right,centre)*scale,v=cy-dot(down,centre)*scale
 const project=p=>[(u+dot(p,right)*scale)*d,(v+dot(p,down)*scale)*d,dot(p,eye)]
 if(zone!==1||$('shell').checked)paint(ctx,project,eye,zone!==1&&guides,zone===1?.27:1)
 ctx.scale(d,d)
 samples=[]
 if(zone===1)cockpitLayer(ctx,project,d)
 $('hud').textContent=zone!==1?'777-200  /  REFERENCE SHAPE':$('stress').checked?'TRIAL  /  1997 NOSE PICK OMITTED':'TRIAL  /  MOUNTED COCKPIT' 
 hot=[]
 const callouts=[[1,[2.36,-.72,.88],-48],[2,[31.2,-15,.08],49],[3,[51.47,-2.35,-.34],-46],[4,[60.5,0,10],-19]]
 if(labels&&!zone){
  const narrow=w<610,used=[]
  for(const [i,pos,delta] of callouts){
   let [x,y]=project(pos);x/=d;y/=d
   if(x<0||x>w||y<0||y>h)continue
   ctx.font='550 11px system-ui'
   const name='0'+i+(narrow?'':'  '+zones[i][0]),len=ctx.measureText(name).width+15
   let xx=min(w-len-5,max(5,x-len*.5+(i===4?len*.95:i===3?-len*.46:0))),yy=min(h-49,max(30,y+delta-10))
   for(const q of used)if(abs(yy-q[1])<23&&xx<q[0]+q[2]+4&&xx+len+4>q[0])yy+=yy>h*.5?-26:26
   used.push([xx,yy,len])
   const ink=i===3?'#ffd18a':'#9be5df'
   ctx.strokeStyle=ink;ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(xx+len/2,yy+10);ctx.stroke()
   ctx.fillStyle='#10202f';ctx.beginPath();ctx.arc(x,y,3.5,0,PI*2);ctx.fill();ctx.stroke()
   ctx.beginPath();ctx.roundRect(xx,yy,len,21,5);ctx.fillStyle='#0c1c2bf5';ctx.fill();ctx.strokeStyle='#466070';ctx.stroke()
   ctx.fillStyle=ink;ctx.fillText(name,xx+7,yy+14)
   hot.push([xx,yy,len,i,x,y])
  }
 }
 if(zone===3){
  const [x,z]=fits.N13.registrationXZ,[u,v]=project([x,-2.3,z])
  if(cos(az)>0){ctx.strokeStyle='#ffc768';ctx.lineWidth=2;ctx.setLineDash([5,4]);ctx.strokeRect(u/d-1.26*scale,v/d-.52*scale,2.52*scale,1.04*scale)}
 }
}
let drag
const air=$('air')
function turn(a,b){az+=a;el=max(-PI/2,min(PI/2,el+b));presets.forEach(b=>active(b,false));redraw()}
function mag(z){zoom=min(14,max(.33,zoom*z));redraw()}
air.onpointerdown=e=>{air.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,0]}
air.onpointermove=e=>{
 if(!drag)return
 const a=e.clientX-drag[0],b=e.clientY-drag[1];drag=[e.clientX,e.clientY,drag[2]+abs(a)+abs(b)]
 if(e.shiftKey){dx+=a;dy+=b;redraw()}else turn(-a*.009,b*.009)
}
air.onpointerup=e=>{
 if(drag&&drag[2]<5&&samples.length){
  let best=15
  for(const [x,y,n] of samples){
   const r=Math.hypot(x-e.offsetX,y-e.offsetY)
   if(r<best){best=r;selectedId=n}
  }
  selected();redraw()
 }
 if(drag&&drag[2]<5)for(const [x,y,l,i,a,b] of hot)if((e.offsetX>=x&&e.offsetX<=x+l&&e.offsetY>=y&&e.offsetY<=y+21)||Math.hypot(e.offsetX-a,e.offsetY-b)<10){region(i);break}
 drag=null
}
air.onpointercancel=()=>drag=null
air.onwheel=e=>{e.preventDefault();mag(Math.exp(-e.deltaY*.0015))}
$('in').onclick=()=>mag(1.3);$('out').onclick=()=>mag(1/1.3);$('reset').onclick=()=>region(0)
air.onkeydown=e=>{
 const f={ArrowLeft:()=>turn(-.12,0),ArrowRight:()=>turn(.12,0),ArrowDown:()=>turn(0,-.12),ArrowUp:()=>turn(0,.12),'+':()=>mag(1.2),'-':()=>mag(1/1.2),'0':()=>region(0)}[e.key]
 if(f){e.preventDefault();f()}
}
const photos={}
for(const [name,url] of Object.entries(assets)){const f=new Image();photos[name]=f;f.onload=redraw;f.src=url}
const label=p=>p.city+' · '+p.date+' · '+(p.side===1?'Left':'Right')
for(const [i,p] of S.plates.entries()){
 option('photoPick',i,label(p))
 if(p.crop)option('choice',p.id,label(p))
}
option('choice','X12','Excluded · 2012 · 9M-MRG')
const landmark={nose:'Nose',door1:'Door 1',door2:'Door 2',door3:'Door 3',door4:'Door 4',finFront:'Fin front',finBack:'Fin rear',inlet:'Inlet',tailTip:'Tailplane',wingFront:'Tip front',wingBack:'Tip rear',cone:'Tail cone'}
function redraw(){if(!schedule)schedule=requestAnimationFrame(()=>{schedule=0;({orbit,photo,nose,compare})[mode]()})}
function go(m){
 mode=m
 for(const k of ['orbit','photo','nose','compare']){$(k+'Page').hidden=k!==mode;active($(k),k===mode)}
 if(mode==='photo')readFit()
 if(mode==='compare')readPair()
 redraw()
}
for(const k of ['orbit','photo','nose','compare'])$(k).onclick=()=>go(k)
function readFit(){
 const p=S.plates[shot],f=fits[p.id],q=f.checks[pick]
 $('photoPick').value=shot
 $('credit').href=meta[p.id].page;$('credit').textContent=p.credit+' · '+meta[p.id].workingSize.join(' × ')+' ↗'
 $('checks').replaceChildren()
 for(const [k,g] of Object.entries(f.checks))if(g.role==='check'){
  const b=button('checks',landmark[k]+' &nbsp; <span class="gold">'+g.px.toFixed(1)+' px</span>',()=>{pick=pick===k?null:k;readFit();redraw()})
  active(b,pick===k)
 }
 $('fitTitle').textContent=q?landmark[pick]+' · '+q.px.toFixed(1)+' px from photo':label(p)
 $('fitText').textContent=q?(q.role==='fit'?'Used in this camera fit. ':'Withheld from this camera fit. ')+'The cross marks the manual pick. The ring is the model prediction. Select Fit view to see the entire photograph.':'Select a check above or a landmark on the photograph. Each distance uses the working photo’s pixels. Gear and deployed flaps are omitted from the model.'
 $('raw').textContent=raw?'Restore overlay':'Photo only'
 $('opacity').disabled=$('rings').disabled=raw
}
function symbol(ctx,x,y,col,ring,size=5){
 ctx.beginPath()
 if(ring)ctx.arc(x,y,size,0,PI*2)
 else{ctx.moveTo(x-size,y);ctx.lineTo(x+size,y);ctx.moveTo(x,y-size);ctx.lineTo(x,y+size)}
 ctx.lineWidth=3.7;ctx.strokeStyle='#061323da';ctx.stroke()
 ctx.lineWidth=1.8;ctx.strokeStyle=col;ctx.stroke()
}
function photo(){
 const p=S.plates[shot],f=fits[p.id],img=photos[p.id],screenData=screen($('image'))
 if(!img.naturalWidth||!screenData)return
 const {ctx,w,h,d}=screenData
 const [iw,ih]=meta[p.id].workingSize,q=f.checks[pick]
 const sc=q?min(w/160,h/110):min(w/iw,h/ih)
 const u=q?(p.observed[pick][0]+q.uv[0])/2:iw/2,v=q?(p.observed[pick][1]+q.uv[1])/2:ih/2
 const left=w/2-u*sc,top=h/2-v*sc
 ctx.drawImage(img,d*left,d*top,d*iw*sc,d*ih*sc)
 marks=[]
 if(raw)return
 const M=f.matrix,az=f.params[3],el=f.params[4]
 const project=x=>{
  const z=1/(dot(M[2],x)+M[2][3])
  return [(left+sc*(f.offset[0]+(dot(M[0],x)+M[0][3])*z))*d,(top+sc*(f.offset[1]+(dot(M[1],x)+M[1][3])*z))*d,z]
 }
 if(+$('opacity').value)paint(ctx,project,[sin(az)*cos(el),-p.side*cos(az)*cos(el),sin(el)],true,$('opacity').value/100)
 if(!$('rings').checked)return
 ctx.scale(d,d)
 for(const [k,g] of Object.entries(f.checks)){
  if(q&&pick!==k)continue
  const x=left+sc*p.observed[k][0],y=top+sc*p.observed[k][1],a=left+sc*g.uv[0],b=top+sc*g.uv[1]
  const col=g.role==='fit'?'#83f4ec':'#ffce77'
  ctx.strokeStyle=col;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(a,b);ctx.stroke()
  symbol(ctx,a,b,col,true,q?8:5);symbol(ctx,x,y,'white',false,q?7:4)
  marks.push([x,y,k])
 }
}
$('photoPick').onchange=e=>{shot=+e.target.value;pick=null;raw=false;readFit();redraw()}
$('fitAll').onclick=()=>{pick=null;readFit();redraw()}
$('raw').onclick=()=>{raw=!raw;readFit();redraw()}
$('rings').onchange=$('opacity').oninput=redraw
$('image').onclick=e=>{
 if(pick){pick=null;readFit();redraw();return}
 const dist=([x,y])=>Math.hypot(e.offsetX-x,e.offsetY-y)
 const closest=marks.sort((a,b)=>dist(a)-dist(b))[0]
 if(closest&&dist(closest)<20){pick=closest[2];readFit();redraw()}
}
function nose(){
 const k=$('wind').value
 $('mounted').href=cockpit.link
 $('intactLink').href=meta[k].page;$('intactLink').textContent='Aero Icarus · '+(k==='Z97'?'1997':'2003')+' · Intact aircraft ↗'
 $('miss').textContent=k==='Z97'?'Front checks  ·  1.7, 3.5, 8.5, 14.0 px':'Front corners indistinct in this view'
 for(const [name,key] of [['mount','D590'],['intact',k+'-nose']]){
  const el=$(name),im=photos[key],ctx=el.getContext('2d')
  if(!im.naturalWidth)continue
  el.width=im.naturalWidth;el.height=im.naturalHeight;ctx.drawImage(im,0,0)
  if(!$('noseMarks').checked)continue
  const mounted=name==='mount'
  const points=mounted?cockpit.mounted:cockpit.picks[k].pixels
  points.forEach(([x,y],i)=>{
   const col=i<8?'#7aeddf':'#ffca78'
   if(mounted)symbol(ctx,x*el.width/1224,y*el.height/851,col,false,6)
   else{
    const [a,b]=cockpit.projected[k][i]
    ctx.strokeStyle=col;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(a,b);ctx.stroke()
    symbol(ctx,a,b,col,true,5);symbol(ctx,x,y,'white',false,3)
   }
  })
 }
}
$('wind').onchange=$('noseMarks').onchange=redraw
$('test3d').onclick=()=>{region(1);go('orbit')}
function readPair(){
 const k=$('choice').value,p=S.plates.find(row=>row.id===k)
 const caption=p?p.credit+' · '+p.date:'Wiki.cullin · 12 Mar 2012'
 $('source').innerHTML='<a href="'+meta[k].page+'" target="_blank" rel="noopener">'+caption+' ↗</a>'
 $('annotations').parentElement.hidden=k!=='N13'
 $('story').innerHTML=({
 N13:'<h2>Left rear door · Candidate match</h2><p>The lettering sets the scale and offset. Rings predict three features on D792. Crosses mark the observed positions. The red boundary misses by 2.3 px, the blue edge by 8.6 px and the opening by 19.2 px. Gaps and viewing angle limit this comparison.</p>',
 Z03:'<h2>Right side · Reversed order</h2><p>Here the lettering is left of the door in the picture. The opening on D792 is left of the letters. This older right-side layout gives a poorer match.</p>',
 Z98:'<h2>Left side · Earlier layout</h2><p>In 1998 the registration appears ahead of the last door on the left side. In 2013 it appears behind it. An older photograph alone would have pointed to a different location.</p>',
 X12:'<h2>Excluded · Different registration</h2><p>The file title names 9M-MRD. The enlarged lettering reads 9M-MRG. This image contributes no measurement to the model.</p>'})[k]
}
function compare(){
 const id=$('choice').value
 for(const [name,k] of [['before',id+'-detail'],['after','D792']]){
  const im=photos[k],el=$(name),ctx=el.getContext('2d')
  if(!im.naturalWidth)continue
  el.width=im.naturalWidth;el.height=im.naturalHeight;ctx.drawImage(im,0,0)
  if(id!=='N13'||!$('annotations').checked)continue
  const front=name==='before',test=S.test
  for(const xy of front?test.intact:test.broken)symbol(ctx,...xy,'#78fbef',false,7)
  for(const [label,a] of Object.entries(fits.comparison)){
   if(!front)symbol(ctx,...a.uv,'#ffdf8b',true,8)
   symbol(ctx,...(front?test.predict:test.seen)[label],'white',false,6)
  }
 }
}
$('choice').onchange=()=>{readPair();redraw()}
$('annotations').onchange=redraw
$('locate').onclick=()=>{region(3);go('orbit')}
$('drawing').href=S.boeing;$('dsb').href=S.report
$('credits').innerHTML='Reduced photos and crops from Wikimedia Commons. '+S.plates.map(row=>'<a target="_blank" rel="noopener" href="'+meta[row.id].page+'">'+row.id+' · '+row.credit+'</a>').join('')+'<a target="_blank" rel="noopener" href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a> applies to these photographs and their derivatives. X12 by Wiki.cullin is CC0. D792 comes from the Dutch Safety Board report, PDF page 153. Only the photograph enters the marking comparison.'
new ResizeObserver(redraw).observe(document.querySelector('main'))
region(0);go('orbit')
