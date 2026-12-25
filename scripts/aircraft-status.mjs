import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
import {transformSync} from 'esbuild'
import {airframe} from '../src/airframe-model.mjs'
import {placeOnSkin} from './skin-placement.mjs'
import {series} from './origin.mjs'
import {section,feasible} from '../src/projected-origin.mjs'
import assert from 'node:assert/strict'
const read=f=>fs.readFileSync(f,'utf8'),jsn=n=>JSON.parse(read(n+'.json'))
const S=jsn('src/airframe'),fits=jsn('evidence/airframe/fits')
const trace=jsn('evidence/trace/model'),marks=jsn('src/cockpit-damage'),side=jsn('src/cockpit-state').panel
const mount=jsn('evidence/origin/panel-frame')
const controls=trace.axes.filter(r=>r.kind==='outline'||r.view.split('+').length===3)
const normal=mount.panelToAircraft.map(r=>r[2]/mount.metresPerSpacing)
const toAircraft=([u,v])=>mount.panelToAircraft.map(r=>r[0]*u+r[1]*v+r[3])
const family=controls.map((r,i)=>{
 const {centre,bearing}=section(r),[x,y]=series[i].point,a=bearing*Math.PI/180
 const pt=[centre[0]+x*Math.cos(a)-y*Math.sin(a),centre[1]+x*Math.sin(a)+y*Math.cos(a)]
 assert(Math.hypot(...pt.map((v,j)=>v-mount.sourceXY[i][j]))<1e-6,'Refresh origin-aircraft.py')
 return {foot:toAircraft(pt),holes:r.C.map(toAircraft),centre:toAircraft(centre)}
})
const trials=read('evidence/origin/placement.csv').trim().split('\n').slice(1).map(row=>row.split(',').slice(5,11).map(Number))
assert.equal(trials.length,26)
family[0].foot.forEach((v,i)=>{
 assert(Math.abs(v-trials[0][i])<1e-7)
 assert(Math.abs(v+normal[i]-trials[0][i+3])<1e-7)
})
const cockpit=jsn('evidence/airframe/cockpit'),cloud=jsn('evidence/airframe/cockpit-points')
const field=jsn('evidence/wreckage/panel'),cal=jsn('evidence/wreckage/calibration').cameras.J010
assert.deepEqual(trace.camera.J010,cal.M)
const sum=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0)
function fieldXYZ(q){
 const xyz=trace.center.map((v,i)=>v+trace.unit*sum(trace.basis[i],q))
 return cal.M.map(row=>sum(row,[...xyz,1]))
}
const keys=['top','below','narrow'],studies=['P10','below','P11']
// Field-camera coordinates to the three-view tip frame, in row spacings.
const {centre,bearing}=section(trace.axes[0]),a=bearing*Math.PI/180
// Compare all four readings in ONE frame, without recentering the outlines.
const drawing=controls.map((r,g)=>r.C.map(([u,v],i)=>{
 const dir=r.angles[i]*Math.PI/180
 const vector=mount.panelToAircraft.map(row=>(row[0]*Math.cos(dir)+row[1]*Math.sin(dir))/mount.metresPerSpacing)
 const x=u-centre[0],y=v-centre[1]
 const line=[x*Math.cos(a)+y*Math.sin(a),y*Math.cos(a)-x*Math.sin(a),Math.tan(dir-a)]
 assert(Math.abs(sum(vector,normal))<1e-8&&Math.abs(Math.hypot(...vector)-1)<1e-8)
 for(const t of [-1,1]){
  const check=toAircraft([u+t*Math.cos(dir)/mount.metresPerSpacing,v+t*Math.sin(dir)/mount.metresPerSpacing])
  check.forEach((z,k)=>assert(Math.abs(z-family[g].holes[i][k]-t*vector[k])<1e-8))
 }
 return {vector,line}
}))
const table=['reading,opening,station,transverse,slope,aircraft_x,aircraft_y,aircraft_z,unit_x,unit_y,unit_z']
const lines=drawing.flat().map(({line:[x,y,m]},k)=>{
 const g=Math.floor(k/3),i=k%3
 table.push([g?controls[g].view:'tips',['P10','lower','P11'][i],x,y,m,...family[g].holes[i],...drawing[g][i].vector].join(','))
 return [m,y-m*x]
})
fs.writeFileSync('evidence/origin/extensions.csv',table.join('\n')+'\n')
const width=x=>{
 const y=lines.map(([m,b])=>m*x+b)
 return Math.max(...y)-Math.min(...y)
}
const crossings=lines.flatMap(([m,b],i)=>lines.slice(i+1).filter(([k])=>k!==m).map(([k,c])=>(c-b)/(m-k)))
const narrowest=crossings.reduce((p,q)=>width(p)<width(q)?p:q)
assert.equal(lines.length,12)
assert(width(narrowest-.001)>width(narrowest)&&width(narrowest+.001)>width(narrowest))
const widths=['station_spacings,width_spacings',...[narrowest,series[0].point[0],...Array.from({length:121},(_,i)=>i-60)].map(x=>[x,width(x)].join(','))]
fs.writeFileSync('evidence/origin/widths.csv',widths.join('\n')+'\n')
const base=fieldXYZ([...centre,0])
const basis=[[Math.cos(a),Math.sin(a),0],[-Math.sin(a),Math.cos(a),0],[0,0,1]].map(q=>
 fieldXYZ(q.map((v,i)=>v+(centre[i]||0))).map((v,i)=>(v-base[i])/trace.unit**2))
const gaps=read('evidence/origin/contact-variants.csv').trim().split('\n').slice(1).map(line=>{
 const [name,...values]=line.split(',')
 return [name,...values.map(Number)]
})
const poses=read('evidence/origin/placement.csv').trim().split('\n').slice(1)
const gapFits=[0,gaps.findIndex(g=>g[0]==='omit_cockpit_Z97-nose')].map((idx,i)=>{
 const [name,gap,...values]=gaps[idx]
 const [key,scale,...fields]=poses[idx].split(',')
 assert.equal(name,key)
 const A=i?cockpit.drop['Z97-nose'].matrix:cockpit.matrix
 const convert=p=>A.map(row=>sum(row,[...mount.fieldToMounted.map(r=>sum(r,[...p,1])),1]))
 const coord=([x,y,z])=>convert(trace.center.map((v,j)=>v+trace.unit*sum(trace.basis[j],[x,y,z])))
 const center=coord([...centre,0]),skin=values.slice(0,3)
 assert(Math.abs(Math.hypot(...center.map((v,k)=>v-skin[k]))-Math.abs(gap))<1e-7)
 assert(Math.hypot(...center.map((v,k)=>v-Number(fields[k])))<1e-7)
 const axes=controls.flatMap(r=>r.C.map(([x,y],j)=>{
  const t=r.angles[j]*Math.PI/180
  return [-1,1].map(s=>coord([x+s*.55*Math.cos(t)/scale,y+s*.55*Math.sin(t)/scale,0]))
 }))
 // J010 camera space to mounted cockpit via a rigid similarity.
 const fromCam=p=>convert([0,1,2].map(k=>cal.M.reduce((v,r,j)=>v+(p[j]-r[3])*r[k],0)))
 const t=fromCam([0,0,0])
 const transform=t.map((v,j)=>[...[0,1,2].map(k=>fromCam([+(k===0),+(k===1),+(k===2)])[j]-v),v])
 assert(Math.hypot(...fromCam(base).map((v,k)=>v-center[k]))<1e-6)
 return {center,skin,gap,axes,transform,hits:values.at(-1)}
})
assert.equal(gaps.length,26)
assert.equal(gaps.filter(row=>row.at(-1)>0).length,1)
trace.tips.forEach(([p,q],i)=>{
 const xyz=fieldXYZ(p.map((x,j)=>(x+q[j])/2)).map((v,j)=>v-base[j])
 for(const k of [0,1])assert(Math.abs(sum(basis[k],xyz)-series[0].lines[i][k])<1e-6)
})
const attached=placeOnSkin(airframe(S,fits,12).Fuselage,controls,mount.sourceXY,cal,centre)
gapFits.push(attached.onSkin)
export const model={S:Object.fromEntries(['profile','doors','wing','fin','engine','tail'].map(k=>[k,S[k]])),
 series,base,basis,normal:attached.groups[0].normal,
 family:attached.groups.map(({foot,holes,centre})=>({foot,holes,centre})),
 drawing:drawing.map((r,g)=>r.map(({line},i)=>({line,vector:attached.groups[g].vectors[i]}))),
 narrowest,spacing:attached.pitch,trials:attached.trials,
 gapFits,gaps:gaps.map(row=>row[1]),
 fits:Object.fromEntries(['N13','Z03'].map(k=>[k,{registrationXZ:fits[k].registrationXZ}])),
 guides:cockpit.guides,cloud:Buffer.from(new Int16Array(cloud.flatMap(r=>r.slice(1))).buffer).toString('base64'),
 field:trace.tips.map(pair=>pair.map(fieldXYZ)),angles:trace.axes[0].angles,
 left:studies.map(k=>side[k].H03),ends:keys.map(k=>['Left','Right'].map(s=>marks.tests[k+s][0])),
 rims:keys.map(k=>marks.outlines.J007[k]),pale:trace.tests[0].lines.J007.filter(q=>q[0]>=248&&q[0]<=335).map(([x,y])=>[x+529,y+374]),
 corners:[[125,18,785,536],[155,305,730,361]],count:field.vertices.length}
// Quantization in the field camera frame preserves its separate local scale.
model.mesh=Buffer.from(new Uint16Array([...field.vertices.flatMap(q=>q.map((v,i)=>Math.round(i<3?(v+3)*5000:v*65535))),...field.faces.flat()]).buffer).toString('base64')
for(const row of field.vertices)for(const x of row.slice(0,3))assert(x>=-3&&x<10.1)
const convert=(file,box,quality)=>execFileSync('convert',[file,'-crop',box[2]+'x'+box[3]+'+'+box[0]+'+'+box[1],'+repage',...(file.endsWith('H03.jpg')?['-resize','640x']:[]),'-strip','-quality',String(quality),'webp:-']).toString('base64')
model.pics=[convert('evidence/aircraft/H03.jpg',model.corners[0],79),fs.readFileSync('evidence/wreckage/J010-mini.webp').toString('base64'),convert('evidence/cockpit/J007.png',model.corners[1],89)]
const script='const DATA='+JSON.stringify(model)+';\n'+airframe.toString()+'\n'+feasible.toString()+'\n'+read('src/origin-view.js')+'\n'+read('src/aircraft-origin.js')+'\n'+read('src/all-lines.js')+'\n'+read('src/skin-gap.js')+'\n'+read('src/aircraft-core.js')+read('src/aircraft-status.js')
const js=transformSync('(()=>{'+script+'\n})()', {minify:true,charset:'utf8',target:'es2022'}).code
new vm.Script(js)
export const html=read('src/aircraft-status.html').replace('/*STATUS*/',()=>js)
console.log('Render in bytes',Buffer.byteLength(html))
if(Buffer.byteLength(html)>512000)throw Error('Too large')
fs.writeFileSync('aircraft-status.html',html)
fs.writeFileSync('aircraft-origin.html',html.replace('<body>','<body data-start="shared">'))
fs.writeFileSync('all-lines.html',html)
fs.writeFileSync('skin-contact.html',html.replace('<body>', '<body data-start="contact">'))
fs.writeFileSync('skin-gap.html',html.replace('<body>','<body data-start="gap">'))
fs.writeFileSync('origin-plot.html',html.replace('<body>','<body data-start="origin">'))
if(process.argv.includes('--png')){
 const {createRequire}=await import('node:module')
 const {createCanvas,loadImage}=createRequire(import.meta.url)('@napi-rs/canvas')
 const [hangar,tex,fieldPhoto]=await Promise.all([loadImage('evidence/aircraft/H03.jpg'),loadImage('evidence/wreckage/J010-texture.jpg'),loadImage('evidence/cockpit/J007.png')])
 function crop(im,[x,y,w,h]){
  const tile=createCanvas(w,h);tile.getContext('2d').drawImage(im,-x,-y);return tile
 }
 const scope=vm.createContext({console,atob,document:{createElement:()=>createCanvas(1,1)}})
 vm.runInContext(script.split('// Interactive controls')[0],scope)
 const engine=vm.runInContext('({setup,plane,detail,poster})',scope)
 engine.setup([crop(hangar,model.corners[0]),tex,crop(fieldPhoto,model.corners[1])])
 const file=engine.poster(2)
 fs.writeFileSync('aircraft-status.png',file.toBuffer('image/png'))
 const origin=vm.runInContext('originPoster(2)',scope)
 fs.writeFileSync('origin-plot.png',origin.toBuffer('image/png'))
 const shared=vm.runInContext('sharedPoster(2)',scope)
 fs.writeFileSync('aircraft-origin.png',shared.toBuffer('image/png'))
 const combined=vm.runInContext('linesPoster(2)',scope)
 fs.writeFileSync('all-lines.png',combined.toBuffer('image/png'))
 const skin=vm.runInContext('gapPoster(2)',scope)
 fs.writeFileSync('skin-gap.png',skin.toBuffer('image/png'))
 const corrected=vm.runInContext('gapPoster(2,true)',scope)
 fs.writeFileSync('skin-contact.png',corrected.toBuffer('image/png'))
 const small=createCanvas(1200,Math.round(file.height*1200/file.width))
 small.getContext('2d').drawImage(file,0,0,small.width,small.height)
 if(process.env.A)fs.writeFileSync(process.env.A+'/status.png',small.toBuffer('image/png'))
}
