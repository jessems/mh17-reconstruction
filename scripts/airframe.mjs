import fs from 'node:fs'
import {transformSync} from 'esbuild'
import {airframe} from '../src/airframe-model.mjs'
const base='evidence/airframe/',read=p=>fs.readFileSync(p,'utf8'),json=p=>JSON.parse(read(p))
const S=json('src/airframe.json'),fits=json(base+'fits.json'),meta=json(base+'sources.json')
const html=read('src/airframe.html'),viewer=read('src/airframe-view.js')
const picks=json('src/airframe-cockpit.json'),rims=json('evidence/aircraft/windows.json')
const cockpit={...json(base+'cockpit.json'),picks,points:json(base+'cockpit-points.json'),
 mounted:picks.guides.map(([i,j])=>rims[i].points[j].obs.find(x=>x[0]==='D590').slice(1,3)),
 link:json('evidence/aircraft/cameras.json').nose.D590.url}
const nose=json('evidence/aircraft/nose-points.json')
cockpit.links=Object.fromEntries(Object.entries(json('evidence/aircraft/cameras.json').nose).map(([id,v])=>[id,v.url]))
const ids=Object.keys(cockpit.links)
for(const q of cockpit.points)q.push(nose[q[0]-1].at(-1).reduce((mask,[id])=>mask|(1<<ids.indexOf(id)),0))
const assets=Object.fromEntries(fs.readdirSync(base).filter(p=>p.endsWith('.webp')).map(p=>[p.split('.')[0],'data:image/webp;base64,'+fs.readFileSync(base+p).toString('base64')]))
export function intact(embed=false){
 const js=transformSync('(()=>{const {S,meta,fits,assets,embed,cockpit}='+JSON.stringify({S,meta,fits,assets,embed,cockpit})+';\n'+airframe.toString()+'\n'+viewer+'\n})()', {minify:true,charset:'utf8',target:'es2022'}).code
 return html.replace('/*FRAME*/',()=>js)
}
function glb(){
 const model=airframe(S,fits)
 const g={asset:{version:'2.0',generator:'9M-MRD photograph study'},extras:{scope:'Approximate intact reference only. No wreckage placement.',axes:'metres [aft from nose, up, port]',source:S.boeing},scene:0,scenes:[{nodes:[]}],nodes:[],meshes:[],accessors:[],bufferViews:[],buffers:[],materials:[{name:'Airframe colours',doubleSided:true,pbrMetallicRoughness:{roughnessFactor:.82,metallicFactor:0}}]}
 const blocks=[];let offset=0
 function attribute(values,bounds=false){
  const a=new Float32Array(values),b=Buffer.from(a.buffer),view=g.bufferViews.push({buffer:0,byteOffset:offset,byteLength:b.length,target:34962})-1
  const spec={bufferView:view,componentType:5126,count:a.length/3,type:'VEC3'}
  if(bounds){
   spec.min=[Infinity,Infinity,Infinity];spec.max=spec.min.map(v=>-v)
   a.forEach((v,i)=>{const j=i%3;spec.min[j]=Math.min(v,spec.min[j]);spec.max[j]=Math.max(v,spec.max[j])})
  }
  offset+=b.length;blocks.push(b)
  return g.accessors.push(spec)-1
 }
 for(const [name,faces] of Object.entries(model)){
  const pos=[],norm=[],rgb=[]
  for(const [a,b,c,k,n] of faces)for(const [x,y,z] of [a,b,c]){
   pos.push(x,z,-y);norm.push(n[0],n[2],-n[1])
   rgb.push(...[k>>16,k>>8&255,k&255].map(v=>(v/255)**2.2))
  }
  const attributes={POSITION:attribute(pos,true),NORMAL:attribute(norm),COLOR_0:attribute(rgb)}
  const mesh=g.meshes.push({name,primitives:[{attributes,material:0}]})-1
  g.scenes[0].nodes.push(g.nodes.push({name,mesh})-1)
 }
 g.buffers.push({byteLength:offset})
 const str=JSON.stringify(g),j=Buffer.from(str+' '.repeat((4-Buffer.byteLength(str)%4)%4))
 const header=(...v)=>Buffer.from(Uint32Array.from(v).buffer)
 return Buffer.concat([header(0x46546c67,2,28+j.length+offset,j.length,0x4e4f534a),j,header(offset,0x004e4942),...blocks])
}
export function buildIntact(){
 const page=intact()
 if(page.length>512000)throw Error('airframe viewer too large')
 fs.writeFileSync('whole.html',page);fs.writeFileSync(base+'9M-MRD.glb',glb())
 console.log('Full aircraft reference',page.length)
 return intact(true)
}
