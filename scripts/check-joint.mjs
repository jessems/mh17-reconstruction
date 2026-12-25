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
const save=k=>{if(process.argv[2]&&!process.argv[2].startsWith('--'))fs.writeFileSync(process.argv[2]+'/joint'+k+'.jpg',c.toBuffer('image/jpeg',95))}
c.clientWidth=715;c.clientHeight=370
const html=fs.readFileSync('joint.html','utf8')
const thumbs=JSON.parse(html.split('thumbs=')[1].split(';\n')[0])
assert.equal(Object.keys(thumbs).length,336)
assert.equal(Object.values(thumbs).flat().filter(t=>t[2]).length,97)
const s=(process.argv.includes('--full')?html:fs.readFileSync('joint-preview.html','utf8')).split('<script>')[1].split('</script>')[0]
const script=s.replace('const im=new Image();im.src=p.src;await im.decode()','const im=await loadImage(Buffer.from(p.src.split(",")[1],"base64"))').split('boot().catch')[0]+'boot()'
await vm.runInNewContext(script,{atob,console,Buffer,document,window:{location:{hash:''},devicePixelRatio:1},loadImage,Response,Blob,DecompressionStream,Option:El,ResizeObserver:class{observe(){}}})
assert.equal(el.chart.children.length,4)
assert.equal(el.site.children.length,336)
save('main');console.log(el.overall.textContent,el.summary.textContent)
el.close.onclick();save('close')
el.chart.children[3].onclick();assert(el.summary.textContent.includes('29 sites'))
for(const [value,n] of [['angles',31],['placed',31],['unplaced',274],['all',336]]){
 el.filter.onchange({target:{value}});assert.equal(el.site.children.length,n)
}
el.site.onchange({target:{value:'P01'}});el.focus.onclick();save('focus')
c.clientWidth=350;c.clientHeight=300;el.reset.onclick();save('mobile')
const d=JSON.parse(fs.readFileSync('evidence/joint/model.json'))
for(const [k,site] of Object.entries(d.info)){
 const photos=thumbs[k]
 assert(photos.length)
 if(site.axes)assert.deepEqual(photos.map(a=>a[0]).sort(),[...site.views].sort())
 for(const [v,img,poly] of photos){
  assert(Buffer.from(img,'base64').subarray(8,12).toString()==='WEBP')
  if(poly)assert(poly.flat().every(x=>Number.isFinite(x)&&x>=0&&x<=288))
 }
}
for(const mode of Object.keys(d.results)){
 el.pose.onchange({target:{value:mode}})
 for(const value of Object.keys(d.scenarios)){
  el.fit.onchange({target:{value}})
  assert(!/NaN|undefined/.test(el.summary.textContent+el.overall.textContent+el.score.textContent))
 }
}
console.log('All placements and fits passed.')
