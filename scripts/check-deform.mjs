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
const save=k=>{if(process.argv[2]&&!process.argv[2].startsWith('--'))fs.writeFileSync(process.argv[2]+'/deform'+k+'.jpg',c.toBuffer('image/jpeg',95))}
c.clientWidth=715;c.clientHeight=370
const s=(process.argv.includes('--full')?fs.readFileSync("deform.html","utf8"):fs.readFileSync('deform-preview.html','utf8')).split('<script>')[1].split('</script>')[0]
const script=s.replace('const im=new Image();im.src=p.src;await im.decode()','const im=await loadImage(Buffer.from(p.src.split(",")[1],"base64"))').split('boot().catch')[0]+(process.argv.includes("--full")?"boot()":"")
await vm.runInNewContext(script,{atob,console,Buffer,document,window:{location:{hash:''},devicePixelRatio:1},loadImage,Response,Blob,DecompressionStream,Option:El,ResizeObserver:class{observe(){}}})
assert.equal(el.errors.children.length,6)
for(let i=0;i<6;i++){
 el.errors.children[i].onclick();el.closeup.onclick();el.overlay.onclick();el.overlay.onclick()
 assert(!/NaN|undefined/.test(el.result.textContent+el.brightness.textContent))
}
console.log('Six edge checks passed')
if(process.argv.includes('--full')){
 save('main');console.log(el.where.textContent,el.match.textContent)
 assert.equal(el.site.children.length,17)
 assert.equal(el.chart.children.length,11)
 assert.match(el.where.textContent,/1.81 m/)
 el.view.onchange({target:{value:'J012'}});assert.match(el.where.textContent,/50.34 m/)
 el.zoom.onclick()
 c.clientWidth=0
 for(const value of ['front','fixedScale']){
  el.mode.onchange({target:{value}})
  for(const value of ['parallel','point']){
   el.method.onchange({target:{value}})
   for(const value of ['extend','redistribute','visible','combined']){
    el.trial.onchange({target:{value}})
    for(const button of el.chart.children){
     button.onclick()
     for(const value of ['J007','J012','J015']){
      el.view.onchange({target:{value}})
      for(const value of ['clean','selected']){
       el.display.onchange({target:{value}})
       assert(!/NaN|undefined/.test(el.cut.innerHTML+el.match.textContent+el.setting.textContent+el.where.textContent))
      }
     }
    }
   }
  }
 }
 console.log('All 1,056 view, scale, rule, family, display and origin combinations passed')
}
