import fs from 'node:fs'
import vm from 'node:vm'
const read=p=>fs.readFileSync(p,'utf8')
const json=p=>JSON.parse(read(p+'.json'))
const path='evidence/cockpit-state/'
const model=json(path+'model')
model.picks=json('src/cockpit-state').slot
const payload={...json(path+'preview'),model}
Object.assign(payload.photos,json('evidence/abc04/window-preview'))
const windowFit=json('evidence/abc04/window')
const plate=json('evidence/nos-front/bulkhead').points
const direct=read('evidence/abc04/bulkhead-check.csv').trim().split('\n').map(row=>row.split(','))
model.oblique={...windowFit,plate:plate.map(p=>{
 const row=k=>direct.find(r=>r[0]===k&&r[1]===p.name)
 return {name:p.name,x:p.fits.ABC04.xyz,flat:row('ABC04').slice(14,16).map(Number),error:+row('ABC04')[16],
 ...Object.fromEntries(['ABC04','D609'].map(k=>[k,{pick:p.obs[k],pred:p.fits[k].prediction,error:p.fits[k].error,
 adjusted:row(k).slice(9,11).map(Number),miss:+row(k)[11]}]))}
})}
export const html=read('src/cockpit-state.html').replace('/*PAYLOAD*/',()=>JSON.stringify(payload))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
fs.writeFileSync('cockpit.html',html)
console.log('Cockpit regions',Buffer.byteLength(html))
