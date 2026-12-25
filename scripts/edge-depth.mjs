import fs from 'node:fs'
import vm from 'node:vm'
const read=f=>fs.readFileSync(f,'utf8'),dir='evidence/edge-depth/'
const model=JSON.parse(read(dir+'model.json'))
const src=JSON.parse(read('src/edge-depth.json'))
model.source={...src,front:Object.fromEntries(Object.keys(src.label).map(k=>[k,src.front[k]])),first:undefined}
model.pairs=read(dir+'pairs.csv').trim().split('\n').slice(1).map(line=>line.split(','))
export const html=read('src/edge-depth.html').replace('/*PAYLOAD*/',()=>JSON.stringify(model))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Oversize edge viewer')
fs.writeFileSync('edge-depth.html',html)
console.log('Edge geometry',Buffer.byteLength(html))
