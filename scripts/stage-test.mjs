// Exercise the actual deep link. A heading and a live WebGL context alone
// cannot tell us whether anything reached the screen.
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'

const url = pathToFileURL('index.html').href + '#/story/origin'
const measure = page => page.evaluate(async () => {
  await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))
  const read = selector => {
    const c = document.querySelector(selector)
    return c.getContext('2d').getImageData(0, 0, c.width, c.height).data
  }
  const scene = read('#stage .software'), marks = read('#stage .marks')
  let rays = 0, painted = 0, orange = 0, blue = 0, hash = 0, covered = false
  const overlay = document.querySelector('#stage .marks')
  const box = overlay.getBoundingClientRect()
  const controls = ['#caption','#camera'].map(id => document.querySelector(id).getBoundingClientRect())
  for (let i = 0; i < scene.length; i += 4) {
    if (scene[i+2] > 72 && scene[i+2] > scene[i] + 32) rays++
    if (scene[i] > 35) painted++
    hash = Math.imul(hash ^ scene[i] ^ (scene[i+2] << 8), 16777619)
  }
  for (let i = 0; i < marks.length; i += 4) {
    if (marks[i+3] < 50) continue
    if (marks[i] > 225 && marks[i+2] < 100) orange++
    if (marks[i+2] > 220 && marks[i] < 150) {
      blue++
      if (marks[i+3] < 250) continue
      const x = box.x + ((i/4) % overlay.width + .5)*box.width/overlay.width
      const y = box.y + (Math.floor(i/4/overlay.width)+.5)*box.height/overlay.height
      if (controls.some(r => x >= r.left && x < r.right && y >= r.top && y < r.bottom)) covered = true
    }
  }
  return {rays, painted, orange, blue, hash, covered, trial:stage.state.trial}
})

export async function checkStage(browser) {
  const page = await browser.newPage({viewport:{width:390,height:844},reducedMotion:'reduce'})
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  try {
    await page.addInitScript(() => {
      const get = HTMLCanvasElement.prototype.getContext
      HTMLCanvasElement.prototype.getContext = function(type, ...args) {
        return type.includes('webgl') ? null : get.call(this, type, ...args)
      }
    })
    await page.goto(url)
    await page.waitForSelector('#stage[data-renderer=canvas] .software')
    for (const [width,height] of [[390,844],[320,568],[568,320],[1280,800]]) {
      await page.setViewportSize({width,height})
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
  console.log('Canvas rendered all five origin fits at four widths and every 3D chapter. Zoom, reset, rotation and context loss passed.')
}
