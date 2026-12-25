// Aircraft coordinates in metres, x aft, y starboard, z up. Diagram y increases downwards.
const rad=Math.PI/180, tau=Math.PI*2, clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
const mix=(a,b,t)=>a+(b-a)*t, add=(p,q)=>p.map((x,i)=>x+q[i]), sub=(p,q)=>p.map((x,i)=>x-q[i])
const mul=(p,k)=>p.map(x=>x*k), lerp=(p,q,t)=>p.map((x,i)=>mix(x,q[i],t))
const dot=(p,q)=>p[0]*q[0]+p[1]*q[1]+p[2]*q[2], norm=p=>mul(p,1/(Math.hypot(...p)||1))
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d]
const factor=.0254*(655-236.5)/(profile.stations[655]-profile.stations[236.5])
const X=u=>(u-105.073)*factor, Z=v=>(573.647-v)*factor, station=n=>X(profile.stations[n])
const shortEnd=9.6,longEnd=X(718)
const sections=new Map()
function ordinate(curves,u){
  const c=curves.find(c=>u<=c[3][0])||curves.at(-1)
  const f=(t,i)=>{const s=1-t;return c[0][i]*s*s*s+3*c[1][i]*s*s*t+3*c[2][i]*s*t*t+c[3][i]*t*t*t}
  let a=0,b=1
  for(let j=0;j<24;j++){let t=(a+b)/2;if(f(t,0)<u)a=t;else b=t}
  return Z(f((a+b)/2,1))
}
function section(x){
  if(!sections.has(x)){
    const u=x/factor+105.073,top=ordinate(profile.top,u),bot=ordinate(profile.bottom,u)
    sections.set(x,[(top+bot)/2,(top-bot)/2])
  }
  return sections.get(x)
}
// Circular transverse sections close the missing dimension. Never use them to fit a source.
function shell(x,a,h=0){
  const [c,r]=section(x)
  return [x,-(r+h)*Math.sin(a),c+(r+h)*Math.cos(a)]
}
function theta(x,z){const [c,r]=section(x);return Math.acos(clamp((z-c)/r,-1,1))}
const side=(x,z,k=1,h=0)=>shell(x,k*theta(x,z),h)
function diagram(u,v,k=1,h=0){return side(X(u),Z(v),k,h)}
const panes=profile.cockpit.map((quad,i)=>i? [quad[2],quad[0],quad[3],quad[1]]:[quad[2],quad[6],quad[1],quad[0]])
// The second side window is drawn with a different PDF quad winding.
panes[2]=[profile.cockpit[2][0],profile.cockpit[2][2],profile.cockpit[2][1],profile.cockpit[2][3]]
function glass(i,u,v,k=1,h=.016){
  const [a,b,c,d]=panes[i], [x,y]=lerp(lerp(a,b,u),lerp(c,d,u),v)
  if(i) return diagram(x,y,k,h)
  const [ox,oy]=lerp(b,d,v)
  return shell(X(x),k*mix(.019,theta(X(ox),Z(oy)),u),h)
}
// Original image pixels. These are selected visual features, not a census or ballistic pairs.
const panelPixels=[[142,150],[196,214],[243,283],[280,338],[300,441],[372,204],[381,288],[476,383],[478,191],[522,187],[618,295],[696,260],[769,282],[513,512],[530,545],[534,625],[380,636],[325,515]]
const panePixels=[[114,200],[182,203],[252,204],[175,239],[97,264],[354,182],[432,221],[399,249],[256,304],[111,366],[152,369],[230,386],[209,394],[261,443],[172,499],[230,502],[106,555],[264,616]]
// Place the photographed bottom sill joint at the midpoint between windows 2 and 3.
// A piecewise-linear sill follows the two slopes in Fig.12. Vertical registration is approximate.
function panelPoint([x,y]){
  const sill=x<397?238+.254*(x-397):238-.205*(x-397)
  return diagram(173.69+(x-397)*.030,541.34+Math.max(0,y-sill)*.038,1,.026)
}
function panePoint([x,y]){
  const v=clamp((629-y)/(629-(105-x*.19)),.03,.97)
  return glass(1,clamp((x-mix(34,79,v))/(mix(648,494,v)-mix(34,79,v)),.03,.97),v,1,.048)
}
const panel=panelPixels.map(panelPoint),pane=panePixels.map(panePoint)
const models=[
  ['TNO',[0,-2,3.7]],['NLR',[-.25,-3,3.7]],['Kyiv',[0,-4,4]],['Almaz-Antey',[-.40,-3.5,3.7]],
  ['Two-view',twoView.point]
]
const rulerAxes=[[[316,267],[738,228]],[[387,511],[825,408]]]
const rodAxes=[[[200,219],[318,320]],[[221,462],[317,521]]]
function angle([[x,y],[u,v]]){return Math.atan2(v-y,u-x)/rad}
const spread=Math.abs(angle(rulerAxes[0])-angle(rulerAxes[1]))
function fractureLines(k){
  const lines=k===1?profile.left:profile.right
  return Object.values(lines).map(path=>path.map(([x,y])=>diagram(x,k===1?y:837.78-y,k,.023)))
}
const traces=[...fractureLines(1),...fractureLines(-1)]
const meshList=[]
function mesh(name,color,layer='all'){
  let m={name,color,layer,p:[],n:[],idx:[]};meshList.push(m);return m
}
function patch(m,nu,nv,fn){
  let start=m.p.length/3
  for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){
    let p=fn(i/nu,j/nv),q=start+j*(nu+1)+i
    m.p.push(...p)
    if(i&&j)m.idx.push(q-nu-2,q-1,q,q-nu-2,q,q-nu-1)
  }
}
function tube(m,pts,r,sides=6){
  let b
  const rings=pts.map((p,i)=>{
    let tangent=norm(sub(pts[Math.min(i+1,pts.length-1)],pts[Math.max(i-1,0)]))
    if(!b)b=Math.abs(tangent[2])<.85?[0,0,1]:[1,0,0]
    const a=norm(cross(tangent,b));b=cross(a,tangent)
    const B=b
    return t=>add(p,add(mul(a,r*Math.cos(t)),mul(B,r*Math.sin(t))))
  })
  patch(m,sides,rings.length-1,(u,v)=>rings[Math.round(v*(rings.length-1))](u*tau))
}
const samples=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n))
function ring(m,x,h,r){tube(m,samples(112,t=>shell(x,tau*t,h)),r)}
function sphere(m,c,r){
  patch(m,12,8,(u,v)=>add(c,mul([Math.cos(u*tau)*Math.sin(v*Math.PI),Math.sin(u*tau)*Math.sin(v*Math.PI),Math.cos(v*Math.PI)],r)))
}
const hull=mesh('Forward shell',[213,225,231]),rear=mesh('Station extension',[213,225,231],'long')
const border=mesh('Glazing surround',[58,76,89]),glassMat=mesh('Flight deck glazing',[19,44,62])
const trim=mesh('Window trim',[143,160,170]),joints=mesh('Schematic panel seams',[116,137,153])
const more=mesh('Aft seams',[115,137,152],'long'),pass=mesh('Cabin glazing',[25,48,67])
const frame=mesh('Forward cut edge',[84,113,130],'short'),aftFrame=mesh('Aft cut edge',[84,113,130],'long')
const entry=mesh('Left skin photo landmarks',[255,148,62],'evidence'),win=mesh('Window photo landmarks',[255,148,62],'evidence')
const damage=mesh('Figure 67 diagram traces',[230,82,38],'fracture')
const blast=mesh('Right panel station limits',[248,144,65],'pressure')
const posMesh=mesh('Four model alternatives — not simultaneous',[41,208,229],'estimates')
patch(hull,128,136,(u,v)=>shell(shortEnd*v*v,tau*u))
patch(rear,128,44,(u,v)=>shell(mix(shortEnd,longEnd,v),tau*u))
for(const [m,end] of [[frame,shortEnd],[aftFrame,longEnd]]){
  ring(m,end,-.035,.05)
  patch(m,120,1,(u,v)=>shell(end-.003,u*tau,-.085*v))
}
for(const u of [144.232,207.383,258.7,310.83,371.11,431.39,506.74,566.71,612.23,672.51]){
  const x=X(u);ring(x>=shortEnd?more:joints,x,-.002,.005)
}
for(const k of [1,-1]){
  for(let i=0;i<3;i++){
    const f=(u,v,h)=>glass(i,u,v,k,h)
    patch(glassMat,20,16,(u,v)=>f(u,v,.016))
    for(const [u,v,a,b] of [[0,0,1,0],[1,0,1,1],[1,1,0,1],[0,1,0,0]]){
      const edge=h=>samples(20,t=>f(mix(u,a,t),mix(v,b,t),h))
      tube(border,edge(.013),.029)
      tube(trim,edge(.04),.009)
    }
  }
  for(const [index,[x,y,x1,y1]] of [...profile.doors,...profile.cabin].entries()){
    const isDoor=index<2,cx=(x+x1)/2,cy=(y+y1)/2
    const path=t=>{
      const pow=a=>Math.sign(a)*Math.pow(Math.abs(a),isDoor?.18:.64)
      return [cx+(x1-x)/2*pow(Math.cos(t)),cy+(y1-y)/2*pow(Math.sin(t))]
    }
    const rim=samples(40,t=>diagram(...path(t*tau),k,.008))
    if(isDoor){
      // Sample the long door edges so the line follows the body instead of cutting a chord.
      const edges=rim.splice(0)
      for(let j=1;j<edges.length;j++){
        const a=edges[j-1],b=edges[j]
        for(let f=0;f<12;f++)rim.push(side(mix(a[0],b[0],f/12),mix(a[2],b[2],f/12),k,.012))
      }
      rim.push(edges.at(-1))
    }
    tube(X(cx)<shortEnd?joints:more,rim,isDoor?.013:.012)
    if(!isDoor) patch(pass,40,4,(u,v)=>diagram(...lerp([cx,cy],path(tau*u),v),k,.008))
    else{
      const m=index?more:joints
      tube(m,[diagram(cx-4,cy+4,k,.018),diagram(cx+3,cy+4,k,.018)],.028)
      tube(m,samples(20,t=>diagram(cx+7+2*Math.cos(t*tau),cy-5+2*Math.sin(t*tau),k,.015)),.022)
    }
  }
}
for(const p of panel)sphere(entry,p,.028)
for(const p of pane)sphere(win,p,.022)
for(const [,p] of models)sphere(posMesh,p,.062)
for(const path of traces)tube(damage,path,.031)
const pressureBounds=[250,330].map(sta=>station(236.5)+(sta-236.5)*.0254)
for(const x of pressureBounds) tube(blast,samples(36,t=>shell(x,-Math.PI*t,.015)),.024)
function finish(m){
  const p=m.p,n=new Float32Array(p.length)
  for(let j=0;j<m.idx.length;j+=3){
    const a=m.idx[j]*3,b=m.idx[j+1]*3,c=m.idx[j+2]*3
    const v=cross(sub(p.slice(b,b+3),p.slice(a,a+3)),sub(p.slice(c,c+3),p.slice(a,a+3)))
    for(const i of [a,b,c]) for(let k=0;k<3;k++) n[i+k]+=v[k]
  }
  for(let j=0;j<n.length;j+=3){
    const h=Math.hypot(n[j],n[j+1],n[j+2])||1
    n[j]/=h;n[j+1]/=h;n[j+2]/=h
  }
  m.p=new Float32Array(p);m.n=n;m.idx=new Uint32Array(m.idx)
}
meshList.forEach(finish)
// Visibility is necessary for a direct first strike on an intact surface. It is not a hit prediction.
// Drop the small display offsets, then test each segment against the continuous section model.
const landmarks=[...panel,...pane].map(([x,y,z])=>{
  const [c,r]=section(x),k=r/Math.hypot(y,z-c)
  return [x,k*y,c+k*(z-c)]
})
function unobstructed(p,s,count=512){
  for(let i=1;i<count;i++){
    const t=i/count,x=mix(p[0],s[0],t)
    if(x<=0)break
    const [c,r]=section(x)
    if(Math.hypot(mix(p[1],s[1],t),mix(p[2],s[2],t)-c)<r-1e-7)return false
  }
  return true
}
const checks=models.map(([,s])=>[s,[s[0],-s[1],s[2]],[s[0],s[1],-s[2]]].map(source=>
  landmarks.map(p=>unobstructed(p,source))))
const countClear=arr=>arr.filter(Boolean).length
