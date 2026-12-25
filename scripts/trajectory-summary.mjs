import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import assert from 'node:assert/strict'
const data=JSON.parse(fs.readFileSync('src/cockpit-damage.json'))
const read=path=>fs.readFileSync('evidence/'+path+'.csv','utf8').trim().split('\n').slice(1).map(s=>s.split(','))
const axes=read('trace/axes'),keys=['top','below','narrow']
const sources=['J007','J012','J015'],boxes=[[168,321,580,328],[215,215,375,225],[217,209,321,235]]
function photo(n,i){
 const [x,y,w,h]=boxes[i],args=['evidence/cockpit/'+n+'.png','-crop',w+'x'+h+'+'+x+'+'+y,'+repage','-strip']
 const bytes=execFileSync('convert',[...args,'-define','webp:lossless=true','webp:-'])
 assert(execFileSync('convert',[...args,'-depth','8','rgb:-']).equals(execFileSync('convert',['webp:-','-depth','8','rgb:-'],{input:bytes})))
 function coords([u,v]){
  assert(u>=x&&u<x+w&&v>=y&&v<y+h)
  return [u+.5-x,v+.5-y].join(',')
 }
 const overlays=keys.map(k=>{
  const span=['Left','Right'].map(s=>coords(data.tests[k+s][i])).join(' ')
  const rim=data.outlines[n][k].map(coords).join(' ')
  return '<polyline class="span" points="'+span+'"/><polygon class="rim" points="'+rim+'"/>'
 }).join('')
 return '<svg class="photo p'+i+'" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="Photograph '+n+' showing three openings below the cockpit sill"><image width="'+w+'" height="'+h+'" href="data:image/webp;base64,'+bytes.toString('base64')+'"/>'+overlays+'</svg>'
}
function bar(name,method,n,cls){
 const row=axes.find(r=>r[0]===method&&r[1]===n)
 const x=Number(row[8]),pct=(x+32)*2
 assert(pct>0&&pct<100)
 return '<div class="row '+cls+'"><span>'+name+'</span><div class="track"><i style="left:'+Math.min(64,pct)+'%;width:'+Math.abs(x*2)+'%"></i></div><b>'+(x<0?'−':'+')+Math.abs(x).toFixed(1)+'</b></div>'
}
const refs=read('trace-contact/patch').filter(r=>r[0]==='poses'&&r[3]==='rail1')
assert.equal(refs.length,32)
assert.deepEqual(refs.filter(r=>+r[5]===0).map(r=>r[2]),['Nine 110%'])
const chart=[bar('Tips · 3D','span',sources.join('+'),'tips'),...sources.map((n,i)=>bar('Tips · '+n,'flat_span',n,'tips f'+i)+bar('Rim · '+n,'outline',n,'rims f'+i))].join('')
const html=`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MH17 · What the cockpit openings tell us</title><style>
:root{color-scheme:light dark;--fg:var(--foreground,light-dark(#102632,#e1edf4));--sub:var(--muted-foreground,light-dark(#435865,#afc3cf));--line:var(--border,light-dark(#cedae1,#405264));--bg:var(--secondary,light-dark(#e7edf0,#1e3441));--a:var(--chart-2,light-dark(#147d74,#68dbc8));--b:var(--chart-4,light-dark(#b0620e,#ffbf65))}
*{box-sizing:border-box}body{margin:0 auto;max-width:900px;font:13px/1.45 var(--font-sans,system-ui);color:var(--fg)}
main{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start}section{min-width:0}h2{font-size:14px;line-height:1.3;margin:0 0 8px}p{color:var(--sub);font-size:12px;margin:7px 0 0}
.photo{display:none;width:100%;height:191px;margin-top:8px;border-radius:var(--radius,8px)}
polyline,polygon{fill:none;vector-effect:non-scaling-stroke;stroke-width:2.2;stroke-linejoin:round;stroke-linecap:round;filter:drop-shadow(0 0 1px black)}
.span{stroke:#49fff0}.rim{stroke:#ffb449;display:none}
nav{display:flex;gap:4px;flex-wrap:wrap}label{font-size:12px;padding:4px 8px;border-radius:6px;background:var(--bg);cursor:pointer;border:1px solid transparent}input{position:absolute;opacity:0;width:1px;height:1px}
input:focus-visible+label{outline:2px solid var(--fg)}input:checked+label{border-color:var(--fg)}
nav+nav{margin-top:5px}
body:has(#v0:checked) .p0,body:has(#v1:checked) .p1,body:has(#v2:checked) .p2,body:has(#outline:checked) .rim{display:block}
body:not(:has(#tips:checked)) .span{display:none}
.row{height:29px;display:grid;align-items:center;grid-template-columns:80px minmax(0,1fr) 40px;gap:6px;font-size:11.5px;font-variant-numeric:tabular-nums}
.row b{text-align:right;font-weight:600}.track{position:relative;height:100%}.track:after{content:'';position:absolute;height:100%;left:64%;width:1px;background:var(--sub)}
.track i{position:absolute;top:10px;height:9px;border-radius:2px;background:var(--a)}.rims .track i{background:var(--b)}
.scale{display:flex;justify-content:space-between;margin:0 46px 0 86px;color:var(--sub);font-size:11px}
body:has(#v0:checked) .f0,body:has(#v1:checked) .f1,body:has(#v2:checked) .f2{background:var(--bg)}
@media(max-width:610px){main{grid-template-columns:1fr;gap:14px}.photo{height:205px}}
</style></head><body><main><section><h2>Three openings below the sill</h2>
<nav aria-label="Source photos">${sources.map((n,i)=>'<input type="radio" name="v" id="v'+i+'" '+(i?'':'checked')+'><label for="v'+i+'">'+n+'</label>').join('')}</nav>
<nav aria-label="Measurements"><input type="radio" name="mode" id="tips" checked><label for="tips">Tip to tip</label><input type="radio" name="mode" id="outline"><label for="outline">Full rims</label><input type="radio" name="mode" id="off"><label for="off">Photo only</label></nav>
${sources.map(photo).join('')}
<p>Jeroen Akkermans · 23 July 2014. The lines join picked endpoints on the recovered panel. They carry no direction of travel.</p></section>
<section><h2>Where would the axes meet?</h2>${chart}<div class="scale"><span>−32</span><span>+18</span></div>
<p>Zero marks the centre of the three openings. The values give the best-fit crossing along the mean axis in units of one spacing between nearby round marks. Opposite signs place it on opposite sides of the group.</p>
<p>The first row combines three views. Each pair below compares tips and rims in the same photo after correcting for perspective.</p></section></main></body></html>`
assert(Buffer.byteLength(html)<512000)
fs.writeFileSync('trajectory-summary.html',html)
