import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
const base='evidence/roof-test/',read=p=>JSON.parse(fs.readFileSync('evidence/'+p+'.json'))
const model=read('roof-test/model'),angleFile=fs.readFileSync(base+'angles.csv','utf8').trim().split('\n').slice(1)
const coords=read('assembly/registration'),fit=read('prediction/model').fits.All.point.p
const dot=(a,b)=>a.reduce((s,t,i)=>s+t*b[i],0)
for(const row of angleFile){
 const [k,v,m,,,,...errors]=row.split(',')
 const r=model[k],p=r.poses[m]
 const x=coords[m].map((a,i)=>dot(a,[...fit,1])-r.x[i])
 const length=Math.hypot(...x)
 assert(Math.abs(Math.asin(dot(r.n,x)/length)*180/Math.PI-p.elevation)<1e-6)
 for(const [i,y] of Object.values(p.pred).entries()){
  assert(Math.abs(dot(y,r.n))<1e-6)
  const err=Math.acos(Math.min(1,Math.abs(dot(y,r.views[v].axis))))*180/Math.PI
  assert(Math.abs(+errors[i]-err)<1e-5)
 }
}
class El{children=[];append(b){this.children.push(b)}replaceChildren(){this.children=[]}setAttribute(k,v){this[k]=v}}
const els={},document={getElementById:k=>els[k]??=new El(),createElement:()=>new El()}
els.show={checked:true}
const src=fs.readFileSync('roof-test-preview.html','utf8').split('<script>')[1].split('</script>')[0]
vm.runInNewContext(src,{document})
let n=0
for(const k of Object.keys(model)){
 els.site.onchange({target:{value:k}})
 for(const [i,b] of els.film.children.entries()){
  b.onclick()
  assert(fs.existsSync(els.source.href))
  for(const colour of els.colourLabel.hidden?[false]:[false,true]){
   els.colour.checked=colour
   for(const mode of ['front','side','fixedScale']){
    els.pose.onchange({target:{value:mode}})
    for(const t of els.bars.children){
     t.onclick()
     assert(!/NaN|undefined/.test(els.photo.innerHTML.split('/>').slice(1).join('')+els.span.textContent+els.bars.children.map(b=>b.innerHTML).join('')))
     n++
    }
   }
  }
 }
}
console.log('Verified',angleFile.length,'angle rows and',n,'viewer states')
