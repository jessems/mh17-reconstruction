import assert from 'node:assert/strict'

// Reuse the lossless image data from two other chapters. The crop for C
// starts at a different place, so expose its recorded origin too.
export function spacingData(csv,json){
  const read=name=>csv('evidence/spacing-check/'+name+'.csv')
  const config=json('reproduction/rim/design.json')
  const windows=csv('reproduction/rim/windows.csv').filter(r=>r.mark==='s1'&&r.repeat==='0')
  const key=r=>[r.view,r.reading,r.model].join('/')
  const regions={}
  const marks={},curves={},tiles={}
  const pair=r=>[+r.x,+r.y]
  for(const r of read('centres'))((marks[r.view]??={})[r.reading]??={})[r.point]=pair(r)
  for(const r of windows)tiles[r.view]=[+r.left,+r.top,+r.side]
  for(const r of read('traces'))((curves[r.view]??={})[r.outline]??=[]).push(pair(r))
  for(const r of read('examples')){
    const index=Math.round(+r.allowance*10)
    const view=regions[key(r)]??={}
    if(view[index])throw Error('Duplicate spacing result')
    view[index]={point:pair(r),s:[+r.sx,+r.sy,+r.sg],l:[+r.lx,+r.ly,+r.lg],poly:[]}
  }
  for(const r of read('areas')){
    const index=Math.round(+r.allowance*10)
    const area=regions[key(r)][index]
    assert.equal(+r.vertex,area.poly.length)
    area.poly.push(pair(r))
  }
  const common=read('common')
  for(const r of common)for(let i=Math.round(r.minimum*10);i<=Math.round(r.display_max*10);i++){
    if(!regions[key(r)][i]?.poly.length)throw Error('Incomplete meeting region')
  }
  const maskKey=q=>[q.view,q.sigma,q.level,q.scope].join('/')
  const masks={}
  for(const r of read('runs'))(masks[maskKey(r)]??=[]).push([+r.y,+r.left,+r.right])
  const spans=read('spans').map(r=>({...r,pixels:masks[maskKey(r)]}))
  assert.equal(spans.length,Object.keys(masks).length)
  return {common,regions,marks,curves,tiles,forecasts:read('forecasts'),steps:read('steps'),
    spans,cOrigin:config.frames.C.crop_xywh.slice(0,2),levels:config.levels}
}
