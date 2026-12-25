let reading=0,allowance=1,depth=12
const signed=x=>Number.isFinite(x)?(x<0?'−':x>0?'+':'')+Math.abs(x).toFixed(1):x<0?'−∞':'+∞'
function rangesText(ranges){
 return ranges.length?ranges.map(([a,b])=>signed(a)+' to '+signed(b)).join('   /   '):'No common point'
}
function disk(c,x,y,r,color){
 c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill()
}
function originPlot(c,w,h){
 fill(c,w,h)
 const {lines,point,fit,turn,parallel}=DATA.series[reading]
 const small=w<515,fs=clamp(w/53,11,18),pad=small?12:20
 const intervals=feasible(lines,allowance)
 const colors=[aqua,'#ff9ca6',blue]
 const x0=-95,x1=45,X=t=>pad+(w-2*pad)*(t-x0)/(x1-x0)
 const bottom=h-fs*5.6,top=fs*5.8,Y=t=>(top+bottom)/2+t*(bottom-top)/(reading?7:4.6)
 label(c,'PROJECTED ORIGIN   /   '+['THREE TIP PAIRS','J007 RIMS','J012 RIMS','J015 RIMS'][reading],pad,fs*1.75,text,fs+1)
 if(!small)label(c,'Transverse scale enlarged',w-pad,fs*1.75,subtle,fs-1,'right')
 const tick=small?40:20
 for(let t=-80;t<=40;t+=tick){
  path(c,[[X(t),top],[X(t),bottom]],t?'#7494a548':'#d4f3ff99',1,t?[3,4]:[])
  label(c,t>0?'+'+t:String(t).replace('-','−'),X(t),bottom+1.33*fs,subtle,fs-1,'center')
 }
 for(let i=-3;i<=3;i++)if(Y(i)>top&&Y(i)<bottom)path(c,[[pad,Y(i)],[w-pad,Y(i)]],i?'#87adc126':'#87adc14a')
 const cx=X(point[0]),dx=X(fit[0])
 c.save();c.beginPath();c.rect(pad,top,w-pad*2,bottom-top);c.clip()
 // Shade only points that pass all three angular tests at each column.
 for(let px=pad;px<w-pad;px++){
  const t=x0+(px+.5-pad)*(x1-x0)/(w-2*pad)
  const slices=lines.map(([u,v,ang])=>[-1,1].map(k=>v+(t-u)*Math.tan(rad*(ang+k*allowance))).sort((a,b)=>a-b))
  const low=max(...slices.map(p=>p[0])),high=min(...slices.map(p=>p[1]))
  if(high>=low){c.fillStyle='#ffc5756b';c.fillRect(px,Y(low),1,max(1,Y(high)-Y(low)))}
 }
 lines.forEach(([u,v,ang],i)=>{
  const at=x=>[X(x),Y(v+(x-u)*Math.tan(ang*rad))]
  path(c,[at(x0),at(x1)],colors[i],1.6)
  disk(c,X(u),Y(v),5,ink);disk(c,X(u),Y(v),3.5,colors[i])
 })
 c.restore()
 for(const [j,[v,color]] of [['P10',aqua],['Lower','#ff9ca6'],['P11',blue]].entries()){
  const x=pad+j*fs*5.05
  path(c,[[x,3.45*fs],[x+fs,3.45*fs]],color,2)
  label(c,v,x+fs*1.35,3.8*fs,color,fs)
 }
 if(!small)label(c,'Zero at the openings  ·  row spacings',w-pad,fs*3.8,subtle,fs-1,'right')
 const ty=top+fs*.54
 const left=reading?dx:cx,right=reading?cx:dx
 path(c,[[left,Y(reading?fit[1]:point[1])],[left,ty+3]],'#aec8d5a0',1,[3,3])
 path(c,[[right,Y(reading?point[1]:fit[1])],[right,bottom-fs*.32]],'#aec8d5a0',1,[3,3])
 const ann=(x,y,str,col,align)=>{
  c.font='600 '+fs+'px Lato,system-ui,sans-serif';c.textAlign=align;c.strokeStyle='#112639';c.lineWidth=5;c.strokeText(str,x,y)
  label(c,str,x,y,col,fs,align)
 }
 ann(left-fs*.35,ty+fs*.5,reading?'Closest '+signed(fit[0]):'Meet '+signed(point[0]),reading?text:gold,'right')
 ann(min(right+fs*.4,w-pad-7*fs),bottom-fs*.25,reading?'Meet '+signed(point[0]):'Closest '+signed(fit[0]),reading?gold:text,'left')
 disk(c,dx,Y(fit[1]),5,text);disk(c,dx,Y(fit[1]),3,ink)
 mark(c,[cx,Y(point[1])],6,gold)
 const strip=bottom+fs*2.28
 path(c,[[pad,strip],[w-pad,strip]],'#496476',5)
 for(const [l,r] of intervals)if(l<=x1&&r>=x0)path(c,[[X(max(x0,l)),strip],[X(min(x1,r)),strip]],gold,5)
 label(c,'Within ±'+allowance.toFixed(2)+'°',pad,h-fs*1.84,gold,fs)
 label(c,rangesText(intervals),w-pad,h-fs*1.84,text,small?10:fs,'right')
 label(c,'Meet at ±'+turn.toFixed(3)+'°',pad,h-.53*fs,subtle,fs-1)
 label(c,'Parallel at ±'+parallel.toFixed(3)+'°',w-pad,h-.53*fs,subtle,fs-1,'right')
}
let coords
function depthPlot(c,w,h,d){
 fill(c,w,h)
 const {point:[x,y],lines}=DATA.series[0]
 const [az,el]=orbit.map(q=>q*rad),fs=clamp(w/52,11,18)
 // The trace frame uses right, down, toward the front cameras.
 const right=[cos(az),sin(az),0],eye=[-sin(az)*cos(el),cos(az)*cos(el),sin(el)],down=cross(eye,right)
 const rot=p=>[dot(right,p),dot(down,p),dot(eye,p)]
 coords??=panel.map(p=>DATA.basis.map(row=>dot(row,sub(p.slice(0,3),DATA.base))))
 const axis=[-25,25].map(z=>[x,y,z]),pts=coords.map(rot),[center,span]=rect([...pts,...axis.map(rot)])
 const s=min((w-56)/span[0],(h-98)/span[1])*zoom
 const uv=p=>[(p[0]-center[0])*s+w/2,(p[1]-center[1])*s+h/2,p[2]]
 const screen=p=>uv(rot(p)),pix=pts.map(p=>{const [u,v,z]=uv(p);return [u*d,v*d,z]})
 for(let j=-20;j<=20;j+=5)path(c,[screen([-48,j,0]),screen([32,j,0])],'#87adc13b')
 for(let j=-45;j<=30;j+=5)path(c,[screen([j,-20,0]),screen([j,20,0])],'#87adc13b')
 if(texture)c.drawImage(raster(Math.round(w*d),Math.round(h*d),pix,triangles,null,texture),0,0,w,h)
 path(c,axis.map(screen),gold,1.5,[4,4])
 const target=screen([x,y,depth])
 for(const [u,v] of lines){
  const p=screen([u,v,0])
  path(c,[p,target],ink,3);path(c,[p,target],aqua,1.2)
  disk(c,...p.slice(0,2),3,aqua)
 }
 mark(c,screen([x,y,0]),5,text)
 disk(c,...target.slice(0,2),5,gold)
 label(c,'PANEL   /   FREE DEPTH',15,fs*1.85,text,fs+1)
 label(c,'Trial '+signed(depth),w-15,fs*1.85,gold,fs,'right')
 label(c,'Projection  −41.0',15,h-15,text,fs)
 label(c,'Row spacings',w-15,h-15,subtle,fs,'right')
}
function originPoster(d){
 const w=1280,h=970,g=paper(w*d,h*d),c=g.getContext('2d')
 c.scale(d,d);c.fillStyle=ink;c.fillRect(0,0,w,h)
 label(c,'MH17    /    Could the three openings share an origin?',24,42,text,26)
 label(c,'If their long axes record projected paths, the least rotation needed for a common point is 0.655° per axis.',24,75,subtle,19)
 c.save();c.translate(0,96);originPlot(c,w,418);c.restore()
 const saved=orbit
 orbit=[-18,28]
 for(let i=0;i<2;i++){
  c.save();c.translate(20+i*630,531);c.beginPath();c.rect(0,0,610,290);c.clip()
  if(i)depthPlot(c,610,290,d)
  else detail(c,610,290,2,d)
  c.restore()
 }
 orbit=saved
 label(c,'J007   /   Jeroen Akkermans   ·   23 July 2014',20,850,subtle,16)
 label(c,'J010 mesh   /   Every depth on the dashed line fits equally well.',650,850,subtle,16)
 label(c,'The white ring minimizes the squared misses. The gold cross marks the smallest adjustment that makes the lines meet.',20,892,text,18)
 label(c,'Whole rims give crossings on the opposite side. One unit is a typical spacing between adjacent round marks on the panel.',20,923,subtle,18)
 label(c,'The recovered sheet can have changed shape. No trajectory, travel direction or aircraft-relative source has been verified.',20,951,subtle,18)
 return g
}
