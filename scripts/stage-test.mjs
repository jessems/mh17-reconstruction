// Exercise the actual deep link. A heading and a live WebGL context alone
// cannot tell us whether anything reached the screen.
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'

const home = pathToFileURL('index.html').href
const url = home + '#/story/origin'
async function resizeStage(page, width, height) {
  await page.setViewportSize({width,height})
  // CSS layout can finish a frame before ResizeObserver resizes the drawing.
  await page.waitForFunction(([w,h]) => {
    const c = document.querySelector('#stage .marks'), ratio = Math.min(2,devicePixelRatio)
    return innerWidth === w && innerHeight === h &&
      c.width === Math.round(c.parentElement.clientWidth*ratio) &&
      c.height === Math.round(c.parentElement.clientHeight*ratio)
  },[width,height])
}
const measure = page => page.evaluate(async () => {
  await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))
  const read = selector => {
    const c = document.querySelector(selector)
    return c.getContext('2d').getImageData(0, 0, c.width, c.height).data
  }
  const scene = read('#stage .software'), marks = read('#stage .marks')
  let rays = 0, painted = 0, orange = 0, blue = 0, hash = 0, covered = false, marker = null, label = 0
  const overlay = document.querySelector('#stage .marks')
  const box = overlay.getBoundingClientRect()
  const controls = ['#caption','#camera','#controls'].map(id => document.querySelector(id).getBoundingClientRect())
  const xy = i => [box.x + ((i/4) % overlay.width + .5)*box.width/overlay.width,
    box.y + (Math.floor(i/4/overlay.width)+.5)*box.height/overlay.height]
  for (let i = 0; i < scene.length; i += 4) {
    if (scene[i+2] > 72 && scene[i+2] > scene[i] + 32) rays++
    if (scene[i] > 35) painted++
    hash = Math.imul(hash ^ scene[i] ^ (scene[i+2] << 8), 16777619)
  }
  for (let i = 0; i < marks.length; i += 4) {
    if (marks[i+3] < 50) continue
    if (marks[i] > 225 && marks[i+2] < 100) {
      orange++
      if (!marker && marks[i+3] > 250) marker = xy(i)
    }
    // The cyan point and the paler text beside it must both clear the controls.
    const lettering = marks[i+2] > 230 && marks[i] >= 150 && marks[i] <= 192 && marks[i+1] > 185
    if (marks[i+2] > 220 && (marks[i] < 150 || lettering)) {
      if (lettering) label++
      else blue++
      if (marks[i+3] < 250) continue
      const [x,y] = xy(i)
      if (controls.some(r => x >= r.left && x < r.right && y >= r.top && y < r.bottom)) covered = true
    }
  }
  return {rays, painted, orange, blue, hash, covered, marker, label, trial:stage.state.trial}
})

async function checkWelcome(page) {
  await page.goto(home)
  await page.waitForSelector('#stage[data-renderer=canvas] .software')
  await page.waitForSelector('.opening-preview', {state:'detached'})
  const lines = page.locator('[data-show-fit]')
  assert(await lines.isChecked())
  assert.equal(await page.locator('[data-camera-view][aria-pressed=true]').innerText(), 'Cockpit')
  for (const [width,height] of [[390,844],[320,568],[568,320],[1024,768],[1280,800]]) {
    await resizeStage(page,width,height)
    const shot = await measure(page)
    assert(!shot.covered && shot.blue > 15 && shot.label > 15, 'Hidden fitted point at '+width+'px '+JSON.stringify(shot))
    assert(shot.orange > 200 && shot.painted > 1000 && shot.trial === 'All')
  }
  const start = await measure(page)
  await page.mouse.move(...start.marker)
  assert.notEqual((await measure(page)).hash,start.hash, 'Hovering a measured mark must highlight its line')
  await page.mouse.move(1,1)
  assert.equal((await measure(page)).hash,start.hash)
  await lines.uncheck()
  const bare = await measure(page)
  assert(bare.rays + 500 < start.rays && bare.blue === 0, 'The line switch must remove the fit')
  assert.equal(bare.orange,start.orange)
  await lines.check()
  assert.equal((await measure(page)).hash,start.hash)
  await page.click('[data-camera-view=fit]')
  const side = await measure(page)
  assert(side.hash !== start.hash && side.rays > 60 && side.blue > 15)
  await page.click('[data-camera-view=aircraft]')
  assert(await lines.isDisabled())
  assert.equal(await page.evaluate(() => stage.state.view),'aircraft')
  await page.click('[data-camera-view=mapped]')
  assert(await lines.isEnabled())
  assert.equal((await measure(page)).hash,start.hash)
  await page.locator('.marks').press('ArrowLeft')
  assert.notEqual((await measure(page)).hash,start.hash)
  await page.click('[data-reset]')
  assert.equal((await measure(page)).hash,start.hash)
  await page.mouse.click(...start.marker)
  await page.waitForURL(/#\/openings\/.+$/, {timeout:5000})
  await page.waitForFunction(() => stage.state.view === 'site' && !!stage.state.select)
}

export async function checkStage(browser) {
  const still = await browser.newPage({javaScriptEnabled:false,viewport:{width:390,height:844}})
  try {
    await still.goto(home)
    const preview = still.locator('.opening-preview')
    assert(await preview.isVisible() && await preview.evaluate(img => img.complete && img.naturalWidth > 600))
    assert(await still.locator('.intro .mission').isVisible())
    assert(!(await still.locator('#loading').isVisible()))
  } finally { await still.close() }
  const page = await browser.newPage({viewport:{width:390,height:844},reducedMotion:'reduce'})
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  try {
    await page.addInitScript(() => {
      const get = HTMLCanvasElement.prototype.getContext
      HTMLCanvasElement.prototype.getContext = function(type, ...args) {
        // Repeated pixel reads can switch Chromium's drawing backend halfway
        // through a test. Keep antialiasing stable when comparing reset frames.
        if (type === '2d') return get.call(this, type, {...args[0], willReadFrequently:true})
        return type.includes('webgl') ? null : get.call(this, type, ...args)
      }
    })
    await checkWelcome(page)
    await page.goto(url)
    await page.waitForSelector('[data-row="1"]')
    await page.waitForSelector('#stage[data-renderer=canvas] .software')
    for (const [width,height] of [[390,844],[320,568],[568,320],[1280,800]]) {
      await resizeStage(page,width,height)
      const hashes = new Set()
      const trials = ['All','Original','Balanced','No weak marks','Openings only']
      for (const [i,trial] of trials.entries()) {
        if (i || width !== 390) await page.locator('[data-row="'+i+'"]').click()
        const shot = await measure(page)
        assert.equal(shot.trial,trial)
        assert(!shot.covered, 'Fitted point hidden by controls at '+width+'px for '+trial)
        assert(shot.painted > 500 && shot.rays > 60 && shot.orange > 15 && shot.blue > 15,
          'Missing surface, lines or markers in '+width+'px view '+JSON.stringify(shot))
        hashes.add(shot.hash)
      }
      assert.equal(hashes.size,5,'A fitted-point choice did not redraw')
    }
    const last = await measure(page)
    await page.locator('#camera [data-zoom]').first().click()
    assert.notEqual((await measure(page)).hash,last.hash)
    await page.locator('#camera [data-reset]').click()
    assert.equal((await measure(page)).hash,last.hash)
    await page.locator('.marks').press('ArrowLeft')
    assert.notEqual((await measure(page)).hash,last.hash)
    for (const id of await page.evaluate(() => D.story.chapters.filter(c=>c.stage.view).map(c=>c.id))) {
      await page.selectOption('#chapter-jump',id)
      await page.waitForFunction(id => document.querySelector('#chapter-jump')?.value === id,id)
      assert((await measure(page)).painted > 100, 'Blank software view at '+id)
    }
    assert.deepEqual(errors,[])
  } finally { await page.close() }

  const loss = await browser.newPage({reducedMotion:'reduce'})
  loss.on('pageerror', e => errors.push(e.message))
  try {
    await loss.goto(url)
    await loss.waitForSelector('[data-row="1"]')
    await loss.click('[data-row="1"]')
    await loss.evaluate(() => {
      const gl = document.querySelector('#stage .gl')
      if (!gl) return
      const ext = gl.getContext('webgl').getExtension('WEBGL_lose_context')
      if (ext) ext.loseContext()
      else gl.dispatchEvent(new Event('webglcontextlost',{cancelable:true}))
    })
    await loss.waitForSelector('#stage[data-renderer=canvas] .software')
    const shot = await measure(loss)
    assert.equal(shot.trial,'Original')
    assert(shot.rays > 100 && shot.orange > 20 && shot.blue > 20)
    assert.deepEqual(errors,[])
  } finally { await loss.close() }
  console.log('Opening preview, mapped cockpit at five widths, feature selection, three cameras and line toggle passed.')
  console.log('Canvas rendered all five origin fits at four widths and every 3D chapter. Zoom, reset, rotation and context loss passed.')
}
