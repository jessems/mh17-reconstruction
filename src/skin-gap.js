// The diagnostic camera holds the mesh and its framing fixed across fits.
let alternate=0,showPiece=true,drawAxes=true
function filmGap(c,w,h,project){
 const f=DATA.gapFits[alternate]
 const p=project(f.center),s=project(f.skin),m=mid(p,s)
 const fs=clamp(w/52,11,18),distance=(100*abs(f.gap)).toFixed(1)+' cm '+(f.gap>0?'outside':'inside')
 const onDark=(a,col,b=1.3,dash=[])=>{path(c,a,ink,b+2.4,dash);path(c,a,col,b,dash)}
 c.save();c.beginPath();c.rect(0,38,w,h-75);c.clip()
 if(drawAxes){
  const segments=f.axes.map(line=>line.map(project))
  for(const line of segments)path(c,line,'#081525c5',2.7)
  segments.forEach((line,i)=>path(c,line,palette[floor(i/3)],1.1))
 }
 onDark([s,p],gold,2.3)
 const point=(q,color)=>{disk(c,q[0],q[1],6,ink);disk(c,q[0],q[1],3.6,color)}
 point(s,text);point(p,aqua)
 if(show){
  const box=(pt,str,x,y,col)=>{
   c.font='600 '+fs+'px Lato,system-ui,sans-serif'
   const length=c.measureText(str).width+16
   const xx=clamp(x-length/2,5,w-length-5),yy=clamp(y,55,h-54)
   onDark([[pt[0],pt[1]],[xx+length/2,yy]],col,1.05)
   c.fillStyle='#091b2af7';c.beginPath();c.roundRect(xx,yy-fs,length,fs*2,5);c.fill()
   label(c,str,xx+8,yy+.32*fs,col,fs)
  }
  if(alternate===2){
   box(p,'On skin by design',p[0]+.21*w,p[1]-.26*h,aqua)
   mark(c,p,9,aqua)
   c.restore()
   return
  }
  box(s,'Skin',s[0]-.18*w,s[1]+h*.17,text)
  box(p,'Openings',p[0]+.16*w,p[1]-.17*h,aqua)
  box(m,distance,m[0],m[1]-.28*h,gold)
  point(s,text);point(p,aqua)
 }
 c.restore()
}
function gapSummary(c,w,h){
 fill(c,w,h)
 const fs=clamp(w/57,11,17),left=fs*2.2,right=w-fs*2
 const X=t=>left+(right-left)*(t+.10)/.5
 label(c,'ORIGINAL FIT AND 25 VARIANTS',15,fs*1.65,text,fs)
 if(w>600)label(c,'26 placements  /  cm',w-15,fs*1.65,subtle,fs,'right')
 const t=fs*2.6,b=h-fs*2.7
 for(let i=-1;i<=4;i++){
  const x=X(i/10)
  path(c,[[x,t],[x,b]],i?'#a0bfce4d':text,i?1:1.4)
  label(c,i?i===-1?'−10':'+'+i*10:'Skin',x,b+1.35*fs,i?subtle:text,fs-1,'center')
 }
 const slots=[]
 const r=min(5,(b-t)/11)
 for(const [i,v] of DATA.gaps.entries()){
  const x=X(v)
  let k=0
  while(slots.some(([u,j])=>abs(x-u)<r*2.3&&j===k))k++
  slots.push([x,k])
 }
 const num=max(...slots.map(a=>a[1]))+1
 for(const [i,[x,k]] of slots.entries()){
  const y=b-(k+.5)*(b-t)/num
  disk(c,x,y,min(r,(b-t)/num*.43),i===0?gold:DATA.gaps[i]<0?'#ff95ac':blue)
  if(DATA.gaps[i]===DATA.gapFits[alternate].gap)mark(c,[x,y],r+3,text)
 }
 label(c,'Inside',left,h-4,subtle,fs-1,'left')
 label(c,'Outside',right,h-4,subtle,fs-1,'right')
 label(c,'Each dot is one fit',w/2,h-4,subtle,fs-1,'center')
}
function gapPoster(d,corrected=false){
 const w=1320,h=924,g=paper(w*d,h*d),c=g.getContext('2d')
 c.scale(d,d);c.fillStyle=ink;c.fillRect(0,0,w,h)
 const old=mode,cam=orbit
 mode='gap';orbit=angles.gap.slice()
 label(c,corrected?'MH17    /    Placing the openings on the reference skin':'MH17    /    Why the opening axes miss the aircraft',24,44,text,28)
 label(c,'Fixed camera and scale. The aircraft skin and recovered panel were reconstructed separately.',24,78,subtle,19)
 for(const i of [0,1]){
  alternate=corrected?i*2:i
  c.save();c.translate(16+i*650,106);c.beginPath();c.rect(0,0,638,415);c.clip()
  plane(c,638,415,d);c.restore()
 }
 mode=old;orbit=cam;alternate=0
 c.save();c.translate(16,538);gapSummary(c,1288,239);c.restore()
 label(c,corrected?'The new placement uses the side window sill and imposes contact. The chart shows the earlier fits.':'Omitting one nose landmark moves the opening group from outside the reference shell to inside it.',22,819,text,21)
 label(c,'The colored lines extend the measured opening axes on a reference plane. None is a verified path through the aircraft.',22,855,subtle,19)
 label(c,corrected?'The side fit conflicts with the two front photographs. A shared 3D origin remains unresolved.':'Distances describe the model mismatch. The photographs do not establish a physical gap or a 3D source location.',22,887,subtle,19)
 return g
}
