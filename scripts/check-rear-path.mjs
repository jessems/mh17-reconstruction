import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const load=f=>fs.readFileSync(f,'utf8')
const html=load('rear-path.html')
const decode=s=>s.replaceAll('&lt;','<').replaceAll('&quot;','"').replaceAll('&amp;','&')
const embed=s=>decode(s.match(/id="rearPathView" hidden data-content="([^"]+)"/)[1])
if(!process.argv.includes('--standalone')){
 assert(embed(load('aircraft.html'))===html)
 assert(embed(decode(load('photo-archive.html').match(/id="airFrame"[^>]*data-page="([^"]+)"/)[1]))===html)
 console.log('Aircraft and index embeds match.')
}
const nodes={}
class El{
 constructor(){this.checked=true;this.children=[]}
 append(e){this.children.push(e)}
 replaceChildren(){this.children=[]}
 setAttribute(k,v){this[k]=v}
}
const document={getElementById:id=>nodes[id]??=new El(),createElement:()=>new El()}
for(const [k,v] of Object.entries({yaw:27,z:6.6,set:'rail1'}))document.getElementById(k).value=v
const ctx=vm.createContext({document})
const run=code=>vm.runInContext(code,ctx)
run(html.split('<script>')[1].split('</script>')[0])
const {m,photos}=run('({m,photos})')
const check=paths=>{
 assert.equal(nodes.front.children.length,paths?0:3)
 assert.equal(nodes.rear.children.length,3)
 for(const el of [...nodes.front.children,...nodes.rear.children]){
  const body=el.innerHTML.replace(/href="[^"]*"/g,"")
  assert(!/NaN|undefined|Infinity/.test(body))
  if(body.includes('<image'))assert.equal(body.includes('<circle')||body.includes('<path'),nodes.show.checked)
 }
}
for(const {src,w,h} of Object.values(photos)){
 const raw=Buffer.from(src.split(',')[1],'base64')
 assert.equal(execFileSync('identify',['-format','%w %h','webp:-'],{input:raw}).toString(),w+' '+h)
}
const counts=[0,0]
for(const [i,t] of m.tests.entries()){
 const x=t.Q.map((v,j)=>m.F[j]-m.F[2]*(v-m.F[j])/(t.Q[2]-m.F[2]))
 assert(Math.hypot(...x.map((v,j)=>v-t.x[j]))<1e-8)
 for(const [j,k] of ['J007','J012','J015','J058','J075'].entries()){
  const {x,y,w,h}=photos[k],[u,v]=[...t.front,...t.rear][j]
  assert(u>x&&v>y&&u<x+w&&v<y+h)
 }
 if(i&&Math.min(...t.margins)>0)counts[+(i>9)]++
 for(const state of [true,false]){
  nodes.show.checked=state
  nodes.choice.value=String(i)
  nodes.choice.onchange();check(false)
 }
}
assert.deepEqual(counts,[3,23])
nodes.alternate.onclick();assert.equal(nodes.choice.value,'4')
nodes.alternate.onclick();assert.equal(nodes.choice.value,'0')
nodes.paths.onclick()
const {camera,planes}=run('({camera,planes})')
const data=load('evidence/rear-path/routes.csv').trim().split('\n').slice(1)
for(const row of data){
 const [tag,z,name,...raw]=row.split(','),ns=raw.map(Number)
 const j=['P10','below','P11'].indexOf(name)
 const q=planes(+z,tag)[j]
 const pixels=[...camera(q,0),...camera(q,1)]
 const all=[...q,...pixels]
 assert(Math.max(...all.map((v,i)=>Math.abs(v-ns[i])))<1e-6)
 const [l,h]=m.sections[tag+'_flat'].spans[j]
 assert.equal(+ns.at(-1),+(+z>=l&&+z<=h))
}
for(const set of ['rail1','rail0'])for(const yaw of [-180,-60,0,90,180])for(const z of [3,6.6,7.15,18]){
 Object.assign(nodes.set,{value:set});nodes.yaw.value=yaw;nodes.z.value=z
 nodes.show.checked=z<10;nodes.z.oninput();check(true)
}
console.log('Verified 5 crop dimensions, 92 endpoint choices, 224 viewer states and '+data.length+' plane intersections in both cameras.')
