import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const read=f=>fs.readFileSync(f,'utf8')
const obj=f=>JSON.parse(read('evidence/'+f+'.json'))
const model=obj('continuity/model'),t=obj('trace/model'),base=obj('skin-map/model'),photos={}
model.bounds=base.bounds
for(const [id,[l,u,r,b]] of Object.entries(model.bounds)){
 const buf=execFileSync('convert',['evidence/skin-map/'+id+'.png','-quality','91','webp:-'])
 photos[id]={w:r-l,h:b-u,src:'data:image/webp;base64,'+buf.toString('base64')}
}
const cloud=base.cloud.filter(([x,y])=>x>40&&x<224&&y>22&&y<193)
const marks=read('evidence/arc-landmark/refine.csv').trim().split('\n').map(s=>s.split(',')).filter(a=>a[1]==='4').map(r=>[r[0],r.slice(8,11).map(Number)])
const data={model,t,photos,cloud,marks}
export const html=read('src/continuity.html').replace('/*DATA*/',()=>JSON.stringify(data))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Continuity viewer over budget')
fs.writeFileSync('continuity.html',html)
