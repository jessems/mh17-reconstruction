// Both views use the same metre coordinates. Depth is a user-selected example.
let trial=1,choice=0,scatter=false,closeOrbit=[-22,82]
function trialPoint(){
 return add(DATA.family[choice].foot,mul(DATA.normal,trial))
}
function positionText(){
 const v=sub(trialPoint(),DATA.family[choice].centre)
 return v.map((q,i)=>abs(q).toFixed(2)+' m '+[['forward','aft'],['left','right'],['below','above']][i][+(q>0)]).join(' · ')
}
function sharedOverlay(c,w,h,project,close){
 const {foot,holes,centre}=DATA.family[choice]
 const p=project(trialPoint()),q=project(foot),a=project(centre)
 const [x,y]=p,sz=clamp(w/50,11,18),r=close?6:5
 const axis=[-1,1].map(s=>project(add(foot,mul(DATA.normal,s*max(7,abs(trial)+2)))))
 const halo=(line,col,thick=1.5,dash=[])=>{
  path(c,line,'#071524c9',thick+2.6,dash);path(c,line,col,thick,dash)
 }
 if(close){
  halo(axis,gold,1.2,[6,5])
  if(scatter&&!choice)for(const row of DATA.trials){
   const u=row.slice(0,3),v=row.slice(3),[x,y]=project(add(u,mul(sub(v,u),trial)))
   disk(c,x,y,3.5,'#141938af');disk(c,x,y,2.2,'#ecafff')
  }
 }
 for(const hole of holes)for(const line of frontParts([project(hole),p],project))halo(line,aqua,close?1.2:1)
 if(close){
  disk(c,q[0],q[1],5,ink);disk(c,q[0],q[1],3.3,text)
  for(const k of holes){
   const pos=project(k)
   if(!project.visible(pos))continue
   const [u,v]=pos
   disk(c,u,v,3.1,ink);disk(c,u,v,2,aqua)
  }
 }
 if(project.visible(a)&&(!close||Math.hypot(a[0]-p[0],a[1]-p[1])>24))mark(c,a,close?10:6,aqua)
 disk(c,x,y,r+2.4,ink);disk(c,x,y,r,gold)
 if(!close)mark(c,p,11,gold)
 if(show&&x>0&&x<w&&y>0&&y<h){
  const str=close?'Trial '+(trial>0?'+':'')+trial.toFixed(2)+' m':'Trial origin'
  c.font='600 '+sz+'px Lato,system-ui,sans-serif'
  const width=c.measureText(str).width+16
  const sign=close?(x>width+35?-1:1):x>w*.6?-1:1,up=y>h*.42?-1:1
  const tx=clamp(x+sign*30-(sign<0?width:0),7,w-width-7)
  const ty=clamp(y+up*max(50,sz*4.8),48,h-42)
  const end=sign>0?tx:tx+width
  const dir=unit2(end-x,ty-y)
  halo([[x+dir[0]*(close?9:14),y+dir[1]*(close?9:14)],[end,ty]],gold,1.3)
  c.fillStyle='#0c2032f7';c.beginPath();c.roundRect(tx,ty-sz,width,sz*2,6);c.fill()
  label(c,str,tx+8,ty+sz*.34,gold,sz)
 }
}
function sharedPoster(d){
 const w=1400,h=1140,g=paper(w*d,h*d),c=g.getContext('2d')
 c.scale(d,d);c.fillStyle=ink;c.fillRect(0,0,w,h)
 const old=mode
 mode='shared'
 function tile(x,y,width,height,close){
  c.save();c.translate(x,y);c.beginPath();c.rect(0,0,width,height);c.clip()
  plane(c,width,height,d,close)
  c.restore()
 }
 tile(0,0,w,678,false)
 tile(0,690,834,450,true)
 mode=old
 const col=865
 label(c,'POSSIBLE SHARED ORIGIN',col,746,gold,18)
 label(c,'One trial placement',col,790,text,31)
 label(c,'Relative to the three opening centres',col,826,subtle,19)
 label(c,positionText(),col,861,text,19)
 path(c,[[col,888],[1368,888]],'#37576b')
 const lines=[
 'Gold shows a trial depth of +1.00 m. Every point',
 'along the dashed line fits the same projection.',
 'White marks zero depth. Teal links the openings',
 'to the trial point. The lines are hypothetical.',
 'Skin contact is imposed using the side view.',
 'Both front views conflict with this placement.']
 lines.forEach((s,i)=>label(c,s,col,927+i*29+floor(i/2)*10,i<2?gold:subtle,18))
 return g
}
