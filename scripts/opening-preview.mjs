// Capture the real first view for the initial HTML, the repository and link
// previews. The preview is never a measurement input or a rendered texture.
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'

if (!process.env.CHROME) throw Error('Set CHROME to the Chromium executable.')
const {chromium} = createRequire(import.meta.url)('playwright-core')
const browser = await chromium.launch({
  executablePath: process.env.CHROME,
  args: ['--no-sandbox', '--disable-gpu-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
})
try {
  const page = await browser.newPage({viewport: {width: 1120, height: 896}, deviceScaleFactor: 1, reducedMotion: 'reduce'})
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  await page.route(/^https?:/, route => { errors.push(route.request().url()); return route.abort() })
  await page.goto(pathToFileURL('index.html').href)
  await page.waitForSelector('.welcome [data-camera-view="mapped"][aria-pressed=true]')
  await page.waitForSelector('.opening-preview', {state: 'detached'})
  await page.addStyleTag({content: `
    #stage {position:fixed;inset:0;z-index:10}
    #controls, #camera, #caption {display:none}
  `})
  const result = await page.evaluate(async () => {
    await document.fonts.ready
    const missing = await stage.ready
    stage.reset()
    await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))
    return {missing, view:stage.state.view, rays:stage.state.rays, renderer:stage.renderer}
  })
  assert.deepEqual(result.missing, [])
  assert(result.rays && result.view === 'mapped')
  const png = await page.locator('#stage').screenshot()
  assert.deepEqual(errors, [])
  assert(png.length > 100000, 'Unexpectedly small preview. Check the renderer.')
  writeFileSync('project/preview.png', png)
  console.log('Opening preview from',result.renderer,'·',png.length,'bytes')
} finally {
  await browser.close()
}
