import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const load=p=>fs.readFileSync(p,'utf8'),m=JSON.parse(load('evidence/rear-path/model.json'))
const photos={}
for(const [key,folder,x,y,w,h] of [
 ['J007','cockpit',30,338,420,252],['J012','cockpit',155,226,285,171],['J015','cockpit',135,210,240,144],
 ['J058','behind',265,355,660,645],['J075','behind',65,240,600,460]
]){
 const img=execFileSync('convert',['evidence/'+folder+'/'+key+'.png','-crop',w+'x'+h+'+'+x+'+'+y,'+repage','-quality','92','webp:-'])
 photos[key]={x:x-.5,y:y-.5,w,h,src:'data:image/webp;base64,'+img.toString('base64')}
}
export const html=load('src/rear-path.html').replace('/*INPUT*/',()=>JSON.stringify({m,photos}))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Rear viewer page is too large')
fs.writeFileSync('rear-path.html',html)
console.log('Rear checks',Buffer.byteLength(html))
