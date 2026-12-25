import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const read=f=>fs.readFileSync(f,'utf8'),d='evidence/trace/'
const photos=JSON.parse(read('src/trace.json')).photos,src=JSON.parse(read('src/cockpit-damage.json'))
const m=JSON.parse(read(d+'model.json'))
const ids=Object.keys(photos).filter(n=>photos[n].ends),pics={},outlines={},tips={}
function webp(f,extra){
 return execFileSync('convert',[f,'-strip',...extra,'webp:-']).toString('base64')
}
for(const n of ids){
 pics[n]=webp(d+n+'-long.png',['-define','webp:lossless=true'])
 outlines[n]=photos[n].outline||src.outlines[n].narrow.map(q=>q.map((v,i)=>v+src.views[n][i]-photos[n].box[i]))
}
pics.context=webp('evidence/cockpit/J007.png',['-resize','720x','-quality','80'])
const marks=['top','below','narrow'].map(k=>['Left','Right'].map(s=>src.tests[k+s][0]))
const rows=f=>read(d+f+'.csv').trim().split('\n').slice(1).map(s=>s.split(','))
const bridge=Object.fromEntries(rows('bridge').filter(r=>r[1]==='gap'&&r[2]==='0').map(r=>[r[0],r.slice(3).map(Number)]))
for(const n of ids){
 tips[n]=m.tips[2].map(p=>{
  const world=m.center.map((c,i)=>c+m.unit*dot(m.basis[i],p)),[x,y,z]=m.camera[n].map(r=>dot(r,[...world,1]))
  const k=m.f*(1+m.k*(x*x+y*y)/z**2)/z
  return [2303.5+x*k-photos[n].box[0],1295.5+y*k-photos[n].box[1]]
 })
}
function dot(a,b){return a.reduce((s,v,i)=>s+v*b[i],0)}
const series=rows('contrast').filter(r=>r[8]==='core'&&r[0]==='J007')
const data={pics,ids,marks,photos,outlines,tips,bridge,tests:m.tests,axes:m.axes,xyz:m.tips,points:m.points,polys:m.polys.J007,station:[+series[0][3],+series.at(-1)[3]]}
export const html=read('src/trace.html').replace('/*DATA*/',()=>JSON.stringify(data,(k,v)=>typeof v==='number'?+v.toFixed(7):v))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Check size '+Buffer.byteLength(html))
fs.writeFileSync('trace.html',html)
