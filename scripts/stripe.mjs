import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const read=f=>fs.readFileSync(f,'utf8'),json=f=>JSON.parse(read(f+'.json'))
const table=path=>read('evidence/trace-'+path+'.csv').trim().split('\n').slice(1).map(r=>r.split(','))
const t=json('evidence/trace/model'),m=json('evidence/trace-window/model')
const spec=json('src/trace').photos,src=json('src/cockpit-damage')
const names=Object.keys(spec).filter(n=>spec[n].ends),images={},boxes={},outlines={}
function tile(file,box){
 const [x,y,w,h]=box
 return execFileSync('convert',[file,'-crop',w+'x'+h+'+'+x+'+'+y,'+repage','-strip','-define','webp:lossless=true','webp:-']).toString('base64')
}
const corners=[[26,45,352,157],[29,51,220,105],[32,48,231,166],[33,56,122,136]]
names.forEach((n,i)=>{
 boxes[n]=corners[i]
 images[n]=tile('evidence/trace/'+n+'-long.png',boxes[n])
 outlines[n]=spec[n].outline||src.outlines[n].narrow.map(q=>q.map((v,k)=>v+src.views[n][k]-spec[n].box[k]))
})
for(const [n,box] of [['J058',[427,550,305,217]],['J075',[216,380,256,180]]]){
 boxes[n]=box;images[n]=tile('evidence/behind/'+n+'.png',box)
}
const pair=table('contact/parallax').find(r=>r[0]==='heads'&&r[1]==='5'&&r[2]==='J075').slice(3).map(Number)
const delta=+table('companion/mirror')[0][8]
const scene={start:m.start,axis:m.axis,offset:m.companion.offset,cells:m.companion.cells,
 cases:m.cases.map(p=>({...p,points:p.points.map(q=>q.map(v=>+v.toFixed(4)))}))}
const surface=table('surface/fits').find(r=>r.slice(0,6).join(',')==='0.086,19,J012+J015,0.5,0,-1').slice(13,17).map(Number)
const data={surface,names,spec,images,boxes,outlines,pair,delta,scene,
 centre:t.center,basis:t.basis,unit:t.unit,tip:t.tips[2],f:t.f,k:t.k,camera:t.camera,
 front:t.tests[0].spans.four[0],profile:table('companion/profile').map(r=>r.slice(1).map(Number))}
export const html=read('src/stripe.html').replace('/*DATA*/',()=>JSON.stringify(data,(k,v)=>typeof v==='number'?+v.toFixed(8):v))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Check stripe study size '+Buffer.byteLength(html))
fs.writeFileSync('stripe.html',html)
