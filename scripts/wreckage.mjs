import fs from 'node:fs'
import {gzipSync} from 'node:zlib'
import {transformSync} from 'esbuild'
const base='evidence/wreckage/'
const read=p=>fs.readFileSync(p,'utf8'),json=p=>JSON.parse(read(p)),bytes=p=>fs.readFileSync(base+p)
const sources=json(base+'sources.json'),regions=json('src/field-regions.json'),cameras=json(base+'calibration.json').cameras
const pieces=[
 {id:'panel',name:'Roadside panel',test:'5,036 of 5,181 checks landed on a surface. The median miss was 1.9 px and the largest was 88.8 px.',text:'The lower red and blue edges have fewer depth measurements than the torn grey surface. The missing centre stays open.',day:'23 July',pos:[-.83,0,0],width:1.82},
 {id:'marking',name:'Folded MRD section',test:'60 of 86 checks landed on a surface. The median miss was 15.9 px and the largest was 125.6 px. The folds are approximate.',text:'Three separate surface patches share one camera frame. Two readings on the exposed rib disagree with the scale from the painted skin. The joins remain open.',day:'20 July',pos:[.94,.52,0],width:1.24},
 {id:'yard',name:'Ribbed structure',test:'636 of 653 checks landed on a surface. The median miss was 2.3 px and the largest was 41.6 px.',text:'The raised ribs and exposed insulation are seen from the yard. The back and parts outside the photographs are missing. A rib visible in the texture may lack independent depth.',day:'23 July',pos:[.94,-.5,0],width:1.55}
]
function glb(items){
 const g={asset:{version:'2.0',generator:'MH17 field surface study'},extensionsUsed:['KHR_materials_unlit'],scene:0,scenes:[{nodes:[]}],nodes:[],meshes:[],accessors:[],textures:[],images:[],materials:[],bufferViews:[],buffers:[],extras:{scope:'Independent local reconstructions. Display sizes and positions are arbitrary. No measured thickness or reverse surface. No geographic or aircraft placement.',credit:'Jeroen Akkermans, July 2014',audit:'FIELD.md'}}
 let offset=0
 const blocks=[]
 g.materials.push({name:'Unobserved reverse · display tint only',pbrMetallicRoughness:{baseColorFactor:[.14,.2,.25,1],metallicFactor:0,roughnessFactor:1},extensions:{KHR_materials_unlit:{}}})
 function block(buf,target){
  const id=g.bufferViews.push({buffer:0,byteOffset:offset,byteLength:buf.length,...target&&{target}})-1
  const pad=(4-buf.length%4)%4;blocks.push(buf,Buffer.alloc(pad));offset+=buf.length+pad;return id
 }
 function attr(rows,n=1,bounds=false){
  const a=n===1?new Uint16Array(rows.flat()):new Float32Array(rows.flat())
  const spec={bufferView:block(Buffer.from(a.buffer),n===1?34963:34962),componentType:n===1?5123:5126,type:['','SCALAR','VEC2','VEC3'][n],count:a.length/n}
  if(bounds){
   spec.min=[Infinity,Infinity,Infinity];spec.max=[-Infinity,-Infinity,-Infinity]
   a.forEach((v,i)=>{let j=i%3;spec.min[j]=Math.min(spec.min[j],v);spec.max[j]=Math.max(spec.max[j],v)})
  }
  return g.accessors.push(spec)-1
 }
 for(const p of items){
  const r=regions[p.id],m=json(base+p.id+'.json'),anchors=json(base+p.id+'-anchors.json')
  const ids=[...new Set(anchors.flatMap(a=>a.obs.map(q=>q[0])).concat(r.ref))].sort()
  const low=[0,1,2].map(j=>Math.min(...m.vertices.map(v=>v[j]))),high=[0,1,2].map(j=>Math.max(...m.vertices.map(v=>v[j])))
  const centre=low.map((a,j)=>(a+high[j])/2),s=(items.length===1?2:p.width)/(high[0]-low[0])
  const coords=m.vertices.map(v=>[(v[0]-centre[0])*s,(centre[1]-v[1])*s,(centre[2]-v[2])*s])
  const source=g.images.push({bufferView:block(bytes(r.ref+'-texture.jpg')),mimeType:'image/jpeg',name:r.ref})-1
  const texture=g.textures.push({source})-1
  const material=g.materials.push({name:r.ref+' · field image',pbrMetallicRoughness:{baseColorTexture:{index:texture},metallicFactor:0,roughnessFactor:1},doubleSided:false,extensions:{KHR_materials_unlit:{}}})-1
  const tri=m.faces.map(([a,b,c])=>[a,c,b])
  const attributes={POSITION:attr(coords,3,true),TEXCOORD_0:attr(m.vertices.map(v=>v.slice(3)),2)}
  const mesh=g.meshes.push({name:p.name,primitives:[{attributes,indices:attr(tri),material},{attributes:{POSITION:attributes.POSITION},indices:attr(m.faces),material:0}]})-1
  g.scenes[0].nodes.push(g.nodes.push({mesh,name:p.name,translation:items.length===1?[0,0,0]:p.pos,extras:{cameraCentre:centre,displayScale:s,axes:'x right, y up, z toward reference camera after centring',texture:r.ref,photos:ids.map(id=>[id,sources[id].url]),sourceTable:p.id+'-anchors.json'}})-1)
 }
 g.buffers.push({byteLength:offset})
 const str=JSON.stringify(g),j=Buffer.from(str+' '.repeat((4-Buffer.byteLength(str)%4)%4))
 const head=(...v)=>Buffer.from(Uint32Array.from(v).buffer)
 return Buffer.concat([head(0x46546c67,2,28+j.length+offset,j.length,0x4e4f534a),j,head(offset,0x004e4942),...blocks])
}
function data(small){
 const images={},src={}
 const collection=pieces.map(p=>{
  const r=regions[p.id],m=json(base+p.id+(small?'-small':'')+'.json'),A=json(base+p.id+'-anchors.json')
  const ids=[r.ref,...new Set(A.flatMap(a=>a.obs.map(t=>t[0])).filter(t=>t!==r.ref).sort())]
  for(const n of ids){
   src[n]=sources[n].url
   images[n]='data:image/webp;base64,'+bytes(n+(small?'-thumb':'')+'.webp').toString('base64')
  }
  const Z=cameras[r.ref].M[2];const rows=A.map((a,i)=>[i,Math.round(a.xy[0]*10),Math.round(a.xy[1]*10),Math.round((a.world.reduce((sum,x,j)=>sum+Z[j]*x,Z[3]))*1e5),...a.obs.flatMap(([id,x,y])=>[ids.indexOf(id),Math.round(x),Math.round(y)])])
  const step=small?Math.max(1,Math.ceil(rows.length/125)):1
  const chosen=rows.filter((a,i)=>i%step===0||String(A[i].origin).startsWith('click'))
  const depth=m.vertices.map(v=>Math.round(v[2]*1e5))
  const tex=small?'data:image/webp;base64,'+bytes(r.ref+'-mini.webp').toString('base64'):'data:image/jpeg;base64,'+bytes(r.ref+'-texture.jpg').toString('base64')
  return {...p,ids,w:r.width,h:r.height,origin:r.origin,f:cameras[r.ref].focal,k:cameras[r.ref].k,
   points:chosen,count:A.length,verts:m.vertices.map((v,i)=>[Math.round(v[3]*r.width),Math.round(v[4]*r.height),depth[i],Math.round(m.distance[i])]),faces:m.faces,tex}
 })
 return {small,collection,images,src}
}
function page(small){
 const {collection,images,src}=data(small)
 const pics=collection.map(p=>{const s=p.tex;delete p.tex;return s})
 const payload=gzipSync(JSON.stringify({collection,src,small}),{level:9}).toString('base64')
 const js=transformSync('(async()=>{const B=Uint8Array.from(atob("'+payload+'"),c=>c.charCodeAt(0));const {collection,src,small}=await new Response(new Blob([B]).stream().pipeThrough(new DecompressionStream("gzip"))).json();const pics='+JSON.stringify(pics)+',images='+JSON.stringify(images)+';\n'+read('src/field-view.js')+'\n})()', {target:'es2022',minify:true,charset:'utf8'}).code
 return read('src/field.html').replace('/*FIELD*/',()=>js)
}
export function buildField(){
 for(const p of pieces)fs.writeFileSync(base+p.id+'.glb',glb([p]))
 fs.writeFileSync('Wreckage.glb',glb(pieces))
 const compact=page(true),large=page(false)
 console.log('Crash site meshes',compact.length,large.length)
 if(compact.length>512000)throw Error('Field preview size')
 fs.writeFileSync('wreckage-preview.html',compact)
 fs.writeFileSync('wreckage.html',large)
 return large
}
