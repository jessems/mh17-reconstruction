// A single offline P11 comparison for the thread, the aircraft tabs and the main reconstruction.
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
const read=f=>fs.readFileSync(f,'utf8')
const folder='evidence/p11/'
const model=JSON.parse(read(folder+'model.json'))
const {displayCrops,additionalCrops}=JSON.parse(read('src/p11-readings.json'))
const photos={}
for(const n of [...model.views,...Object.keys(additionalCrops)]){
 photos[n]='data:image/png;base64,'+fs.readFileSync(folder+n+'.png').toString('base64')
}
const matches={}
for(const line of read(folder+'green.csv').trim().split('\n').slice(1)){
 const [id,pad,,count]=line.split(',').map(Number)
 ;(matches[pad]??=[])[id-1]=count
}
assert(model.views.length===3&&Object.keys(photos).length===8)
export const html=read('src/p11.html').replace('/*P11*/',()=>JSON.stringify({model,displayCrops,photos,matches}))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
fs.writeFileSync('p11.html',html)
console.log('P11 visibility study',Buffer.byteLength(html))
