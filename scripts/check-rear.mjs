// Check the embedded display against the original photographs, the cameras
// and the measured boundaries. This does not refit any cameras.
import fs from 'node:fs'
import assert from 'node:assert/strict'

const {rearSection,rearHull}=Function(fs.readFileSync('src/hub/rear.js','utf8')+'\nreturn {rearSection,rearHull}')()
function margin(vertices,[x,y]){
  let inside=true, distance=Infinity
  for(const [i,[a,b]] of vertices.entries()){
    const [u,v]=vertices[(i+1)%vertices.length],dx=u-a,dy=v-b
    const t=Math.min(1,Math.max(0,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy)))
    distance=Math.min(distance,Math.hypot(x-a-t*dx,y-b-t*dy))
    if(dx*(y-b)-dy*(x-a)<0)inside=false
  }
  return inside?distance:-distance
}
const near=(x,y,tol=2e-6)=>assert(Math.abs(x-y)<tol,x+' differs from '+y)
export function checkRear(D){
  const r=D.rear, {spec,surface}=r
  const source=file=>fs.readFileSync('reproduction/rear/photos/'+file).toString('base64')
  assert.equal(r.names.length,17)
  assert.equal(new Set(r.names).size,17)
  for(const id of r.names){
    assert(D.sites[id]?.x,id+' is missing from the 3D viewer')
    assert(!spec.rear_controls.includes(id))
    assert.equal(r.outlines[id].length,2)
  }
  for(const view of [...spec.rear,'J012'])assert.equal(r.photos[view],'data:image/jpeg;base64,'+source(view+'.jpg'))
  for(const [i,view] of spec.rear.entries()){
    assert.equal(r.post[view],'data:image/png;base64,'+source('post-'+view+'.png'))
    const {R:[rows],t:[offset],centre:[cx,cy],f,k}=r.cameras[view]
    const camera=surface.eyes[i]
    const dot=(a,b)=>a.reduce((s,x,j)=>s+x*b[j],0)
    const diff=(a,b)=>a.map((x,j)=>x-b[j])
    const toCam=p=>rows.map((row,j)=>dot(row,p)+offset[j])
    assert.equal(k,0)
    near(Math.hypot(...toCam(camera)),0)
    const project=(p,[x,y])=>{
      const [u,v,d]=toCam(p)
      assert(d>0)
      near(cx+f*u/d,x)
      near(cy+f*v/d,y)
    }
    const area=spec.post_interiors[view]
    for(const [j,corner] of rearSection(r,view).entries()){
      project(corner,area[j])
      near(dot(diff(corner,surface.centre),surface.normal),0)
    }
    const controls=r.links.filter(c=>c.view===view&&+c.used)
    assert.equal(controls.length,15)
    const hull=rearHull(controls.map(c=>[+c.observed_x,+c.observed_y]))
    assert.equal(Object.keys(r.table[view]).length,21)
    for(const id of [...r.names,'U','G','D','T']){
      const p=r.table[view][id], xyz=r.xyz[id], target=[+p.x,+p.y]
      project(xyz,target)
      // OpenCV takes a Point2f for pointPolygonTest.
      near(-margin(hull,target),+p.outside_hull_px,1e-4)
      const d=dot(diff(surface.centre,camera),surface.normal)/dot(diff(xyz,camera),surface.normal)
      near(p.fraction,d)
      assert.equal(p.cloud.length,r.names.includes(id)?204:51)
      const margins=p.cloud.map(q=>margin(area,q))
      near(Math.min(...margins),+p.smallest_margin)
      near(Math.max(...margins),+p.largest_margin)
      assert.equal(margins.filter(m=>m>0).length,+p.post)
      assert.equal(p.cloud.filter(([x,y])=>x<0||x>=1024||y<0||y>=576).length,+p.off)
    }
  }
  const {J075:a,J058:b}=r.table
  assert.equal(+a.T02.post,204)
  assert.equal(+a.T01.post,204)
  assert(a.T02.fraction>.71&&a.T02.fraction<.73)
  assert(+a.T02.stress_clearance_px>0&&+a.T01.stress_clearance_px<0)
  assert.equal(+b.T02.post,6)
  assert.equal(+b.T02.off,22)
  assert.equal(r.detail['native-80'].matches.length,46)
  assert.equal(r.detail['reuse-90'].matches.length,64)
  assert.equal(r.detail['native-90'].matches.length,9)
  for(const {matches,result} of Object.values(r.detail)){
    assert.deepEqual(result.map(x=>x.view),spec.rear)
    for(const row of result)assert.equal(+row.positions,matches.length)
    for(const pair of matches)for(const [i,view] of spec.rear.entries()){
      const [x,y]=pair.slice(2*i,2*i+2).map(x=>x*4.5)
      const [l,t,w,h]=spec.texture[view].ltrb
      assert(x>=l&&x<=w&&y>=t&&y<=h)
    }
  }
}

export async function checkRearUI(page,visit,heading,D){
  const reading=()=>page.locator('[data-rear-reading]').innerText()
  const mode=id=>page.click('[data-rear-mode='+id+']')
  const plot=page.locator('.rear-plot')
  assert.equal(await plot.locator('[data-rear-cloud] circle').count(),204)
  assert.match(await reading(),/204 of 204[\s\S]*20\.7 px[\s\S]*17\.2 px/)
  await page.click('[data-rear-links]')
  assert.equal(await plot.locator('[data-rear-hull]').count(),1)
  assert.match(await reading(),/11\.2 px[\s\S]*210\.7 px/)
  await page.click('[data-rear-hide]')
  assert.equal(await plot.locator('polygon').count(),0)
  await mode('front')
  assert.equal(await plot.locator('[data-rear-edge]').count(),2)
  assert(await page.isDisabled('[data-rear-view]'))
  await mode('space')
  assert.equal(await plot.locator('[data-rear-patch]').count(),2)
  assert.match(await reading(),/72\.\d%/)
  await page.locator('#rear-turn').press('Home')
  assert.equal(await page.locator('#rear-turn').inputValue(),'-180')
  await page.click('[data-rear-reset]')
  assert.equal(await page.locator('#rear-turn').inputValue(),'-48')
  await mode('post')
  assert.equal(await page.locator('#post-point').getAttribute('max'),'46')
  assert.equal(await plot.locator('image').count(),2)
  for(const key of ['native-90','reuse-90','native-70','half-80','native-80']){
    await page.selectOption('[data-post-trial]',key)
    const data=D.rear.detail[key], a=data.result[0]
    assert((await reading()).includes(a.matches+' of '+a.candidates))
    await page.locator('#post-point').press('End')
    assert.equal(await page.locator('#post-point').inputValue(),String(data.matches.length))
    assert((await plot.innerText()).includes(Number(a.max_px).toFixed(2)+' px'))
  }
  await mode('rear')
  await page.selectOption('[data-rear-view]','J058')
  assert.match(await reading(),/6 of 204[\s\S]*22 of 204/)
  await page.selectOption('[data-rear-view]','J075')
  for(const id of ['T01','U','G','D','T','Below P10','P10']){
    await page.selectOption('[data-rear-site]',id)
    assert((await heading()).includes(id))
    assert.equal(await plot.locator('[data-rear-cloud] circle').count(),D.rear.table.J075[id].cloud.length)
    if(id==='T01')assert.match(await reading(),/obstruction is uncertain/)
  }
  await page.click('[data-rear-locate] a')
  await page.click('#column a[href="#/story/rear/P10"]')
  assert.equal(await page.locator('[data-rear-site]').inputValue(),'P10')
  await visit('#/story/rear/Below%20P10')
  assert.equal(await page.locator('[data-rear-site]').inputValue(),'Below P10')
  await visit('#/story/rear')
}
