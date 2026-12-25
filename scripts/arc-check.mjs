import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const read=f=>fs.readFileSync(f,'utf8')
const obj=f=>JSON.parse(read('evidence/'+f+'.json'))
const model=obj('five/viewer'),t=obj('trace/model'),base=obj('skin-map/model'),photos={}
for(const [id,[l,u,r,b]] of Object.entries(model.bounds)){
 const buf=execFileSync('convert',['evidence/skin-map/'+id+'.png','-quality','91','webp:-'])
 photos[id]={w:r-l,h:b-u,src:'data:image/webp;base64,'+buf.toString('base64')}
}
const cloud=base.cloud.filter(([ix,iy])=>ix<223&&iy<205)
const data={model,t,photos,cloud,wide:obj('five/wide-shifts'),limited:obj('five/shifts'),joint:obj('five/joint')}
export const html=read('src/arc-check.html').replace('/*DATA*/',()=>JSON.stringify(data))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Arc viewer over budget')
fs.writeFileSync('arc-check.html',html)
