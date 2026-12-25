// Verify the web chapter against the archived measurements, including the
// actual masks the browser draws and the inputs that went into each pose.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL} from 'node:url'

export function checkLater(D){
  const p='evidence/later-check/',d=D.later
  assert.equal(Object.keys(d.frames).length,10)
  assert.equal(Object.keys(d.match).length,22)
  assert.equal(d.settings,51)
  assert.equal(d.discs.length,108)
  assert.equal(Object.keys(d.masks).length,54)
  const poses=JSON.parse(fs.readFileSync(p+'cameras.json','utf8'))
  for(const fit of Object.values(poses))for(const n of d.labels){
    assert(!Object.hasOwn(fit.controls,n))
    assert(!Object.hasOwn(fit.screws,n))
  }
  const compare=(src,file)=>{
    const b=fs.readFileSync(p+file+'.png')
    assert.equal(src.split(',')[1],b.toString('base64'))
    return [b.readUInt32BE(16),b.readUInt32BE(20)]
  }
  for(const [id,v] of Object.entries(d.frames)){
    assert.deepEqual(compare(v.src,id),v.bounds.slice(2))
    const orig=D.catalogue.albums.find(q=>q.id===id)
    assert.equal(v.page,orig.url)
    assert.equal(v.time,orig.exif_local_time.slice(-8))
  }
  for(const [id,src] of Object.entries(d.shots))assert.deepEqual(compare(src,'box-'+id),[150,135])
  const sums=d.blur.map(s=>d.masks[s+'-green-8'].reduce((n,r)=>n+r.count,0))
  assert.deepEqual(sums,[147,129,106,62,26,0])
  for(const groups of Object.values(d.masks)){
    const seen=new Set()
    for(const g of groups){
      let n=0,dx=0,dy=0
      for(const [y,a,b] of g.lines){
        assert(y>=d.box[1]&&y<d.box[3]&&a>=d.box[0]&&a<=b&&b<d.box[2])
        for(let x=a;x<=b;x++){
          const key=x+','+y
          assert(!seen.has(key))
          seen.add(key)
          n++;dx+=x;dy+=y
        }
      }
      assert.equal(n,g.count)
      assert(Math.abs(g.x-dx/n)<1e-7&&Math.abs(g.y-dy/n)<1e-7)
    }
  }
  const raw=[...d.masks['0-dark-100'],...d.masks['0-green-8']]
  assert.deepEqual(raw.map(g=>g.count),[381,96,51])
  for(const [i,n] of d.labels.entries()){
    const test=d.predictions[n]
    assert.equal(test.cloud.length,204)
    assert(test.beyond>25)
    const [x,y,h,v]=test.point
    assert(Math.hypot(h-x-d.shift[0],v-y-d.shift[1])<1e-7)
    assert(Math.hypot(raw[i].x-h,raw[i].y-v)<2)
    assert(Math.hypot(raw[i].x-x,raw[i].y-y)>9)
  }
}

export async function checkLaterUI(page,visit){
  const answer=()=>page.locator('[data-l-answer]').innerText()
  const go=id=>page.click('[data-l-tab='+id+']')
  const plot=page.locator('.late-plot')
  assert.equal(await plot.locator('image').count(),2)
  assert.match(await answer(),/20 of 3017[\s\S]*96 of 457[\s\S]*1 h 45 min 30 s/)
  await page.click('[data-l-toggle]')
  assert.equal(await plot.locator('circle').count(),0)
  await page.click('[data-l-toggle]')
  // Direct selection in a scaled SVG uses image coordinates, including letterboxing.
  const [x,y]=await page.evaluate(()=>{
    const f=D.later.frames.J016,pt=new DOMPoint(...f.marks.P11)
    const q=pt.matrixTransform(document.querySelectorAll('.late-photos svg')[1].getScreenCTM())
    return [q.x,q.y]
  })
  await page.mouse.click(x,y)
  assert.equal(await page.locator('[data-l-site]').inputValue(),'P11')
  await page.selectOption('[data-l-photo]','J015')
  assert.match(await answer(),/341 of 3297[\s\S]*51 of 457/)
  await page.selectOption('[data-l-photo]','J011')
  assert.match(await answer(),/14 seconds/)
  await go('match')
  assert.equal(await plot.locator('image').count(),2)
  assert.equal(await plot.locator('rect[stroke-dasharray]').count(),2)
  await page.selectOption('[data-l-tie]','S4')
  assert.match(await answer(),/1\.3 px/)
  await go('predict')
  assert.match(await answer(),/9\.71 px[\s\S]*0\.29 px/)
  await page.check('[data-l-cloud]')
  await page.selectOption('[data-l-shift]','2')
  assert.equal(await plot.locator('circle[fill-opacity]').count(),612)
  assert.match(await plot.innerText(),/adjusted using the screws/)
  await go('pixels')
  assert.match(await answer(),/96 px and 51 px[\s\S]*381 px/)
  await page.selectOption('[data-l-level]','15')
  assert.match(await answer(),/42 px/)
  await page.selectOption('[data-l-level]','8')
  await page.click('[data-l-sigma="5"]')
  assert.match(await answer(),/none/)
  assert.equal(await page.locator('[data-l-blur]').inputValue(),'5')
  await go('all')
  assert.equal(await plot.locator('image').count(),9)
  await page.click('[data-l-cell=J014]')
  assert.match(await answer(),/0 of 681[\s\S]*51 of 457/)
  await visit('#/story/later/P10')
  assert.equal(await page.locator('[data-l-site]').inputValue(),'P10')
  for(const width of [320,390,850]){
    await page.setViewportSize({width,height:700})
    for(const mode of ['photos','predict','match','pixels','all']){
      await go(mode)
      assert(await page.evaluate(()=>['#viewer','.late-plot','#column'].every(k=>{
        const el=document.querySelector(k)
        return el.scrollWidth<=el.clientWidth+1 && (k==='#column'||el.scrollHeight<=el.clientHeight+1)
      })),mode+' overflows at '+width)
    }
  }
  await page.setViewportSize({width:1280,height:800})
}

export async function checkOverview(page,visit,browser){
  const standalone=await browser.newPage({javaScriptEnabled:false})
  try{
    await standalone.goto(pathToFileURL(path.resolve('overview.html')).href)
    await visit('#/overview')
    for(const p of [page,standalone]){
      assert.equal(await p.locator('.ov-sheet').count(),5)
      assert.equal(await p.locator('.ov image').count(),10)
      assert.equal(await p.locator('.ov [role=img][aria-label]').count(),10)
      assert.equal(await p.locator('.ov-links a[href$="#/story/later"]').count(),1)
      assert.deepEqual(await p.locator('.ov-score > span:last-child').allTextContents(),['63 of 80','40 of 80','10 of 80'])
      await p.uncheck('.ov-show')
      assert.equal(await p.locator('.ov-marks:visible').count(),0)
      await p.check('.ov-show')
      assert(await p.locator('.ov-marks:visible').count()>6)
      await p.emulateMedia({media:'print'})
      const sizes=await p.evaluate(async()=>{
        document.body.style.width='178mm'
        await document.fonts.ready
        const results=[...document.querySelectorAll('.ov-sheet')].map(el=>[el.scrollWidth,el.scrollHeight])
        document.body.style.width=''
        return results
      })
      assert(sizes.every(([w,h])=>w<=674&&h<=1009),'Sheet extends beyond the printable area '+JSON.stringify(sizes))
      await p.emulateMedia({media:'screen'})
    }
    await standalone.setViewportSize({width:320,height:670})
    assert(await standalone.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    assert.equal(await standalone.locator('script').count(),0)
  }finally{await standalone.close()}
}

export function checkShared(D){
  const data=D.later.shared
  assert.equal(data.tests.length,48)
  assert(Math.abs(data.angle-45.5621)<.001)
  for(const r of data.tests){
    const masks=data.masks[r.selection]
    assert.equal(masks[0].length*masks[1].length,+r.pairs)
    assert.equal(+r.intervals,r.selection==='cut-15'?0:1)
    for(const [i,runs] of masks.entries()){
      const count=runs.reduce((total,[a,,b])=>total+b-a+1,0)
      assert.equal(count,+r[i?'late_px':'early_px'])
      if(!+r.intervals)continue
      const [x,y]=i?[+r.x16,+r.y16]:[+r.x15,+r.y15]
      const margin=+r.early_allow+.500001
      assert(runs.some(([a,t,b,u])=>x>=a-margin&&x<=b+margin&&y>=t-margin&&y<=u+margin))
    }
    if(+r.intervals){
      assert(+r.furthest>=+r.nearest)
      assert.equal(+r.at_one,Number(+r.nearest<=1&&+r.furthest>=1))
    }
  }
}

export async function checkSharedUI(page){
  const result=()=>page.locator('[data-shared-result]').innerText()
  assert.match(await result(),/0\.16[\s\S]*62 of 341/)
  assert.equal(await page.locator('.shared-images path').count(),8)
  await page.click('[data-shared-hide]')
  assert.equal(await page.locator('.shared-images path').count(),0)
  await page.click('[data-shared-hide]')
  await page.click('[data-shared-pair=lower-control]')
  assert.match(await result(),/1\.90 to 2\.57[\s\S]*74 of 310/)
  await page.click('[data-shared-pair=green]')
  await page.click('[data-shared-width="2.5"]')
  assert.match(await result(),/0\.41[\s\S]*208 of 341/)
  await page.click('[data-shared-width="9"]')
  assert.match(await result(),/One spacing behind the plane fits/)
  await page.selectOption('[data-shared-align]','raw')
  assert.match(await result(),/0\.89/)
  await page.selectOption('[data-shared-choice]','cut-15')
  assert.match(await result(),/no distance estimate/)
  assert.equal(await page.locator('.shared-scale b').count(),0)
  await page.selectOption('[data-shared-choice]','outline-and-dark')
  assert.equal(await page.locator('.shared-scale b').count(),3)
  for(const [width,height] of [[320,660],[390,780],[640,375],[880,590]]){
    await page.setViewportSize({width,height})
    assert(await page.evaluate(()=>['#viewer','.shared-plot','.shared-chart'].every(k=>{
      const el=document.querySelector(k)
      return el.scrollWidth<=el.clientWidth+1&&el.scrollHeight<=el.clientHeight+1
    })), 'Depth comparison overflows at '+width)
  }
  await page.setViewportSize({width:1280,height:800})
}
