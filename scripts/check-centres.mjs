// No responses from people are used here. Synthetic clicks test the form.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import path from 'node:path'

const text=fs.readFileSync('read-centres.html','utf8')
const tiles=JSON.parse(text.match(/const tiles=(\[.*?\])\n/)[1])
assert.equal(tiles.length,48)
assert.equal(new Set(tiles.map(t=>t.rgb_sha256)).size,48)
assert.deepEqual(tiles,JSON.parse(fs.readFileSync('project/centres.json','utf8')))
for(const t of tiles){
  assert.deepEqual(Object.keys(t),['tile','side','rgb_sha256','png'])
  assert.match(t.png,/^iVBOR/)
  assert.match(t.rgb_sha256,/^[0-9a-f]{64}$/)
}
const scripts=text.replace(/const tiles=.*\n/,'').replace(/url\(data:[^)]*\)/g,'')
assert(!/fetch\(|XMLHttpRequest|sendBeacon|https?:\/\/[^"']+\.js|J007|J012|J015|marks\.csv|P10|windows\.csv/i.test(scripts))

let chromium
try{chromium=createRequire(import.meta.url)('playwright-core').chromium}catch{}
if(!chromium||!process.env.CHROME){console.log('Browser exercise skipped. Install playwright-core and set CHROME.');process.exit()}
const browser=await chromium.launch({executablePath:process.env.CHROME,args:['--no-sandbox','--disable-gpu-sandbox']})
try{
  const p=await browser.newPage({viewport:{width:1180,height:840},acceptDownloads:true})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  await p.route(/^https?:/,r=>{errors.push(r.request().url());return r.abort()})
  await p.goto(pathToFileURL(path.resolve('read-centres.html')).href)
  const target=p.locator('#target')
  await target.click()
  assert.match(await p.locator('#where').innerText(),/31\.50.*31\.50/)
  await p.keyboard.press('ArrowRight')
  await p.keyboard.press('Shift+ArrowUp')
  assert.match(await p.locator('#where').innerText(),/31\.75.*30\.50/)
  await p.check('#uncertain')
  await p.click('#hide')
  assert.equal(await p.locator('#cross').getAttribute('visibility'),'hidden')
  await p.click('#next')
  await p.click('#skip')
  assert.equal(await p.locator('#ordinal').innerText(),'Image 03')
  const save=async()=>{
    const [download]=await Promise.all([p.waitForEvent('download'),p.click('[data-save]')])
    assert.equal(download.suggestedFilename(),'centre-readings.csv')
    return fs.readFileSync(await download.path(),'utf8')
  }
  const session=await save()
  const rows=session.trim().split('\n')
  assert.equal(rows.length,49)
  assert.equal(rows[1],`T01,${tiles[0].rgb_sha256},uncertain,31.75,30.5`)
  assert.equal(rows[2],`T02,${tiles[1].rgb_sha256},skip,,`)
  await p.reload()
  const load=data=>p.setInputFiles('#load',{name:'response.csv',mimeType:'text/csv',buffer:Buffer.from(data)})
  await load(session.replace(tiles[0].rgb_sha256,'wrong'))
  await p.waitForFunction(()=>document.querySelector('#notice').textContent.includes('Unexpected'))
  assert.equal(await p.locator('#count').textContent(),'0 of 48')
  await load(session)
  await p.waitForFunction(()=>document.querySelector('#notice').textContent.includes('locally'))
  assert.equal(await p.locator('#count').textContent(),'2 of 48')
  assert.equal(await save(),session)
  for(const width of [900,740,390,320]){
    await p.setViewportSize({width,height:720})
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await target.click()
    await p.click('[data-dir=Right]')
    await p.click('#next')
  }
  // Make a response to every tile and ensure no image was missed.
  await p.evaluate(()=>{
    for(let i=0;i<tiles.length;i++){go(i);mark(17.25,21.5);advance()}
  })
  assert.equal(await p.locator('#count').innerText(),'48 of 48')
  const last=await save()
  assert.equal(last.split(',read,17.25,21.5').length,48)
  assert.equal(last.split(',uncertain,17.25,21.5').length,2)
  assert.deepEqual(errors,[])
  console.log('All 48 tiles, local CSV save, resume, invalid input and keyboard controls passed.')
}finally{await browser.close()}
