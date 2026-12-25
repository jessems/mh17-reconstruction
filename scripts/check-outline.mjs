import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
for(const suffix of ['','-preview']){
 const code=fs.readFileSync('outline-fit'+suffix+'.html','utf8').split('<script>')[1].split('</script>')[0]
 class El{
  children=[]
  append(x){this.children.push(x);if(this.children.length===1)this.value=x.value}
  replaceChildren(){this.children=[]}
  setAttribute(k,v){this[k]=v}
 }
 const el={mode:{value:'All'},view:{selectedIndex:0}}
 const document={getElementById:k=>el[k]??=new El(),createElement:()=>new El()}
 vm.runInNewContext(code,{document,Option:class{constructor(t,v){this.value=v}}})
 assert(el.score.textContent.includes('86.2%'))
 let count=0
 for(const id of el.site.children)for(const mode of ['All','Flat','Hide Panel'])for(let j=0;j<3;j++){
  el.view.selectedIndex=j;el.mode.value=mode;el.site.value=id.value;el.site.onchange()
  assert.equal(el.chart.children.length,9)
  for(const b of el.chart.children){
   b.onclick()
   assert(!/undefined|NaN/.test(el.plot.innerHTML+el.score.textContent+el.overall.textContent))
   assert(el.photo.innerHTML.includes('data:image/webp;base64,'))
   count++
  }
 }
 console.log(count,'combinations checked')
}
