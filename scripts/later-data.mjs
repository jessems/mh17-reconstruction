import fs from 'node:fs'
import assert from 'node:assert/strict'

// Exact cropped pixels and precomputed masks for the long-lens view.
// No page ever has to open a camera file or contact a photo host.
export function laterData(csv,json){
  const base='evidence/later-check/', dir='reproduction/later/'
  const spec=json(dir+'design.json'), rows=id=>csv(base+id+'.csv')
  const encode=file=>'data:image/'+(file.endsWith('.jpg')?'jpeg':'png')+';base64,'+fs.readFileSync(file).toString('base64')
  const sources=rows('sources'), frames={}, windows=rows('windows')
  const discs=rows('discs').filter(p=>+p.radius_fraction===spec.main_rule.radius)
  const readings=csv(dir+'readings.csv')
  const sites=rows('projections'), fits=rows('fits')
  for(const s of sources){
    const key=s.photo, w=windows.find(r=>r.photo===key)
    const marks=Object.fromEntries(readings.filter(r=>r.photo===key&&r.role==='mark').map(r=>[r.label,[+r.x,+r.y]]))
    const bounds=[+w.left,+w.top,w.right-w.left,w.bottom-w.top]
    for(const [x,y] of Object.values(marks))assert(x>=+w.left&&x<+w.right&&y>=+w.top&&y<+w.bottom)
    frames[key]={time:s.clock.slice(-8),page:s.public_page,marks,bounds,src:encode(base+key+'.png')}
  }
  const view=spec.late, match={}
  const earlier=csv('reproduction/rear/points.csv').filter(r=>r.photo==='J015'&&['A-area','front'].includes(r.group))
  const p15=spec.frames.J015.ltrb
  for(const r of rows('controls')){
    const n=r.label, a=earlier.find(t=>t.name===n)
    const b=readings.find(t=>t.photo==='J015'&&t.label===n)
    const q=a?[+a.x,+a.y]:[(+b.x+p15[0]+.5)/4.5,(+b.y+p15[1]+.5)/4.5]
    match[n]={early:q,read:[+r.read_x,+r.read_y],prediction:[+r.x,+r.y],error:+r.omitted_error_px,role:r.role}
  }
  const box=spec.search_ltrb
  const shots=Object.fromEntries(spec.smoothing.map(s=>[s,encode(base+'box-'+s+'.png')]))
  const masks={},runs=rows('runs'), patches=rows('patches')
  const token=q=>q.sigma_px+'-'+q.channel+'-'+q.cutoff
  for(const count of rows('counts')){
    const id=token(count), entries=patches.filter(p=>token(p)===id)
    const selected=masks[id]=entries.map(r=>{
      const lines=runs.filter(p=>token(p)===id&&p.order===r.order).map(p=>[+p.y,+p.first,+p.last])
      assert.equal(lines.reduce((n,[,l,t])=>n+t-l+1,0),+r.pixels,id)
      return {x:+r.x,y:+r.y,count:+r.pixels,lines}
    })
    assert.equal(selected.length,+count.kept)
  }
  const predictions={}
  for(const label of spec.labels){
    const positions=sites.filter(p=>p.label===label)
    assert.equal(positions.length,fits.length*4)
    const main=positions.find(p=>p.test==='main'&&p.group==='A-area')
    const pos=p=>[+p.x,+p.y,+p.corrected_x,+p.corrected_y]
    predictions[label]={point:pos(main),cloud:positions.map(pos),beyond:+main.beyond_hull_px}
  }
  const slot=json(base+'slot-models.json')
  const tests=rows('slot-bounds').filter(q=>q.test==='main'&&q.early_allow===q.late_allow&&[0,2.5,9].includes(+q.early_allow))
  for(const r of tests){
    const parts=slot.masks[r.selection]
    assert.equal(+r.pairs,parts[0].length*parts[1].length)
    assert.equal(+r.intervals,+r.pairs?1:0,'Expected one connected depth interval for this view')
  }
  const shared={masks:slot.masks,angle:slot.cameras.main.angle_deg,tests}
  return {shared,labels:spec.labels,levels:spec.thresholds,blur:spec.smoothing,box,frames,shots,masks,match,discs,predictions,
    settings:fits.length,shift:[+fits[0].dx,+fits[0].dy],wide:[encode('reproduction/rear/photos/J015.jpg'),encode(dir+'photos/'+view+'.png')]}
}
