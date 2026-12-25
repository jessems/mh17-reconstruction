// Print the standalone file without loading a script or contacting a network.
// Run npm run build before this step. Uses the same browser as the UI checks.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'

if (!process.env.CHROME) throw Error('Set CHROME to the Chromium executable.')
const {chromium}=createRequire(import.meta.url)('playwright-core')
const browser=await chromium.launch({executablePath:process.env.CHROME,args:['--no-sandbox']})
try{
  const page=await browser.newPage({javaScriptEnabled:false})
  const requests=[]
  await page.route(/^https?:/,route=>{requests.push(route.request().url());return route.abort()})
  await page.emulateMedia({media:'print'})
  await page.goto(pathToFileURL('overview.html').href)
  const sizes=await page.evaluate(async()=>{
    document.body.style.width='178mm'
    await document.fonts.ready
    const sizes=[...document.querySelectorAll('.ov-sheet')].map(s=>[s.scrollWidth,s.scrollHeight])
    document.body.style.width=''
    return sizes
  })
  assert.equal(sizes.length,5)
  assert(sizes.every(([w,h])=>w<=674&&h<=1009),'Content exceeds the A4 margins '+JSON.stringify(sizes))
  const pdf=await page.pdf({preferCSSPageSize:true,printBackground:true,tagged:true,outline:true})
  const src=pdf.toString('latin1')
  assert.equal(src.match(/\/Type\s*\/Page\b/g)?.length,5)
  assert(!src.includes('file://'),'A PDF link points to this computer')
  assert.deepEqual(requests,[])
  fs.writeFileSync('overview.pdf',pdf)
  console.log('overview.pdf · 5 A4 pages ·',pdf.length,'bytes')
}finally{
  await browser.close()
}
