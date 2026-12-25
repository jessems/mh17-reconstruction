import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const read=file=>fs.readFileSync(file,'utf8')
const m=JSON.parse(read('evidence/skin-map/model.json'))
const photos={}
for (const [id,[x,y,r,b]] of Object.entries(m.bounds)){
 const buf=execFileSync('convert',['evidence/skin-map/'+id+'.png','-quality','90','webp:-'])
 photos[id]={w:r-x,h:b-y,src:'data:image/webp;base64,'+buf.toString('base64')}
}
export const html=read('src/skin-map.html').replace('/*DATA*/',()=>JSON.stringify({m,photos}))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Sheet viewer exceeds embed budget')
fs.writeFileSync('skin-map.html',html)
