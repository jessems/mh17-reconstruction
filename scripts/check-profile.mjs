import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
const {createCanvas,loadImage}=createRequire(import.meta.url)('@napi-rs/canvas')
class El{
 children=[]
 replaceChildren(){this.children=[]}
 append(...x){this.children.push(...x)}
 setAttribute(k,v){this[k]=v}
}
const el={scene:createCanvas(1,1),axes:{checked:true},rays:{checked:true}},c=el.scene
const document={getElementById:id=>el[id]??=new El(),createElement:t=>t==='canvas'?createCanvas(1,1):new El()}
const save=k=>{if(process.argv[2]&&!process.argv[2].startsWith('--'))fs.writeFileSync(process.argv[2]+'/profile-origin'+k+'.jpg',c.toBuffer('image/jpeg',95))}
c.clientWidth=715;c.clientHeight=370
const s=(process.argv.includes('--full')?fs.readFileSync("profile-origin.html","utf8"):fs.readFileSync('profile-origin-preview.html','utf8')).split('<script>')[1].split('</script>')[0]
const script=s.replace('const im=new Image();im.src=p.src;await im.decode()','const im=await loadImage(Buffer.from(p.src.split(",")[1],"base64"))').split('boot().catch')[0]+'boot()'
await vm.runInNewContext(script,{atob,console,Buffer,document,window:{location:{hash:''},devicePixelRatio:1},loadImage,Response,Blob,DecompressionStream,Option:El,ResizeObserver:class{observe(){}}})
console.log(el.where.textContent,el.match.textContent)
save('main')
assert.match(el.where.textContent,/2.08 m/)
assert.equal(el.site.children.length,process.argv.includes('--full')?17:3)
el.zoom.onclick();save('close')
el.chart.children[4].onclick()
assert.match(el.match.textContent,/20 mm/)
el.method.onchange({target:{value:'parallel'}})
save('parallel')
el.reset.onclick()
const model=JSON.parse(fs.readFileSync('evidence/profile-origin/model.json','utf8'))
let tested=0
for(const [mode,m] of Object.entries(model.results)){
 el.mode.onchange({target:{value:mode}})
 for(const k of Object.keys(m)){
  el.family.onchange({target:{value:k}})
  for (const value of ['parallel','point']){
   el.method.onchange({target:{value}})
   assert(!/NaN|undefined/.test(el.cut.innerHTML+el.where.textContent+el.info.textContent))
   tested++
  }
 }
}
console.log('Tested',tested,'model combinations')
