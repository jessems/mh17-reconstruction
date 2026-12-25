import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
import vm from 'node:vm'
const {marks,views}=JSON.parse(fs.readFileSync('src/p10-readings.json'))
const sources=fs.readFileSync('evidence/p10/sources.csv','utf8').split('\n')
const specs=[[260,192,83,56],[190,130,52,42],[160,152],[145,132]]
const figures=views.map((id,i)=>{
 const [w,h,x,y]=specs[i],bytes=fs.readFileSync('evidence/p10/'+id+'.png')
 assert.equal(bytes.readUInt32BE(16),w)
 assert.equal(bytes.readUInt32BE(20),h)
 assert.equal(createHash('sha256').update(bytes).digest('hex'),sources.find(line=>line.startsWith(id+',')).split(',')[5])
 function ring([u,v],r,colour){
  const attr='cx="'+(u+.5)+'" cy="'+(v+.5)+'" r="'+r+'" fill="none"'
  return '<circle '+attr+' stroke="#041926" stroke-width="3.2"/><circle '+attr+' stroke="'+colour+'" stroke-width="1.6"/>'
 }
 const dots=i<2?ring([x,y],i?10:15,'#ffcd66'):''
 const rim=ring(marks.A[i],i?5:7,'#58ffe4')+ring(marks.C[i],i?5:7,'#ff96d0')
 return '<figure data-index="'+i+'"><figcaption>'+id+' · '+w+' × '+h+' px</figcaption><svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+id+' original crop of P10"><image href="data:image/png;base64,'+bytes.toString('base64')+'" width="'+w+'" height="'+h+'"/><g class="speck">'+dots+'</g><g class="edges">'+rim+'</g></svg></figure>'
}).join('')
const html=`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Inside P10 · July photographs</title>
<style>
body{font:14px/1.5 var(--font-sans,system-ui,sans-serif);color:var(--foreground,CanvasText);margin:0;color-scheme:light dark}
main{max-width:960px;margin:auto}nav{display:flex;flex-wrap:wrap;gap:6px;margin:5px 0 10px}
button{font:inherit;font-size:13px;cursor:pointer;border-radius:7px;padding:6px 10px;color:inherit;background:transparent;border:1px solid var(--border,#84929d)}
[aria-pressed=true]{background:var(--primary,#184758);color:var(--primary-foreground,white)}
section{display:grid;grid-template-columns:1fr 1fr;gap:8px}
figure{background:#0e2030;color:#edf5fe;border-radius:var(--radius,10px);margin:0;padding:10px;min-width:0}
figcaption{font-size:12px;letter-spacing:.05em;margin-bottom:6px}
svg{display:block;width:100%;height:auto}
.speck,.edges,figure:nth-child(n+3){display:none}
[data-mode="1"] .speck,[data-mode="2"] .edges,[data-mode="2"] figure{display:block}
p{margin:9px 0 5px}small{opacity:.8}
@media(max-width:520px){section{grid-template-columns:1fr}}
</style><main><nav aria-label="Photo comparison"><button>Unmarked</button><button>Upper left</button><button>Compare edges</button></nav><section>${figures}</section>
<p aria-live="polite"></p><small>Jeroen Akkermans · 23 July 2014 · Original pixel crops enlarged for display</small></main>
<script>
const buttons=document.querySelectorAll('button'),panel=document.querySelector('section')
function select(i){
 panel.dataset.mode=i
 buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)))
 document.querySelector('p').textContent=[
 'Look at the mottled patch on the left and the bright strip along the lower edge.',
 'Gold circles mark a dark speck in the mottled patch and a possible match in J012. Two other marks in J012 also fit the camera geometry within three pixels.',
 'Teal marks the pale corner. Pink marks a point on the bright lower edge. They switch left-to-right order between J007 and J015. These are proposed matches across views.'
 ][i]
}
buttons.forEach((b,i)=>b.onclick=()=>select(i))
select(1)
</script></html>`
const buttons=Array.from({length:3},()=>({setAttribute(){}})),section={dataset:{}},p={}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document:{querySelectorAll:()=>buttons,querySelector:s=>s==='section'?section:p}})
for(const [i,b] of buttons.entries()){b.onclick();assert.equal(section.dataset.mode,i);assert(p.textContent)}
fs.writeFileSync('p10-inside.html',html)
