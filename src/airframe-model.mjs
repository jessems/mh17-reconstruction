// Metres aft, starboard, up. Stations from the plan and elevation with linear interpolation.
export function airframe(S,fits,paneSegments=1){
 const parts={},PI=Math.PI, {sin,cos,sqrt,abs,max,min}=Math
 let group='Fuselage',color=0xe9eff5
 const white=0xf6f8fb, grey=0xb2bdcd, steel=0x8995aa, navy=0x183569, red=0xd72b3a, glass=0x19364d
 function tri(a,b,c,k=color){
  const u=b[0]-a[0],v=b[1]-a[1],w=b[2]-a[2],x=c[0]-a[0],y=c[1]-a[1],z=c[2]-a[2]
  const p=v*z-w*y,q=w*x-u*z,r=u*y-v*x,l=Math.hypot(p,q,r)
  if(l>1e-8)(parts[group]??=[]).push([a,b,c,k,[p/l,q/l,r/l]])
 }
 function quad(a,b,c,d,k=color){tri(a,b,c,k);tri(a,c,d,k)}
 function blend(a,b,t){return a.map((v,i)=>v+(b[i]-v)*t)}
 function at(rows,x){
  const i=rows.findIndex(p=>p[0]>=x)
  if(i<=0)return i<0?rows.at(-1):rows[0]
  const a=rows[i-1],b=rows[i]
  return blend(a,b,(x-a[0])/(b[0]-a[0]))
 }
 const profile=S.profile.map(([x,a,b,w])=>[(x-356.8)*62.94/541.4,(1006.4-(a+b)/2)/8.6,(b-a)/17.2,w*3.1/27.4])
 function skin(x,z,s,offset=0){
  const [,c,h,w]=at(profile,x)
  return [x,s*(w*sqrt(max(0,1-((z-c)/max(h,1e-8))**2))+offset),z]
 }
 function barrel(rows,centre,segments=52){
  let last
  for(const [x,r,z,k] of rows){
   const ring=Array.from({length:segments},(_,j)=>[x,centre+r*cos(2*PI*j/segments),z+r*sin(2*PI*j/segments)])
   if(last)for(let j=0;j<segments;j++){const n=(j+1)%segments;quad(last[j],last[n],ring[n],ring[j],k)}
   last=ring
  }
 }
 const stations=[...new Set([...profile.map(x=>x[0]),...Array.from({length:56},(_,i)=>i+1)])].sort((a,b)=>a-b)
 // Split the cross-section at the three paint boundaries to avoid floating stripes.
 for(const s of [-1,1]){
  let prev
  for(const x of stations){
   const [,c,h,w]=at(profile,x),t=min(1,max(0,(x-32)/21)),rise=max(0,(x-53)*.12)
   const bands=[-PI/2,...[-.58-t*2+rise,-.265-t*1.1+rise,.055+rise].map(z=>Math.asin(min(1,max(-1,(z-c)/max(h,.0001))))),PI/2]
   const ring=[]
   for(let k=0;k<4;k++){
    const count=[19,7,6,20][k]
    for(let j=0;j<count;j++){
     let a=bands[k]+(bands[k+1]-bands[k])*j/count
     ring.push([x,s*w*cos(a),c+h*sin(a)])
    }
   }
   ring.push([x,0,c+h])
   if(prev)for(let j=0;j<ring.length-1;j++)quad(prev[j],prev[j+1],ring[j+1],ring[j],j<19?grey:j<26?navy:j<32?red:white)
   prev=ring
  }
  for(let i=0;i<prev.length-1;i++)tri(prev[i],prev[i+1],[62.94,0,profile.at(-1)[1]],0x525f70)
 }
 function patch(x0,x1,z0,z1,s,k,off=.015,n=4){
  for(let j=0;j<n;j++){
   const a=z0+(z1-z0)*j/n,b=z0+(z1-z0)*(j+1)/n
   quad(skin(x0,a,s,off),skin(x1,a,s,off),skin(x1,b,s,off),skin(x0,b,s,off),k)
  }
 }
 group='Windows and door guides'
 for(const s of [-1,1]){
  for(const [start,count] of [[7.94,13],[19.4,7],[24.28,9],[30.28,10],[38.15,18]]){
   for(let j=0;j<count;j++){
    const x=start+j*.548,centre=skin(x,.416,s,.022)
    const ring=Array.from({length:12},(_,i)=>{
     const ang=i*PI/6,curve=a=>Math.sign(a)*abs(a)**.74
     return skin(x+.142*curve(cos(ang)),.416+.204*curve(sin(ang)),s,.018)
    })
    ring.forEach((p,i)=>tri(p,ring[(i+1)%12],centre,glass))
   }
  }
  for(const x of S.doors){
   for(const d of [-1,1]){
    patch(x+.59*d-.021,x+.59*d+.021,-.61,1.45,s,steel,.021,12)
    patch(x-.59,x+.59,.42+1.03*d-.024,.42+1.03*d+.024,s,steel,.022,1)
   }
   patch(x+.19,x+.33,.23,.59,s,glass)
   patch(x-.23,x+.08,.32,.39,s,steel)
  }
  // Windscreens wrap across the nose. A guide for orientation only.
  const pane=(x,a)=>{const [,c,h,w]=at(profile,x);return [x,s*(w+.025)*sin(a),c+(h+.025)*cos(a)]}
  function windshield(A,B,C,D){
   for(let j=0;j<6;j++){
    // Subdivide in both directions for close views so a long flat chord
    // across the windscreen does not disappear behind the curved nose.
    const atPane=(t,h)=>pane(...blend(blend(A,B,t),blend(D,C,t),h))
    for(let k=0;k<paneSegments;k++){
     const a=j/6,b=(j+1)/6,u=k/paneSegments,v=(k+1)/paneSegments
     quad(atPane(a,u),atPane(b,u),atPane(b,v),atPane(a,v),glass)
    }
   }
  }
  windshield([1.56,.024],[1.88,.77],[2.46,.73],[2.33,.022])
  windshield([1.92,.81],[2.40,1.16],[2.85,1.11],[2.49,.78])
  windshield([2.46,1.20],[3.09,1.35],[3.24,1.27],[2.91,1.14])
 }
 function foil(rows,s,vertical=false){
  const wing=rows===S.wing
  const chord=[0,.012,.037,.075,.105,.165,.27,.39,.54,.68,.73,.75,.86,.93,.97,1]
  const strips=[]
  for(let j=1;j<rows.length;j++){
   const n=Math.max(1,Math.ceil((rows[j][0]-rows[j-1][0])/2.6))
   for(let k=0;k<n;k++)strips.push(blend(rows[j-1],rows[j],k/n))
  }
  strips.push(rows.at(-1))
  function vertex([y,le,te,z],t,d){
   const len=te-le,thick=(vertical?.084:wing?.112:.095)*len*.5
   const h=thick*(.022+1.56*sqrt(t)*(1-t)*(2.03-.82*t))*d
   const camber=vertical?0:len*(.012*sin(PI*t)-.014*t)
   return vertical?[le+len*t,h,y]:[le+len*t,y*s,z+h+camber]
  }
  for(let j=1;j<strips.length;j++){
   const a=strips[j-1],b=strips[j]
   for(let i=1;i<chord.length;i++){
    const u=chord[i-1],v=chord[i]
    for(const d of [-1,1]){
     const k=vertical?(u===.73?0xb6c2cf:white):u<.105?0xb9c5d2:u===.73?steel:u>.73?0xd0d9e2:0xe2e9f0
     quad(vertex(a,u,d),vertex(b,u,d),vertex(b,v,d),vertex(a,v,d),k)
    }
    if(j===strips.length-1)quad(vertex(b,u,1),vertex(b,v,1),vertex(b,v,-1),vertex(b,u,-1),grey)
   }
   for(const t of [0,1])quad(vertex(a,t,1),vertex(b,t,1),vertex(b,t,-1),vertex(a,t,-1),grey)
  }
  return vertex
 }
 group='Vertical stabilizer'
 const vert=foil(S.fin,1,true)
 // Approximate red and dark blue areas on the fin from the intact photographs.
 group='Fin paint guide'
 for(const d of [-1,1])for(const sign of [-1,1]){
  function flag(u,t){
   const z=6.6+sign*t*2.04
   const row=at(S.fin,z)
   const f=.18+.58*u+.10*t*sign
   const [x,y]=vert(row,f,d)
   return [x,y+d*.015,z]
  }
  for(let i=0;i<10;i++){
   const t=i/10,b=(i+1)/10
   const bend=v=>.38*v*v
   for(const [u,v] of [[.02,.2],[.31,.95]]){
    const p=(x,t)=>flag(.5+(x-.5)*(1-.32*t)-bend(t)*sign,t)
    quad(p(u,t),p(v,t),p(v,b),p(u,b),sign===1?red:navy)
   }
  }
 }
 for(const s of [-1,1]){
  const side=s===1?'Right':'Left'
  group=side+' wing'
  foil(S.wing,s)
  group=side+' tailplane'
  foil(S.tail,s)
  group=side+' engine'
  const [x,lat,z]=S.engine,y=s*lat
  barrel([[x+.55,0,z],[x+.55,1.51,z,0x1c2b39],[x+.09,1.54,z,0x465770],[x,1.61,z,steel],
   [x+.02,1.71,z,0xdeebf5],[x+.15,1.79,z,0xc0cfde],[x+.46,1.84,z,grey],[x+1.32,1.91,z,white],
   [x+2.85,1.93,z,white],[x+4.86,1.72,z+.05,0xe3eaf1],[x+5,1.69,z+.05,steel],
   [x+5.02,1.46,z+.05,0x465564],[x+4.9,1.08,z+.05,0x283745],[x+5.44,1.04,z+.05,0x596775],
   [x+6.32,.85,z+.05,steel],[x+6.35,.61,z+.05,0x384452],[x+7.04,.08,z+.05,0x6f8291],[x+7.04,0,z+.05,0x344050]],y)
  barrel([[x+.08,0,z],[x+.10,.09,z,steel],[x+.46,.36,z,0x526174],[x+.555,.39,z,0x2f394d]],y,24)
  for(let j=0;j<22;j++){
   const p=(r,a)=>[x+.53,y+r*sin(a+j*PI/11),z+r*cos(a+j*PI/11)]
   quad(p(.34,0),p(1.5,.38),p(1.5,.55),p(.34,.16),0x435263)
  }
  group=side+' pylon'
  barrel([[21.7,.06,-1.01],[22.8,.26,-.91,grey],[25.8,.47,-.64,grey],[28,.4,-.6,grey],[31.9,.05,-.78,grey]],y,12)
 }
 // Raster-like glyphs on the two historically observed locations. Optional in viewer.
 group='Registration guides'
 const letters={'9':[14,17,17,15,1,2,12],M:[17,27,21,21,17,17,17],'-':[0,0,0,14,0,0,0],R:[30,17,17,30,20,18,17],D:[30,17,17,17,17,17,30]}
 for(const side of [-1,1]){
  const [cx,cz]=fits[side===1?'N13':'Z03'].registrationXZ
  ;[...'9M-MRD'].forEach((ch,i)=>letters[ch].forEach((bits,j)=>{
   for(let col=0;col<5;col++)if(bits&(16>>col)){
    const x=cx+side*(i*6+col-17)*.055,z=cz+(.5-j/6)*.255
    patch(x-.028,x+.028,z-.022,z+.022,-side,white,.037,1)
   }
  }))
 }
 return parts
}
