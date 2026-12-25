import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import vm from 'node:vm'
const read=p=>fs.readFileSync(p,'utf8')
const data=JSON.parse(read('evidence/nine/model.json'))
data.marks=JSON.parse(read('evidence/rear-path/model.json')).marks
const fits=JSON.parse(read('evidence/nine/fits.json'))
data.groups=['nine','sill','spread_under_6'].map(group=>['point','parallel'].map(mode=>{
 const f=fits.find(v=>v.mode===mode&&v.pick==='all'&&v.side===0&&v.group===group)
 return {ids:f.ids,deg:f.high,err:f.errors}
}))
data.photos=['behind/J058.png','nine/J075-wide.png'].map(file=>'data:image/webp;base64,'+execFileSync('convert',['evidence/'+file,'-resize','845x>','-quality','84','webp:-']).toString('base64'))
export const html=read('src/nine.html').replace('/*MEASUREMENTS*/',()=>JSON.stringify(data,(_,v)=>typeof v==='number'?+v.toFixed(5):v))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
console.log('Nine-opening path test',Buffer.byteLength(html))
if(Buffer.byteLength(html)>512000)throw Error('Nine-opening page too large')
fs.writeFileSync('nine.html',html)
