import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const read=f=>fs.readFileSync(f,'utf8'),dir='evidence/rearline/'
const rows=k=>read(dir+k+'.csv').trim().split('\n').slice(1).map(x=>x.split(','))
const m=JSON.parse(read(dir+'model.json')),{edges,stroke,boxes,widths}=JSON.parse(read('src/rearline.json'))
const tiles=[[222,346,454,562],...boxes]
const photos=['J007','J058','J075'].map((name,i)=>{
 const [x,y,r,b]=tiles[i],file=rows('sources').find(row=>row[0]===name)[1]
 const pic=execFileSync('convert',[file,'-crop',(r-x)+'x'+(b-y)+'+'+x+'+'+y,'+repage','-strip','-define','webp:lossless=true','webp:-'])
 return pic.toString('base64')
})
const bounds=rows('orientation'),sections=rows('sections')
const pack=({name,eyes,projection,cut,edges,sight,profile,contour,control,fold,rail,centres,change,states,bounds:limit},i)=>({
 name,eyes,projection,cut,edges,sight,profile,control,fold,rail,
 change,states,centres:centres||sections.filter(r=>+r[0]===i).map(r=>r.slice(2,4).map(Number)),
 bounds:limit||['J058','J075'].map(n=>bounds.filter(r=>+r[0]===i&&r[1]===n).map(r=>+r[5])),
 contour:contour.filter(([x],k)=>x===0||k%3===0||k===contour.length-1).map(v=>v.slice(1))
})
const poses=m.poses.map(pack),locked=m.locked.map(pack)
const data={locked,line:m.line,mid:m.mid,front:m.front,tiles,photos,edges,stroke,widths,poses}
export const html=read('src/rearline.html').replace('/*PAYLOAD*/',()=>JSON.stringify(data,(k,v)=>typeof v==='number'?+v.toFixed(6):v))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Reverse-side viewer too large')
fs.writeFileSync('rearline.html',html)
