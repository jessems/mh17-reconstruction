import fs from 'node:fs'
import vm from 'node:vm'
const read=p=>fs.readFileSync(p,'utf8'),dir='evidence/joins/'
const json=p=>JSON.parse(read(dir+p+'.json'))
const rows=k=>read(dir+k+'.csv').trim().split('\n').slice(1).map(v=>v.split(','))
const spec=JSON.parse(read('src/joins.json')),geo=json('geometry'),images=json('images')
const cams=JSON.parse(read('evidence/aircraft/cameras.json')).panel
const raw=json('paths'),alt=json('alternates')
const profiles={},photos={},mat={},paths={}
for(const [g,n,file,...rest] of rows('sources')){
  ;(photos[g]??={})[n]=[file.split('/').at(-1).slice(0,-4),...rest.slice(0,4).map(Number)]
  const {M,focal,k}=cams[n]
  mat[n]={m:M,f:focal/2,k}
}
for(const [g,k,n,i,f,x,y,z,...values] of rows('profiles')){
  const id=[g,k,n].join()
  ;(profiles[id]??=[]).push(values.map(v=>Math.round(+v)))
}
const margins=rows('margins'),clearance=rows('clearance')
for(const [g,opts] of Object.entries(raw)){
  paths[g]={}
  for(const [k,options] of Object.entries(opts)){
    const detail=paths[g][k]={}
    for(const [n,s] of Object.entries(options)){
      // Coordinates use 1/5000 of a row spacing. Five other bytes per node
      // specify minima on the next segment, in camera order.
      const buf=Buffer.alloc(11*s.points.length),samples=profiles[[g,k,n].join()]
      s.points.forEach((p,j)=>{
        p.forEach((x,i)=>buf.writeInt16LE(Math.round(5000*x),11*j+i*2))
        samples[j].forEach((v,i)=>buf.writeUInt8(v,11*j+6+i))
      })
      detail[n]={code:buf.toString('base64'),min:s.low.map(x=>+x.toFixed(1)),grid:s.score}
    }
    const change=alt[g][k]
    if(change)detail.bow=[change.idx,change.portion[0],...change.offsets.map(v=>Math.round(v*5000))]
    const cuts=clearance.filter(r=>r[0]===g&&r[1]===k&&r[3]==='1').sort((a,b)=>a[4]-b[4])
    const move=margins.find(r=>r[0]===g&&r[1]===k&&r[2]==='1'&&r[3]==='0')
    detail.margin=[+Number(cuts[0][4]).toFixed(1),+Number(move[5]).toFixed(1),cuts[0][2],+cuts[0][6]]
  }
}
const model={geo,spec,photos,mat,images,paths}
const payload=JSON.stringify(model,(k,v)=>typeof v==='number'&&k!=='unit'?+v.toFixed(8):v)
export const html=read('src/joins.html').replace('/*PAYLOAD*/',()=>payload)
new vm.Script(html.split('<script>')[1].split('</script>')[0])
if(Buffer.byteLength(html)>512000)throw Error('Oversize continuity viewer '+Buffer.byteLength(html))
fs.writeFileSync('joins.html',html)
console.log('Sheet continuity',Buffer.byteLength(html))
