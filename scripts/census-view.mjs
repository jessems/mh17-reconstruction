import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
const dir='evidence/census/',read=p=>fs.readFileSync(p,'utf8'),json=p=>JSON.parse(read(dir+p+'.json'))
const data=json('data'),axes=json('axes'),fit=json('convergence'),rims=JSON.parse(read('src/census-rims.json'))
const stable=fit.results.find(r=>r.set==='stable').ids
const img=name=>'data:image/webp;base64,'+fs.readFileSync(dir+name+'.webp').toString('base64')
let count=0
for(const r of data.rows){
 const t=axes[r.id]
 if(t){
  const q=t.runs[1]
  r.test={spread:q.spread,change:t.change,min:Math.min(...q.ratio),stable:stable.includes(r.id)}
 }
 r.placed=fit.placed.some(q=>q.id===r.id)
 for(const [v,m] of Object.entries(r.measure)){
  count++
  assert(m.tile>=0&&data.sources[v])
  const {width,grid}=data.sources[v],p=r.pts[v],scale=width/grid
  if(t){
   const k=['J007','J012','J015'].indexOf(v)
   if(k>=0)m.rim=rims[r.id][k].map(pt=>pt.map((x,i)=>Math.round(scale*p[i])+(x-[110,90][i])*(r.id.startsWith('E')?.5:1)-m.box[i]))
  }
 }
}
assert.equal(count,644)
for(const [v,s] of Object.entries(data.sources))s.photo=img(v)
data.tiles=Array.from({length:Math.ceil(count/100)},(_,i)=>img('tile'+i))
const html=read('src/census.html').replace('/*CATALOGUE*/',()=>JSON.stringify(data))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
fs.writeFileSync('census.html',html)
console.log('Wrote photo atlas',html.length)
