import fs from 'node:fs'
import vm from 'node:vm'
const read=p=>fs.readFileSync(p,'utf8'),dir='evidence/texture/'
const rows=k=>read(dir+k+'.csv').trim().split('\n').slice(1).map(x=>x.split(','))
const spec=JSON.parse(read('src/texture.json')),data=JSON.parse(read(dir+'model.json'))
const contacts=rows('contacts').filter(([w,num,loss])=>+w===4&&+num===6&&+loss===.025)
const shared={plane:contacts[0].slice(5,9).map(Number),anchors:{}}
for(const row of contacts)if(row[3]==='pick')shared.anchors[row[4]]=row.slice(9,12).map(Number)
const scores={},adjusted={}
for(const [tag,n,z,match,other,dx,dy,count] of rows('depth')){
  const key=tag+n
  const buf=scores[key]??=Buffer.alloc(8*(2*spec.steps+1))
  const i=8*(spec.steps+Math.round(z/spec.dz))
  buf.writeInt16LE(Math.round(30000*match),i)
  buf.writeInt16LE(Math.round(30000*other),i+2)
  buf.writeInt8(+dx,i+4)
  buf.writeInt8(+dy,i+5)
  buf.writeUInt16LE(+count,i+6)
}
for(const k in scores)scores[k]=scores[k].toString('base64')
for(const [tag,n,...v] of rows('reprojected'))adjusted[tag+n]=v.map(Number)
const context=JSON.parse(read('evidence/joins/images.json')).J007
const diagonal=rows('diagonal').map(r=>+Number(r[5]).toFixed(3))
const panel={spec,data,scores,adjusted,shared,context,diagonal}
export const html=read('src/texture.html').replace('/*PAYLOAD*/',()=>JSON.stringify(panel))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Oversize surface viewer '+Buffer.byteLength(html))
fs.writeFileSync('texture.html',html)
console.log('Surface marks',Buffer.byteLength(html))
