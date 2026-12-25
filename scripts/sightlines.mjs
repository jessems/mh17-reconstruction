import fs from 'node:fs'
import {trials,joint} from './jig-origin.mjs'
import {section} from '../src/projected-origin.mjs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const load=file=>fs.readFileSync(file,'utf8'),folder='evidence/sightlines/'
const csv=file=>load(folder+file+'.csv').trim().split('\n').slice(1).map(row=>row.split(','))
const {marks}=JSON.parse(load(folder+'model.json'))
const names=['P10','below','P11']
const selected=Object.fromEntries(names.map(n=>[n,marks[n]]))
for(const [k,skip,n,,,,d] of csv('offsets'))if(skip==='none') selected[n].lines[k].after=+d
const windows={}
for(const [g,k,,i,u,v,x,y,e] of csv('intact-check')){
 const p=windows[k]??={obs:[]}
 p.obs[i]=[+u,+v]
 ;(p[g]??=[])[i]=[+x,+y,+e]
}
const photos={}
for(const [k,f,x,y,w,h,scale=1] of [
 ['H03','aircraft/H03.jpg',487,184,360,294],
 ['H12','aircraft/H12.jpg',960,268,240,196],
 ['H16','cockpit-state/X16-side.png',60,98,840,686,2.88],
 ['D616','aircraft/D616.jpg',235,368,380,240],
 ['Z97','airframe/Z97-nose.png',164,82,304,192]
]){
 const data=execFileSync('convert',['evidence/'+f,'-crop',w+'x'+h+'+'+x+'+'+y,'+repage','-quality','90','webp:-'])
 const l=k==='H16'?x+3600:x,t=k==='H16'?y+1350:y
 photos[k]={box:[l/scale,t/scale,w/scale,h/scale],src:'data:image/webp;base64,'+data.toString('base64')}
}
// Keep the tiny close-ups lossless at native dimensions.
for(const [k,f,x,y,w,h,scale] of [
 ['H03','aircraft/H03.jpg',635,292,60,50,1],
 ['H12','aircraft/H12.jpg',1069,341,36,30,1],
 ['H16','cockpit-state/X16-side.png',490,331,96,80,2.88]
]){
 const data=execFileSync('convert',['evidence/'+f,'-crop',w+'x'+h+'+'+x+'+'+y,'+repage','-strip','png:-'])
 const l=k==='H16'?x+3600:x,t=k==='H16'?y+1350:y
 photos[k+'detail']={box:[(l-.5)/scale,(t-.5)/scale,w/scale,h/scale],src:'data:image/png;base64,'+data.toString('base64')}
}
const fits=Object.fromEntries(['reference','external'].map(k=>[k,JSON.parse(load('evidence/side-bundle/'+k+'.json')).targets]))
const jig=JSON.parse(load('evidence/jig-tips/model.json'))
for(const [key,row] of Object.entries(jig.variants))Object.assign(row,section(row),trials[key])
jig.transfer=JSON.parse(load('evidence/jig-transfer/fit.json'))
for(const [folder,data,prefix] of [['jig-rims',JSON.parse(load('evidence/jig-rims/model.json')),'rim'],['jig-tips',jig.views,'tip']]){
 for(const [key,{box:[l,t,w,h]}] of Object.entries(data)){
  const data=fs.readFileSync('evidence/'+folder+'/'+key+'.png')
  photos[prefix+key]={box:[l-.5,t-.5,w,h],src:'data:image/png;base64,'+data.toString('base64')}
 }
}
export const html=load('src/sightlines.html').replace('/*DATA*/',()=>JSON.stringify({photos,marks:selected,windows,fits,jig,joint})).replace('/*INTERVALS*/',()=>load('src/projected-origin.mjs').replaceAll('export function','function'))
new vm.Script(html.split('<script>')[1].split('</script>')[0])
fs.writeFileSync('sightlines.html',html)
console.log('Sightline comparison',Buffer.byteLength(html))
