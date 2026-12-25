// Package original pixels and computed overlays for offline inspection.
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
const read=f=>fs.readFileSync(f,'utf8'), json=f=>JSON.parse(read(f))
const dir='evidence/behind/'
function table(name){
  const [first,...rows]=read(dir+name+'.csv').trim().split('\n').map(s=>s.split(','))
  return rows.map(row=>Object.fromEntries(first.map((key,i)=>[key,isNaN(+row[i])?row[i]:+row[i]])))
}
const settings=json('src/behind.json'),results=json(dir+'results.json')
const poses=table('sensitivity').filter(r=>(r.fit==='all'||r.fit==='front_error_under_4')&&[1,1.05,1.1].includes(r.rear_focal_multiplier))
const scores=table('surface').filter(r=>r.model==='projective'&&['six','second_channel'].includes(r.pairs))
const tests=json('src/cockpit-damage.json').tests
const tips=['top','below','narrow'].map(n=>[tests[n+'Left'][0],tests[n+'Right'][0]])
const photos={}
for(const key of ['J007','J058','J075','gal5','gal6','gal7','om146']){
  const type=key.startsWith('J')?'png':'jpeg',suffix=type==='png'?'.png':'.jpg'
  const file=(key==='J007'?'evidence/cockpit/':dir)+key+suffix
  photos[key]='data:image/'+type+';base64,'+fs.readFileSync(file).toString('base64')
}
assert(poses.length===18&&scores.length===12&&tips.every(t=>t.every(p=>p.length===2)))
export const html=read('src/behind.html').replace('/*EVIDENCE*/',()=>JSON.stringify({settings,results,poses,scores,tips,photos}))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
fs.writeFileSync('behind.html',html)
console.log('Wrote behind.html with seven photos and six choices of camera settings')
