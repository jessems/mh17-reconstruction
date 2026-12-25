// Pack the drawing inputs only. Full camera poses and every alternative stay
// in the research files so the chapter never needs to fetch another file.
import fs from 'node:fs'
export function rearData(csv,json){
  const base='evidence/rear-check/',dir='reproduction/rear/'
  const spec=json(dir+'design.json')
  const data=json(base+'cameras.json'), rows=csv(dir+'points.csv')
  const profiles=csv(base+'summary.csv'), shots=csv(base+'projections.csv')
  const links=csv(base+'controls.csv').filter(r=>r.run==='main')
  const checks=csv(base+'omissions.csv').filter(r=>r.run==='main')
  const plane=csv(base+'plane.csv').filter(r=>r.group!=='link')
  const photos={},table={},post={},detail={}
  const embed=(file,kind)=>'data:image/'+kind+';base64,'+fs.readFileSync(dir+'photos/'+file).toString('base64')
  for(const view of ['J012',...spec.rear])photos[view]=embed(view+'.jpg','jpeg')
  const own=rows.filter(r=>r.photo==='J012'&&['A-area','detail'].includes(r.group))
  const src=Object.fromEntries(own.map(r=>[r.name,[+r.x,+r.y]]))
  const names=own.filter(r=>r.group==='A-area').map(r=>r.name)
  const traces=json('evidence/retrace/readings.json').readers
  const outlines=Object.fromEntries(names.map(n=>[n,['readerA','readerB'].map(key=>
    traces[key][n].J012.outline.map(p=>p.map(v=>(v+.5)/4.5)))]))
  const points=data.fronts.main.points.filter(p=>p.group==='A-area'||p.group==='detail')
  const xyz=Object.fromEntries(points.map(p=>[p.point,p.xyz]))
  const textures=csv(base+'texture.csv'), scores=csv(base+'depths.csv').filter(r=>r.run==='main')
  for(const key of ['native-80','native-70','half-80','native-90','reuse-90']){
    const selected=textures.filter(r=>r.trial===key&&+r.used)
    const matches=[...new Set(selected.map(row=>[row.u,row.v,row.x,row.y].join(',')))].map(s=>s.split(',').map(Number))
    const result=scores.filter(r=>r.texture===key)
    if(result.length!==2||+result[0].positions!==matches.length)throw Error('Missing post matches '+key)
    detail[key]={matches,result}
  }
  const cameras={}
  for(const view of spec.rear){
    cameras[view]=data.rear.find(r=>r.view===view&&r.run==='main').cam
    const frames=table[view]={}
    post[view]=embed('post-'+view+'.png','png')
    for(const p of profiles.filter(q=>q.view===view)){
      const readings=shots.filter(q=>q.view===view&&q.point===p.point)
      const first=readings.find(q=>q.run==='main'&&['A-area','detail'].includes(q.group))
      const flat=plane.find(q=>q.view===view&&q.point===p.point&&['A-area','detail'].includes(q.group))
      if(!first||readings.length!==+p.n||!flat||!src[p.point])throw Error('Missing rear location '+p.point)
      frames[p.point]={...p,fraction:+first.fraction,flat:[+flat.x,+flat.y],
        cloud:readings.map(q=>[+q.x,+q.y])}
    }
  }
  return {spec,photos,post,table,names,src,outlines,detail,xyz,cameras,surface:data.post.main,links,checks,
    frontLinks:rows.filter(r=>r.photo==='J012'&&r.group==='link')}
}
