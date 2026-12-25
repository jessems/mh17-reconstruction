import fs from 'node:fs'
import {withAircraft} from './aircraft.mjs'
import {withGround} from './ground.mjs'
import {register} from './issues.mjs'
import vm from 'node:vm'
const src=name=>fs.readFileSync('src/'+name,'utf8')
const photos=Object.fromEntries(fs.readdirSync('evidence').filter(f=>f.endsWith('.jpg')).map(f=>[f.slice(0,-4),'data:image/jpeg;base64,'+fs.readFileSync('evidence/'+f).toString('base64')]))
for(const [id,file] of Object.entries({frameF:'nlr-020-70.jpg',frameG:'frame-g.png',field:'field.jpg',recess:'dsb-122-602.jpg',backing:'nlr-017-50.jpg'})){
  photos[id]='data:image/'+(file.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync('evidence/layers/'+file).toString('base64')
}
for(const [id,name] of Object.entries({outsideH:'frame-15904',outsideJ:'donetsk-110-copy',outsideK:'donetsk-115-copy',outsideS:'sky-3569611'})){
  photos[id]='data:image/jpeg;base64,'+fs.readFileSync('evidence/outside/'+name+'.jpg').toString('base64')
}
const pathData=JSON.parse(src('paths.json'))
for(const key of [...Object.keys(pathData.ids),'registered']){
  photos[key]='data:image/jpeg;base64,'+fs.readFileSync('evidence/paths/'+key+'.jpg').toString('base64')
}
for(const key of Object.keys(JSON.parse(src('streak.json')))){
  photos[key+'Streak']='data:image/png;base64,'+fs.readFileSync('evidence/paths/'+key+'-streak.png').toString('base64')
}
photos.J015Gap='data:image/png;base64,'+fs.readFileSync('evidence/paths/J015-gap.png').toString('base64')
for(const tile of ['J015',...Object.keys(JSON.parse(src('native.json')).tiles)]){
  photos[tile+'Native']='data:image/png;base64,'+fs.readFileSync('evidence/native/'+tile+'-detail.png').toString('base64')
}
const recorder=JSON.parse(src('recorder.json'))
for(const img of recorder.images){
  const id='dsb'+img.channel
  photos[id]='data:image/jpeg;base64,'+fs.readFileSync('evidence/cvr/'+id+'.jpg').toString('base64')
}
const model='const twoView='+src('estimate.json')+';\nconst profile='+src('profile.json')+';\n'+src('model.js')
const bundle=[model,'const tracks='+src('tracks.json')+';',src('lines.js'),'const photos='+JSON.stringify(photos),src('content.js'),src('render.js'),src('tracing.js'),'const photoData='+src('photo.json')+';',src('photographs.js'),'const marksRead='+src('layer-readings.json')+', layerStudy='+src('layers.json')+';',src('layers.js'),'const pathData='+JSON.stringify(pathData)+', pathPicks='+src('path-readings.json')+';','const reversePicks='+src('reverse-readings.json')+', reverseData='+src('reverse.json')+';','const rowTest='+src('row-test.json')+';','const streakData='+src('streak.json')+';',src('streak.js'),'const gapData='+src('gap.json')+';',src('gap.js'),'const threeData='+src('three.json')+';',src('three.js'),'const reliefData='+src('relief.json')+';',src('relief.js'),'const nativeData='+src('native.json')+', fourthData='+src('fourth.json')+';',src('native.js'),src('paths.js'),'const recorder='+JSON.stringify(recorder)+';',src('recorder.js'),'const issueLog='+JSON.stringify(register)+';',src('issues.js'),src('app.js')].join('\n')
new vm.Script(bundle)
fs.writeFileSync('photo-archive.html',withAircraft(withGround(src('template.html').replace('/*BUNDLE*/',()=>bundle))))
const {meshes,spread,angle,axes,station,factor}=vm.runInNewContext(model+';({meshes:meshList,spread,angle,axes:rulerAxes,station,factor})')
console.log({spread,angles:axes.map(angle),factor,stations:[236.5,655,888].map(station)})
// Export shared geometry as glTF. Transform body axes to glTF Y-up by a proper rotation.
const g={asset:{version:'2.0',generator:'MH17 physical evidence viewer'},scene:0,scenes:[{name:'Forward body and mapped boundaries',nodes:[]}],nodes:[],accessors:[],bufferViews:[],meshes:[],materials:[],buffers:[]}
let offset=0
const parts=[]
function accessor(arr,kind,bounds=false){
  const type=kind==='VEC3'?5126:5125,count=kind==='VEC3'?arr.length/3:arr.length
  const a={bufferView:g.bufferViews.length,componentType:type,count,type:kind}
  if(bounds){a.min=[Infinity,Infinity,Infinity];a.max=a.min.map(v=>-v)}
  for(let i=0;i<arr.length;i++){
    if(!Number.isFinite(arr[i]))throw Error('Invalid geometry')
    if(bounds){const j=i%3;a.min[j]=Math.min(a.min[j],arr[i]);a.max[j]=Math.max(a.max[j],arr[i])}
  }
  g.bufferViews.push({buffer:0,byteOffset:offset,byteLength:arr.byteLength,target:type===5126?34962:34963})
  parts.push(Buffer.from(arr.buffer));offset+=arr.byteLength
  return g.accessors.push(a)-1
}
for(const m of meshes){
  if(['short','estimates'].includes(m.layer))continue
  const {name,p,n,idx,color}=m
  for(let i=0;i<p.length;i+=3){
    for(const ar of [p,n]) [ar[i+1],ar[i+2]]=[ar[i+2],-ar[i+1]]
    if(Math.hypot(...n.slice(i,i+3))<.01)n[i+1]=1
  }
  if(name==='Forward shell'||name==='Station extension'){
    for(let j=0;j<idx.length;j+=3)[idx[j],idx[j+1]]=[idx[j+1],idx[j]]
    for(let j=0;j<n.length;j++)n[j]*=-1
  }
  if(idx.some(x=>x>=p.length/3))throw Error(name)
  const attrs={POSITION:accessor(p,'VEC3',true),NORMAL:accessor(n,'VEC3')}
  const mat=g.materials.push({name,doubleSided:true,pbrMetallicRoughness:{baseColorFactor:[...color.map(c=>(c/255)**2.2),1],metallicFactor:0,roughnessFactor:.74}})-1
  const mesh=g.meshes.push({name,primitives:[{attributes:attrs,indices:accessor(idx,'SCALAR'),material:mat}]})-1
  g.scenes[0].nodes.push(g.nodes.push({name,mesh})-1)
}
g.buffers.push({byteLength:offset})
const pad=(4-Buffer.byteLength(JSON.stringify(g))%4)%4
const json=Buffer.from(JSON.stringify(g)+' '.repeat(pad))
const u32=(...a)=>Buffer.from(new Uint32Array(a).buffer)
fs.writeFileSync('MH17.glb',Buffer.concat([u32(0x46546c67,2,28+offset+json.length,json.length,0x4e4f534a),json,u32(offset,0x004e4942),...parts]))
// Last, because the project page checks that every viewer exists.
await import('./hub.mjs')
