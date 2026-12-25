// Run from the full project after extracting the small edition to a fresh location.
// No server, public page visits or network access are needed.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import {createRequire} from 'node:module'
import {pathToFileURL, fileURLToPath} from 'node:url'

if (!process.argv[2] || !process.env.CHROME) throw Error('Set CHROME and pass the extracted research-kit directory.')
const dir = fs.realpathSync(process.argv[2])
const html = pathToFileURL(path.join(dir, 'index.html'))
const local = href => {
  const dest = new URL(href,html)
  if (/^(https?:|mailto:|data:)$/.test(dest.protocol)) return
  assert.equal(dest.protocol,'file:',href)
  const file = fileURLToPath(dest)
  assert(!path.relative(dir,file).startsWith('..') && fs.existsSync(file),href)
}
for (const name of fs.readdirSync(dir).filter(n=>n.endsWith('.md'))) {
  const text=fs.readFileSync(path.join(dir,name),'utf8').replace(/```[^]*?```/g,'')
  for(const [,href] of text.matchAll(/\]\(((?:[^()\s]|\([^()]*\))+)\)/g))local(href)
}
const {chromium}=createRequire(import.meta.url)('playwright-core')
const browser=await chromium.launch({executablePath:process.env.CHROME,args:['--no-sandbox','--disable-gpu-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
try {
  const page=await browser.newPage({viewport:{width:1280,height:800}, reducedMotion:'reduce'})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('requestfailed',r=>errors.push(r.url().slice(0,150)))
  await page.route(/^https?:/,route=>{errors.push(route.request().url());return route.abort()})
  await page.goto(html.href)
  await page.waitForSelector('#chapter-jump')
  const {routes,links}=await page.evaluate(async()=>{
    if(!localFiles||!stage.ok)throw Error('Expected a portable page with WebGL')
    const links=new Set()
    const routes=[
      ...D.story.chapters.map(c=>['story',c.id]),
      ...D.studies.map(s=>['study',s.id]),
      ...Object.keys(D.sites).filter(k=>D.sites[k].x).map(k=>['openings',k]),
      ...D.catalogue.tasks.map(t=>['reproduce',t.task]),
      ['overview'],['studies'],['openings'],['questions'],['extend']
    ]
    for(const [type,key] of routes) {
      // Render the same page handlers synchronously for coverage of every link.
      pages[type](key)
      if(!document.querySelector('#column h1')||document.querySelector('iframe'))throw Error('Missing page or standalone viewer at '+key)
      for(const el of document.querySelectorAll('a[href],img[src]')){
        const h=el.getAttribute('href')||el.getAttribute('src')
        if(h&&!h.startsWith('data:'))links.add(h)
      }
      if(type==='study'&&key==='rim-check'&&document.querySelector('#column').innerText.length<1000)throw Error('Missing method')
    }
    return {routes:routes.length,links:[...links]}
  })
  for (const h of links) local(h)
  await page.evaluate(()=>{location.hash='#/story/rim-check'})
  await page.waitForSelector('.rim-tools')
  await page.setViewportSize({width:390,height:780})
  await page.click('#sections-toggle')
  await page.click('header [data-tab=reproduce]')
  await page.waitForSelector('#file-check')
  await page.setInputFiles('#file-check',path.join(dir,'evidence/dsb33.jpg'))
  await page.waitForSelector('[data-file-result].ok')
  assert.equal(await page.locator('[data-record-id]').inputValue(),'B')
  assert.deepEqual(errors,[])
  console.log('Research kit verified offline.', routes,'pages and',links.length,'distinct links, 3D and file check.')
} finally {await browser.close()}
