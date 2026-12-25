import fs from 'node:fs'

// Store only the masks available for direct inspection in this page. Each of
// the other fits has a row in the sensitivity table and all-groups.csv.
export function colourData(csv,json){
  const base='evidence/colour-check/'
  const spec=json('reproduction/field/colour.json')
  const {patches}=json('reproduction/field/design.json')
  const load=name=>csv(base+name+'.csv')
  const photos={B:'data:image/jpeg;base64,'+fs.readFileSync('evidence/dsb33.jpg').toString('base64')}
  const maps={}
  for(const r of load('transfers').filter(q=>q.fit==='base')){
    photos[r.photo]='data:image/png;base64,'+fs.readFileSync(base+r.photo+'.png').toString('base64')
    maps[r.photo]={bounds:[+r.left,+r.top,+r.right,+r.bottom],matrix:Array.from({length:9},(_,i)=>+r['h'+i])}
  }
  const key=r=>r.source+r.level
  const runs=load('pixels'), rows=load('all-groups').filter(q=>q.fit==='base')
  const trials={}
  for(const r of rows){
    const pixels=runs.filter(p=>key(p)===key(r)&&p.component===r.component).map(p=>[+p.y,+p.first,+p.last])
    if(pixels.reduce((sum,[,a,b])=>sum+b-a+1,0)!==+r.n)throw Error('Check colour mask '+r.component)
    const group=trials[key(r)]||=[]
    group.push({...r,pixels})
  }
  const [l,t,right,bottom]=spec.box
  const samples=load('samples').map((p,i)=>{
    if(+p.x!==l+i%(right-l)||+p.y!==t+Math.floor(i/(right-l)))throw Error('Unordered colour grid')
    return [+p.C,+p.J,+p.red,+p.green,+p.blue]
  })
  if(samples.length!==(right-l)*(bottom-t))throw Error('Missing colour samples')
  return {photos,maps,spec,patches,trials,samples,reference:load('background'),fits:load('sensitivity')}
}
