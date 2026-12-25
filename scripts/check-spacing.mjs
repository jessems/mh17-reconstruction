// Reconstruct every displayed example using the same values the reader receives.
import assert from 'node:assert/strict'
import fs from 'node:fs'

const position=Function(fs.readFileSync('src/hub/spacing.js','utf8')+'\nreturn spacingPosition')()
const rounded=(value,reference)=>assert(Math.abs(value-reference)<1e-5)
export function checkSpacing(D){
  const s=D.spacing
  assert.equal(s.common.length,20)
  assert.equal(s.steps.length,320)
  assert.equal(s.forecasts.length,60)
  assert.equal(s.spans.length,98)
  assert.deepEqual(s.cOrigin,[710,360])
  let count=0
  for(const fit of s.common){
    const {view,reading,model}=fit,marks=s.marks[view][reading]
    const examples=s.regions[[view,reading,model].join('/')]
    const steps=s.steps.filter(r=>r.view===view&&r.reading===reading&&r.model===model)
    const other=steps.filter(r=>+r.steps_s!==1||+r.steps_l!==1)
    assert.equal(new Set(steps.map(r=>r.steps_s+'|'+r.steps_l)).size,16)
    assert.equal(steps.find(r=>+r.steps_s===1&&+r.steps_l===1).minimum,fit.minimum)
    assert.equal(Math.min(...other.map(r=>+r.minimum)),+fit.next_best)
    assert.equal(other.filter(r=>+r.minimum<=+fit.minimum).length,+fit.alternatives_at_least_as_good)
    const lo=Math.round(+fit.minimum*10),hi=Math.round(+fit.display_max*10)
    assert.equal(Object.keys(examples).length,hi-lo+1)
    assert(!examples[lo-1])
    if(view!=='C'){
      assert.equal(Math.min(+fit.first,+fit.readerA,+fit.readerB),+fit.earliest_exit)
      assert.equal(+fit.minimum<+fit.earliest_exit,!(view==='J015'&&reading==='ellipse'&&model==='affine'))
    }
    for(let i=lo;i<=hi;i++){
      const sample=examples[i]
      assert(sample.poly.length)
      for(let j=0;j<2;j++)rounded(sample.point[j],sample.poly.reduce((k,q)=>k+q[j],0)/sample.poly.length)
      for(const id of ['s1','s2','s3','s4','l1','l2','l3']){
        const predicted=position(sample,id)
        if(model==='affine')assert.equal(sample[id[0]][2],0)
        for(let k=0;k<2;k++)assert(Math.abs(predicted[k]-marks[id][k])<=i/10+1e-4)
      }
      count++
    }
  }
  assert.equal(count,1339)
  for(const q of s.forecasts){
    const p=s.marks[q.view][q.reading]
    for(const [axis,k] of ['x','y'].entries()){
      const mid=(+q.start[1]+ +q.end[1])/2
      rounded((4*p[q.start][axis]+p[q.row+mid][axis]-2*p[q.end][axis])/3,+q[k])
    }
    if(q.hidden!=='next')rounded(Math.hypot(q.x-p[q.hidden][0],q.y-p[q.hidden][1]),+q.miss_px)
    else if(q.reading==='earlier'&&q.view!=='C')assert.equal(+q.inside_of_three,3)
  }
  for(const q of s.spans){
    assert.equal(q.pixels.reduce((total,[,a,b])=>total+b-a+1,0),+q.n)
    for(const end of ['1','2']){
      const x=+q['x'+end], y=+q['y'+end]
      assert(q.pixels.some(([k,l,r])=>k===y&&l<=x&&x<=r))
    }
    rounded(Math.hypot(q.x1-q.x2,q.y1-q.y2),+q.span)
    if(q.view!=='C'){
      rounded(Math.SQRT2*s.tiles[q.view][2],+q.diagonal)
      assert(+q.span>+q.diagonal)
    }
  }
}

export async function checkSpacingUI(page,D){
  const result=()=>page.locator('[data-s-result]').innerText()
  const mode=name=>page.click('[data-s-mode='+name+']')
  const select=(name,v)=>page.selectOption('[data-s-'+name+']',v)
  const input=page.locator('#s-error')
  assert.equal(await page.locator('[data-s-guess]').count(),2)
  assert.match(await result(),/8\.0 px apart[\s\S]+three traces/)
  await select('held','s4')
  assert.match(await result(),/7\.8 px/)
  assert.equal(await page.locator('[data-s-outline]').count(),0)
  await mode('meet')
  assert.equal(await input.inputValue(),'18')
  assert.equal(await page.locator('[data-s-area]').count(),1)
  await input.press('ArrowLeft')
  assert.match(await result(),/cannot meet/)
  assert.equal(await page.locator('[data-s-area]').count(),0)
  await page.click('[data-s-edge]')
  assert.equal(await input.inputValue(),'59')
  await select('boundary','readerA')
  assert.match(await result(),/inside this trace/)
  await page.click('[data-s-edge]')
  assert.equal(await input.inputValue(),'64')
  assert.match(await result(),/touches the outline/)
  const box=()=>page.locator('.spacing-plot svg').getAttribute('viewBox')
  const wide=await box()
  await page.click('[data-s-zoom]')
  assert.notEqual(await box(),wide)
  await page.click('[data-s-hide]')
  assert.equal(await page.locator('[data-s-outline]').count(),0)
  await page.click('[data-s-hide]')
  assert.equal(await page.locator('[data-s-outline]').count(),1)
  await mode('steps')
  assert(!(await page.locator('[data-s-zoom]').isVisible()))
  assert.equal(await page.locator('[data-s-cell]').count(),16)
  await select('reading','ellipse')
  await page.click('[data-s-cell="1.0 0.5"].lowest')
  assert.match(await result(),/3\.4 px[\s\S]*3\.5 px/)
  await select('law','affine')
  assert.match(await result(),/3\.8 px/)
  await select('reading','window')
  await select('law','perspective')
  assert.match(await result(),/5 other choices/)
  await mode('span')
  assert.match(await result(),/119\.3 px[\s\S]+90\.5 px/)
  assert.equal(await page.locator('[data-s-mask]').count(),1)
  await select('scope','shared')
  assert.match(await result(),/3009 highlighted pixels are 118\.4 px/)
  await select('view','J015')
  assert.match(await result(),/2201 highlighted pixels are 92\.8 px[\s\S]+within three pixels/)
  await select('scope','box')
  await select('sigma','0')
  await select('level','55')
  for(const view of ['J007','J015','C']){
    await select('view',view)
    const row=D.spacing.spans.find(r=>r.view===view&&+r.sigma===0&&+r.level===55)
    assert((await result()).includes((+row.span).toFixed(1)+' px'))
  }
  assert.match(await result(),/no comparison square/)
  await mode('meet')
  assert(!(await page.locator('[data-s-edge]').isVisible()))
  assert.equal(await input.inputValue(),'6')
  assert.equal(await page.locator('[data-s-outline]').count(),0)
  assert.equal(await page.locator('.spacing-plot image').getAttribute('href'),D.colour.photos.C)
}
