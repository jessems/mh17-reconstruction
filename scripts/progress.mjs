import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
import {transformSync} from 'esbuild'
import {airframe} from '../src/airframe-model.mjs'
import {locate} from './hole-locations.mjs'
import {model} from './aircraft-status.mjs'
import {joint} from './jig-origin.mjs'
import {section} from '../src/projected-origin.mjs'
const read=f=>fs.readFileSync(f,'utf8'),obj=f=>JSON.parse(read('evidence/'+f+'.json'))
const T=obj('trace/model'),S=obj('skin-map/model'),C=obj('continuity/model')
const keep=['S','fits','cloud','guides','field','count','mesh']
const DATA=Object.fromEntries(keep.map(k=>[k,model[k]]))
DATA.family=[{centre:model.family[0].centre}]
const {bearing,centre}=section(T.axes[0]),a=bearing*Math.PI/180
// Return every reading, including the jig variants, to the same July panel frame.
DATA.lines=Object.entries(joint.fixed).flatMap(([id,axes])=>axes.map(([u,v,angle],i)=>[
 centre[0]+u*Math.cos(a)-v*Math.sin(a),centre[1]+u*Math.sin(a)+v*Math.cos(a),angle+bearing,i,id]))
DATA.polys=T.polys.J007
DATA.turn=joint.groups.all.turn
DATA.origin=centre
DATA.targets=[model.series[0].point,...['july','all'].map(k=>[joint.groups[k].x,joint.groups[k].y])].map(([x,y])=>[
 centre[0]+x*Math.cos(a)-y*Math.sin(a),centre[1]+x*Math.sin(a)+y*Math.cos(a),x])

DATA.rim=Object.values(C.stations).map(s=>[s.edge,s.profiles.rim,s.profiles.free])
DATA.tip=T.tips
DATA.dense=Buffer.from(S.cloud.flatMap(([u,v,h,g])=>[u/2,v/2,h+128,g])).toString('base64')
DATA.features=read('evidence/arc-landmark/refine.csv').split('\n').map(s=>s.split(',')).filter(r=>r[1]==='4').map(r=>r.slice(8,11).map(Number))
DATA.height=Object.values(S.regions).map(q=>[...q.median,q.surface])
DATA.points=S.partitions[0]
const rear=obj('rear-path/model'),{A,C:low}=JSON.parse(read('src/p10-readings.json')).marks
DATA.edges={A,C:low}
DATA.rear={F:rear.F,photo:[0,4].map(i=>rear.markPixels[i][0].map((n,j)=>n-[476,622][j]+.5)),marks:[rear.marks[0],rear.marks[4]],tests:[0,4].map(i=>({x:rear.tests[i].x})),rings:rear.rings}
const photos=[
 ['airframe/N13.webp',480,80],['wreckage/J010-mini.webp',555,79],['aircraft/H03.jpg',432,78,'785x536+125+18'],
 ['skin-map/J007.png',642,87,'606x364+100+200'],['jig-rims/nlr64.png',370,83],
 ['p10/J007.png',260,93],['p10/J014.png',145,93],['skin-map/J008.png',234,89,'234x229+138+107'],
 ['p10/J012.png',190,94],['p10/J015.png',160,94],['behind/J058.png',310,83,'310x270+476+622']
]
DATA.holes=locate(model,T,centre,photos)
DATA.pics=photos.map(([src,size,q,crop])=>execFileSync('convert',['evidence/'+src,...(crop?['-crop',crop,'+repage']:[]),'-resize',size+'x>','-strip','-quality',String(q),'webp:-']).toString('base64'))
DATA.n13=obj('airframe/sources').N13.page
// Lossless delta coding keeps all measured panel samples in the inline tour.
const unpacked=new Uint16Array(Uint8Array.from(Buffer.from(DATA.mesh,'base64')).buffer)
const packed=[]
for(const [i,v] of unpacked.entries()){
 const delta=v-(unpacked[i-(i<DATA.count*5?5:1)]||0)
 let x=delta<0?-2*delta-1:2*delta
 while(x>=128){packed.push((x&127)|128);x>>>=7}
 packed.push(x)
}
function unpackMesh(bytes,count){
 const values=[]
 let shift=0,x=0
 for(const b of bytes){
  x|=(b&127)<<shift
  if(b&128){shift+=7;continue}
  const i=values.length
  values.push((values[i-(i<count*5?5:1)]||0)+((x>>>1)^-(x&1)))
  shift=x=0
 }
 return new Uint16Array(values)
}
if(!Buffer.from(unpackMesh(packed,DATA.count).buffer).equals(Buffer.from(unpacked.buffer)))throw Error('Mesh round trip failed')
DATA.mesh=Buffer.from(packed).toString('base64')
const renderer=read('src/aircraft-core.js').replace('unpack(DATA.mesh,Uint16Array)','unpackMesh(unpack(DATA.mesh,Uint8Array),DATA.count)')
if(!renderer.includes('unpackMesh('))throw Error('Check mesh decoder')
const code='const DATA='+JSON.stringify(DATA,(_,v)=>typeof v==='number'?+v.toFixed(7):v)+';\n'+airframe.toString()+'\n'+unpackMesh.toString()+'\n'+renderer+'\n'+read('src/tour.js')+'\n'+read('src/progress.js')+'\n'+read('src/locator.js')
const js=transformSync('(()=>{'+code+'\n})()', {minify:true,charset:'utf8',target:'es2022'}).code
new vm.Script(js)
export const html=read('src/progress.html').replace('/*APP*/',()=>js)
console.log('Research overview',Buffer.byteLength(html))
if(Buffer.byteLength(html)>512000)throw Error('Overview exceeds size budget')
fs.writeFileSync('progress.html',html)
export const locator=html.replace('<body>', '<body data-start="p10">').replace('<title>MH17 · Guided investigation</title>','<title>MH17 · Find an opening</title>')
fs.writeFileSync('holes.html',locator)
fs.writeFileSync('rims.html',locator.replace('data-start="p10"','data-start="h2"'))
