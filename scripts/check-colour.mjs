// Audit all twelve visible mask sets using the grid actually sent to the UI.
import assert from 'node:assert/strict'
import fs from 'node:fs'

const {colourProject,colourBoundary,colourAt}=Function(fs.readFileSync('src/hub/colour.js','utf8')+
  '\nreturn {colourProject,colourBoundary,colourAt}')()
const med=values=>{
  values.sort((a,b)=>a-b)
  return .5*(values[Math.floor(values.length/2)]+values[Math.floor((values.length-1)/2)])
}
export function checkColour(D){
  const data=D.colour
  assert.equal(data.fits.length,240)
  assert.equal(data.samples.length,32200)
  assert.equal(Object.keys(data.trials).length,12)
  assert.equal(data.trials.both60.length,14)
  assert.equal(colourAt(data,720,260),null)
  assert.equal(colourAt(data,440,350),null)
  assert.equal(colourAt(data,572,280).inside,true)
  assert.equal(colourAt(data,624,310).inside,true)
  assert.equal(colourAt(data,627,314).inside,false)
  for(const [v,x,y] of [['C',929.64,563.09],['J',951.04,544.47]]){
    const [a,b]=colourProject(data.maps[v],627,314)
    assert(Math.hypot(a-x,b-y)<.01)
  }
  const [l,t,right,bottom]=data.spec.box
  for(const rows of Object.values(data.trials)){
    const seen=new Set()
    for(const row of rows){
      const values=[]
      let inside=0
      for(const [y,a,b] of row.pixels)for(let x=a;x<=b;x++){
        assert(y>=t&&y<bottom&&x>=l&&x<right)
        const id=x+','+y
        assert(!seen.has(id))
        seen.add(id)
        const q=colourAt(data,x,y)
        assert(row.source==='C'||q.j<+row.level)
        assert(row.source==='J'||q.c<+row.level)
        inside+=+q.inside
        values.push(q.distance)
      }
      assert.equal(values.length,+row.n)
      assert.equal(inside,+row.within)
      assert(Math.abs(med(values)-row.distance)<1e-6)
      const edge=colourBoundary(row.pixels)
      // Signed area of the pixel contours, also valid for holes in the mask.
      assert.equal(Math.abs(edge.reduce((s,[[x,y],[a,b]])=>s+x*b-y*a,0))/2,+row.n)
    }
  }
  for(const [id,count] of [['both',63],['C',40],['J',10]]){
    assert.equal(data.fits.filter(q=>q.source===id&&+q.first_three).length,count)
  }
  for(const v of ['C','J']){
    const file=fs.readFileSync('evidence/colour-check/'+v+'.png')
    assert.equal(data.photos[v],'data:image/png;base64,'+file.toString('base64'))
  }
}
export async function checkColourUI(page,visit,D){
  const switchTo=id=>page.click('[data-c-view='+id+']')
  const score=()=>page.locator('[data-c-score]').innerText()
  const sample=()=>page.locator('[data-c-sample]').innerText()
  assert.match(await score(),/3 of 14[\s\S]*14 of 163[\s\S]*63 of 80/)
  assert.equal(await page.locator('.colour-plot image').count(),5)
  await page.click('[data-c-frame=B] > svg')
  assert.match(await sample(),/15\.7[\s\S]*39\.5[\s\S]*157, 169, 155/)
  await page.click('[data-c-slot]')
  assert.match(await sample(),/23\.6[\s\S]*35\.3[\s\S]*7\.81[\s\S]*outside/)
  for(const [x,y,expected] of [[624,310,/4\.47[\s\S]*inside/],[624,312,/Outside every retained area/],[572,280,/6\.93[\s\S]*inside/]]){
    for(const [key,val] of [['x',x],['y',y]]){
      await page.fill('[data-c-'+key+']',String(val))
      await page.locator('[data-c-'+key+']').press('Tab')
    }
    assert.match(await sample(),expected)
  }
  await page.click('[data-c-fail]')
  assert.match(await score(),/7 of 16[\s\S]*42\.8[\s\S]*30\.8[\s\S]*10 of 80/)
  await switchTo('ranking')
  assert.equal(await page.locator('[data-c-row]').count(),16)
  await page.locator('[data-c-row]').first().click()
  assert.match(await score(),/P11 ranks 1 of 16/)
  await page.click('[data-c-reset]')
  await switchTo('wide')
  assert.equal(await page.locator('.colour-plot path').count(),8)
  await page.click('[data-c-toggle]')
  assert.equal(await page.locator('.colour-plot path').count(),0)
  await switchTo('checks')
  assert.equal(await page.locator('.colour-blocks i').count(),240)
  for(const [mode,total] of [['light',50],['centred',55],['fraction',62],['raw',63]]){
    await page.selectOption('[data-c-metric]',mode)
    assert.equal(await page.locator('.colour-set').first().locator('.hit').count(),total)
  }
  await page.click('[data-c-case=J][data-level="60"]')
  assert.equal(await page.locator('[data-c-row]').count(),19)
  await switchTo('detail')
  for(const source of ['C','J','both'])for(const level of [40,60,80,100]){
    await page.selectOption('[data-c-source]',source)
    await page.selectOption('[data-c-threshold]',String(level))
    assert.equal(await page.locator('[data-c-point] option').count(),D.colour.trials[source+level].length)
  }
  await visit('#/openings/Below%20P10')
  await page.click('#column a[href="#/story/colour/Below%20P10"]')
  assert.match(await score(),/Below P10 ranks 1 of 14/)
  await visit('#/story/colour')
}
