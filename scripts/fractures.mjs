import fs from 'node:fs'
import vm from 'node:vm'
const read=p=>fs.readFileSync(p,'utf8')
const model=JSON.parse(read('evidence/fractures/model.json'))
model.study=JSON.parse(read('src/fractures.json'))
export const html=read('src/fractures.html').replace('/*MODEL*/',()=>JSON.stringify(model))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
fs.writeFileSync('fractures.html',html)
console.log('Junction study',Buffer.byteLength(html))
