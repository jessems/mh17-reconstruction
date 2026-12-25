import {extend} from './census-fit.mjs'
const expanded=process.argv.includes('--census')
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {airframe} from '../src/airframe-model.mjs'
import {closest} from '../src/line-fit.mjs'
import {intersect} from './skin-placement.mjs'
const read=p=>fs.readFileSync(p,'utf8'),obj=p=>JSON.parse(read(p+'.json'))
const {holes}=obj('evidence/nine/model')
const loc=[...obj('evidence/origin/locator').evidence,...obj('evidence/extra-rims/placement').mapped]
const {plane}=obj('evidence/origin/sill-fit')[0]
const dot=(a,b)=>a.reduce((s,x,j)=>s+x*b[j],0)
const rotate=a=>plane.map(r=>dot(r,a))
const S=obj('src/airframe'),fits=obj('evidence/airframe/fits')
const parts=airframe(S,fits,12)
const openings=holes.map(({id,axes,d,n},index)=>{
 const g=loc[index],p=g.fit.position
 assert.equal(id==='Below P10'?'below':id,g.id)
 const normal=rotate(n)
 const hit=intersect(parts.Fuselage,p,normal)
 assert(Math.abs(hit.t)<1e-8)
 const vectors=[...axes,d].map(rotate)
 for(const a of vectors){
  assert(Math.abs(dot(a,normal))<1e-8&&Math.abs(dot(a,a)-1)<1e-8)
 }
 return {id,p,n:normal,vectors,ring:g.vertices.map(v=>v.position)}
})
const extra=expanded?extend(openings,parts.Fuselage):null
const rows=openings.flatMap(({p,n,vectors},index)=>vectors.slice(0,3).map((a,view)=>({a,n,p,index,view})))
const results=[]
for(const [set,series] of [['all',rows],...['J007','J012','J015'].map((id,k)=>[id,rows.filter(r=>r.view===k)]),['means',openings.map(({p,n,vectors},index)=>({p,n,a:vectors[3],index,view:3}))]]){
 for(const tilt of [0,-60,-30,30,60,'free']){
  const r=closest(series,tilt==='free'?0:tilt,tilt==='free')
  const {point,rms,worst}=r
  const lateral=intersect(parts.Fuselage,point,[0,1,0],2)
  results.push({set,tilt,point,rms,worst,lateralToShell:lateral,miss:r.lines.map(l=>l.miss)})
 }
}
if(!expanded)fs.writeFileSync('evidence/nine/convergence.json',JSON.stringify({note:'Trial aircraft frame, metres aft, right, up. The photo axes share the corresponding J007 surface anchor. Each unit vector can extend either way. The closest point minimizes squared orthogonal distance. Free tilt is optimized separately per line.',rows,results},null,1)+'\n')
const DATA={S:Object.fromEntries(['profile','doors','wing','fin','engine','tail'].map(k=>[k,S[k]])),fits:Object.fromEntries(['N13','Z03'].map(k=>[k,{registrationXZ:fits[k].registrationXZ}])),cloud:'',mesh:'',count:0,openings,extra}
const js='(()=>{const DATA='+JSON.stringify(DATA)+';\n'+[airframe.toString(),closest.toString(),read('src/aircraft-core.js'),read('src/convergence.js')].join('\n')+'\n})()'
new vm.Script(js)
let template=read('src/convergence.html')
if(expanded)template=template
 .replace('All 27 photo axes','All 51 photo axes').replace('9 mean axes','17 mean axes')
 .replace('repeat(10,auto)','repeat(9,auto)').replace('repeat(5,auto)','repeat(3,auto)')
 .replace(/<h1>.*?<\/h1>/,'<b>17 sites on the recovered panel</b>')
 .replace(/<p id="intro">.*?<\/p>/,'<p id="intro">Each coloured line follows a photographed outline. The white cross minimizes the gaps between these lines. The photographs leave the direction of travel unknown.</p><div class="row" id="presets"></div>')
 .replace('<p id="legend">','<label style="display:block;padding:0 12px;font-size:12px"><input type="checkbox" id="others"> Show 23 more landmarks as white squares · No axes assigned</label><p id="legend">')
 .replace('All readings for an opening use its J007 centre on the left reference shell.', 'The original nine sites use the J007 centre. The eight additions use centres fitted across July views. The three repeatable additions are T01, T02 and U03. The other five are included to test sensitivity. The extra squares include tears, fittings and ambiguous marks.')
 .replace('None of the nine openings','None of these sites')
if(expanded&&fs.existsSync("evidence/census/control.csv")){
 const comparisons=read("evidence/census/control.csv").trim().split("\n").map(r=>r.split(",")).filter(r=>r[0]==="shuffle")
 const labels={original:"Original 9",stable:"Original + 3",all:"All 17",noTwins:"Omit red pair",added:"New 8 alone"}
 const bars=comparisons.map(r=>{const v=Number(r.at(-1))*100;return `<span>${labels[r[1]]}</span><div style="background:#34506855;border-radius:3px"><div style="width:${v}%;height:10px;background:${r[1]==="all"?"#eca83d":"#30a89c"};border-radius:3px"></div></div><span>${v.toFixed(2)}%</span>`}).join("")
 template=template.replace("</aside>",()=>"</aside>"+read("src/census-comparison.html").replace("<!--BARS-->",bars))
}
export const html=template.replace('/*PROGRAM*/',()=>js)
assert(Buffer.byteLength(html)<512000)
fs.writeFileSync(expanded?'expanded.html':'convergence.html',html)
