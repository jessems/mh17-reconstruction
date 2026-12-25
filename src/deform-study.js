 let trial='combined',clean=false
 const average=t=>t.scores.flat().reduce((a,b)=>a+b,0)/51
 const getFit=()=>results[mode][family][method][clean?'clean':trial]
 const fit=()=>summary[getFit().folds[view]]
 const titles={combined:'The fit can retain the original cut, extend it along the projected path, or extend it while narrowing it to preserve area.',extend:'Allow lengthening along the projected path while keeping the width. This approximates elongation, without modelling an actual fracture.',redistribute:'Allow lengthening along the projected path and narrowing across it, keeping the same opening area.',visible:'Stress test only. Allow every predicted opening to shrink by the same fraction in both directions. This measures the effect of losing visible area.'}
 function detail(){
  const t=fit(),k=ids[sel],s=t.settings[sel],q=obs[sel][view].map(p=>p.map(z=>z*scale[mode])),p=t.poly[sel]
  const extent=max(...[...q,...p].flat().map(Math.abs))
  const pts=arr=>arr.map(a=>a.map(v=>v/extent)).join(' ')
  const [v,img,rim]=photos[k][view]
  $('photo').innerHTML='<image width="288" height="288" href="data:image/webp;base64,'+img+'"/><polygon points="'+rim.join(' ')+'" fill="none" stroke="#ffda66" stroke-width="2.6"/>'
  $('cut').innerHTML='<polygon points="'+pts(q)+'" fill="var(--b)" fill-opacity=".14" stroke="var(--b)" stroke-width=".022"/><polygon points="'+pts(p)+'" fill="none" stroke="var(--a)" stroke-width=".026" stroke-dasharray=".064 .036"/>'
  put('match',name(family)+' · '+name(s.type)+' · '+pct(getFit().scores[sel][view])+' overlap')
  const desc={clean:'The fit retained a clean cut.',extend:'It selected extension with coefficient '+t.parameter+'.',redistribute:'It selected constant area with coefficient '+t.parameter+'.',visible:'It retained '+round(t.parameter*100)+'% of each dimension.'}
  put('setting',v+' was omitted from this fit. '+desc[t.kind])
  put('where',t.p?'Trial point · '+t.range.toFixed(2)+' m from the centre of the 17 sites':'One direction · no finite origin')
  $('site').value=k;paint()
 }
 function refresh(){
  const keys=Object.keys(results[mode])
  const rows=keys.map(k=>{const a=results[mode][k][method];return [name(k),average(a.clean),average(a[trial])]})
  comparisonRows($('chart'),rows,keys.indexOf(family),i=>{family=keys[i];refresh()},1,pct)
  const [,a,b]=rows[keys.indexOf(family)]
  put('delta',name(family)+' · '+(b>=a?'+':'')+((b-a)*100).toFixed(2)+' percentage points')
  put('explain',titles[trial]);detail()
 }
 for(const k of ids)$('site').append(new Option(k,k))
 $('mode').onchange=e=>{mode=e.target.value;refresh()}
 $('method').onchange=e=>{method=e.target.value;refresh()}
 $('site').onchange=e=>{sel=ids.indexOf(e.target.value);detail()}
 $('view').onchange=e=>{view=views.indexOf(e.target.value);detail()}
 $('trial').onchange=e=>{trial=e.target.value;refresh()}
 $('display').onchange=e=>{clean=e.target.value==='clean';detail()}
 $('photo').onclick=()=>$('photo').classList.toggle('hide')
