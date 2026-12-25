// Pack the measured coordinates and the unscaled crops into one offline study.
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
const read=f=>fs.readFileSync(f,'utf8')
const data=JSON.parse(read('src/p10-readings.json'))
const model=JSON.parse(read('evidence/p10/model.json'))
const photos={}
for(const name of Object.keys(data.crops)){
 photos[name]='data:image/png;base64,'+fs.readFileSync('evidence/p10/'+name+'.png').toString('base64')
}
assert(Object.keys(photos).length===8&&model.counts['4'][0]===8)
export const html=read('src/p10.html').replace('/*P10*/',()=>JSON.stringify({data,model,photos}))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
fs.writeFileSync('p10.html',html)
console.log('P10 relief study',Buffer.byteLength(html))
