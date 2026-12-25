import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {closest} from '../src/line-fit.mjs'
const {createCanvas,loadImage}=createRequire(import.meta.url)('@napi-rs/canvas')
const read=k=>JSON.parse(fs.readFileSync('evidence/'+k+'.json','utf8'))
const {ids,zones,fits,normals}=read('prediction/model'),features=read('assembly/features')
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),sub=(a,b)=>a.map((v,i)=>v-b[i]),norm=a=>Math.hypot(...a)
assert.deepEqual(Object.values(zones).flat().sort(),[...new Set(ids)].sort())
for(const [k,m] of Object.entries(fits)){
 const held=zones[k]||[]
 const rows=ids.flatMap((id,i)=>held.includes(id)?[]:features[id].axes.map((a,view)=>({index:i,view,a,n:normals[i],p:features[id].x})))
 for(const [method,q] of Object.entries(m)){
  if(method==='surface'||method==='tilt')assert(norm(sub(closest(rows,0,method==='tilt').point,q.p))<1e-8)
  const errors=ids.map((id,i)=>{
   const v=q.p?sub(q.p,features[id].x):q.dir,n=normals[i],u=sub(v,n.map(t=>t*dot(n,v)))
   return features[id].axes.reduce((s,a)=>s+Math.acos(Math.min(1,Math.abs(dot(a,u)/norm(u))))*60/Math.PI,0)
  })
  assert(norm(sub(errors,q.errors))<1e-5)
  if(held.length)assert(Math.abs(held.reduce((s,id)=>s+errors[ids.indexOf(id)],0)/held.length-q.test)<1e-6)
 }
}
class El{
 children=[]
 append(...x){this.children.push(...x)}
 setAttribute(k,v){this[k]=v}
}
const el={scene:createCanvas(1,1),others:{checked:true}},c=el.scene
const document={getElementById:id=>el[id]??=new El(),createElement:t=>t==='canvas'?createCanvas(1,1):new El()}
const save=k=>{if(process.argv[2])fs.writeFileSync(process.argv[2]+'/prediction'+k+'.jpg',c.toBuffer('image/jpeg',95))}
c.clientWidth=715;c.clientHeight=370
const s=fs.readFileSync('prediction-preview.html','utf8').split('<script>')[1].split('</script>')[0]
const script=s.replace('const im=new Image();im.src=p.src;await im.decode()','const im=await loadImage(Buffer.from(p.src.split(",")[1],"base64"))').split('boot().catch')[0]+'boot()'
await vm.runInNewContext(script,{atob,console,Buffer,document,window:{devicePixelRatio:1},loadImage,Response,Blob,DecompressionStream,Option:El,ResizeObserver:class{observe(){}}})
assert.equal(el.chart.children.length,5)
save('main')
console.log(el.story.textContent,el.total.textContent)
el.chart.children[1].onclick();assert(el.story.textContent.includes('4.3°'));save('P10')
c.clientWidth=350;c.clientHeight=320;el.reset.onclick();save('mobile')
for(const value of ['point','parallel','tilt','surface']){
 el.model.onchange({target:{value}})
 for(const [id,values] of [['zone',Object.keys(fits)],['pose',['fixedScale','side','front']]])for(const key of values){
  el[id].onchange({target:{value:key}})
  assert(!/NaN|undefined/.test(el.story.textContent))
 }
}
console.log('Verified predictions, distances, five folds and display controls')
