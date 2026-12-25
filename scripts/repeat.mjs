import fs from 'node:fs'
import vm from 'node:vm'
const read=p=>fs.readFileSync(p,'utf8'), dir='evidence/repeat/'
const m=JSON.parse(read(dir+'model.json'))
const s=JSON.parse(read('src/repeat.json'))
const geom=JSON.parse(read(dir+'geometry.json'))
const checks=read(dir+'results.csv').trim().split('\n').slice(1).map(row=>row.split(',')).filter(r=>r[0]!=='gap'&&r[2]==='reference')
m.controls={}
for(const [mode,i] of [['bounds',6],['check',9]]){
  m.controls[mode]=m.widths.map(w=>{
    const all=checks.filter(r=>+r[3]===w)
    const usable=all.filter(r=>!['coverage','unresolved'].includes(r[i]))
    const count=status=>usable.filter(r=>r[i]===status).length
    return 'Reference check · '+usable.length+' of '+all.length+' positions could be tested against their neighbours. '+count('behind')+' behind, '+count('ahead')+' closer and '+count('overlap')+' inconclusive.'
  })
}
delete s.first
for(const values of Object.values(s.candidates))for(const n of s.views)delete values[n]
for(const [name,a] of Object.entries(m.areas)){
  const g=geom[name]
  a.four={}
  for(const [k,q] of Object.entries(g.four)){
    a.four[k]=[0,1,2].map(i=>+q.reduce((z,v,j)=>z+(v-g.center[j])*g.basis[j][i]/g.unit,0).toFixed(6))
  }
  for(const k of Object.keys(a.tests)){
    if(!(k in s.areas[name].targets))delete a.tests[k]
    else{delete a.tests[k].sign;delete a.tests[k].full}
  }
  for(const [k,p] of Object.entries(a.points)){
    if(k in a.tests)continue
    delete p.err
    delete p.pred
    delete p.miss
    delete p.pred5
    delete p.miss5
  }
}
m.extra={}
m.wide={}
for(const row of read(dir+'wide.csv').trim().split('\n').slice(1)){
  const [,k,set,,,,,w,,state,lo,hi]=row.split(',')
  if(set!=='all')continue
  const r=(m.wide[k]??={})[w]??={total:0,ok:0,behind:0,ahead:0}
  r.total++
  if(state==='ok'){r.ok++;r.behind+=+(+hi<0);r.ahead+=+(+lo>0)}
}
for(const r of read(dir+'alternatives.csv').trim().split('\n').slice(1)){
  const [k,,,,,,,w,status,l,h]=r.split(',')
  const a=(m.extra[k]??={})[w]??={total:0,fit:0,behind:0,ahead:0,low:null,high:null}
  a.total++
  if(l){
    a.fit++
    if(status!=='overlap')a[status]++
    a.low=a.low==null?+l:Math.min(a.low,+l)
    a.high=a.high==null?+h:Math.max(a.high,+h)
  }
}
m.overview=fs.readFileSync('evidence/aircraft/small/J007.webp').toString('base64')
const json=JSON.stringify({...m,s})
export const html=read('src/repeat.html').replace('/*PAYLOAD*/',()=>json)
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Oversize opening comparison '+Buffer.byteLength(html))
fs.writeFileSync('repeat.html',html)
console.log('Opening comparison',Buffer.byteLength(html))
