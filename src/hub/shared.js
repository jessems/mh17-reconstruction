// These are possible depths for the same point conditional on two measured
// pixel regions. They are not measurements of a distance to the background.
function sharedControls(){
  return `<div class="rim-tools field-tools shared-tools">
    <div class="field-settings">
      <label>Pixels to compare<select data-shared-choice>
        <option value="green">P11 in both</option>
        <option value="lower-control">P11 vs lower</option>
        <option value="cut-5">Green cutoff 5</option>
        <option value="cut-10">Green cutoff 10</option>
        <option value="cut-15">Green cutoff 15</option>
        <option value="edge-included">Include J015 rim</option>
        <option value="inset-3">Exclude 3 px of rim</option>
        <option value="outline-and-dark">Outline vs dark pixels</option>
      </select></label>
      <label>J016 alignment<select data-shared-align>
        <option value="sill">Use screws</option><option value="raw">Camera only</option>
      </select></label>
    </div>
    <div data-shared-result aria-live="polite"></div>
    <details><summary>What does the distance mean?</summary>
    <p>Fit a plane through 13 nearby round marks. Zero is that plane. Positive values lie behind it, away from the cameras. One unit is the median spacing between neighbouring centres in a row of four.</p>
    <p>Each pixel covers a small square. The allowance extends it in every direction along both image axes, in both photos. The gold crosses show the projections of one point at the far end of the range. They may fall outside the coloured areas when an allowance is added.</p>
    <p>We use 8 as the green cutoff unless marked otherwise. The outline comparison uses the full traced J015 slot and the dark group at J016’s slot below a mean brightness of 140. Fitting a point never establishes an unobstructed view.</p>
    </details>
    <p><a href="#/study/shared">Read the reasoning</a> · <a href="#/reproduce/later">Repeat with the later view</a></p>
    </div>`
}

function bindShared(){
  page.classList.add('rim-page','shared-page')
  const d=D.later, {tests,masks}=d.shared
  const choice=$('[data-shared-choice]'), alignment=$('[data-shared-align]')
  const answer=$('[data-shared-result]')
  let width='0',plain=false
  viewer.innerHTML=`<div class="field-head rim-bar">
    <div role="group" aria-label="Pairing"><button data-shared-pair="green">Same slot</button>
    <button data-shared-pair="lower-control">Different marks</button></div>
    <button data-shared-hide>Hide lines</button></div>
    <div class="shared-plot">
      <div class="shared-images"></div>
      <div class="shared-chart" role="group" aria-label="Extra pixels allowed on each axis and possible depths"></div>
    </div>
    <div class="rim-credit"><div data-shared-key></div>
    Jeroen Akkermans · ${['J015','J016'].map(v=>`<a href="${esc(d.frames[v].page)}" target="_blank" rel="noopener">${v}</a>`).join(' · ')}
    · <a href="https://creativecommons.org/licenses/by-nc-sa/2.0/" target="_blank" rel="noopener">CC BY-NC-SA 2.0</a></div>`
  const hide=$('[data-shared-hide]'),chart=$('.shared-chart')
  const fmt=v=>(+v).toFixed(2).replace('-','−')
  const range=r=>r.furthest!==''?fmt(r.nearest)+' to '+fmt(r.furthest):'No pixels'
  const axis=z=>(Number(z)+1.5)/5*100
  function path(lines,col){
    return ['#15232a',col].map((c,i)=>`<path stroke="${c}" d="${lines}" stroke-width="${i?1.5:3.4}" vector-effect="non-scaling-stroke" fill="none"/>`).join('')
  }
  function photo(v,row,i,name){
    const f=d.frames[v], [left,top,w,h]=f.bounds
    const [x,y,size]=i?[40,380,118]:[452,590,128]
    const runs=masks[choice.value][i].map(([a,b,c])=>[b,a,c])
    const contour=colourBoundary(runs).map(([a,b])=>'M'+a+'L'+b).join('')
    const [u,t]=i?[+row.x16,+row.y16]:[+row.x15,+row.y15]
    const border=contour?path(contour,'#83fff1'):''
    const pt=row.furthest?path(`M${u-5} ${t}h10M${u} ${t-5}v10`,'#ffda59'):''
    const box=[x,y,size,size].join(' ')
    return `<div class="rim-image"><svg viewBox="${box}" role="img" aria-label="${v} · ${name}">
      <svg x="${x}" y="${y}" width="${size}" height="${size}" viewBox="${box}" overflow="hidden">
        <image href="${f.src}" x="${left-.5}" y="${top-.5}" width="${w}" height="${h}"/>
        ${plain?'':border+pt}
      </svg></svg><div>${v} · ${name} · ${i?row.late_px:row.early_px} px</div></div>`
  }
  function draw(){
    const rows=tests.filter(r=>r.selection===choice.value&&r.shift===alignment.value)
    const r=rows.find(q=>q.early_allow===width)
    const different=choice.value==='lower-control'
    for(const b of $$('[data-shared-pair]'))b.setAttribute('aria-pressed',String(b.dataset.sharedPair===choice.value))
    hide.textContent=plain?'Show lines':'Hide lines'
    $('.shared-images').innerHTML=photo('J015',r,0,'P11')+photo('J016',r,1,different?'Below P10':'P11')
    $('[data-shared-key]').textContent=plain?'Unmarked crops':r.furthest?'Cyan · selected pixels   /   Gold · furthest possible point':'No green group remains in J016 at this cutoff.'
    const ticks=[-1,0,1,2,3].map(x=>`<i style="left:${axis(x)}%">${x}</i>`).join('')
    chart.innerHTML=`<div class="shared-row shared-header"><span>Allow</span><div>${ticks}</div><span>Depth range</span></div>`+
      rows.map(q=>`<button class="shared-row" data-shared-width="${q.early_allow}" aria-pressed="${q===r}">
      <span>${q.early_allow} px</span>
      <span class="shared-scale"><i></i>${q.furthest?`<b style="left:${axis(q.nearest)}%;width:${axis(q.furthest)-axis(q.nearest)}%"></b>`:''}</span>
      <span>${range(q)}</span></button>`).join('')+
      '<div class="shared-unit">0 = sheet plane · 1 = spacing of round marks</div>'
    for(const b of $$('[data-shared-width]'))b.onclick=()=>{
      width=b.dataset.sharedWidth
      draw()
      $('[data-shared-width="'+width+'"]').focus({preventScroll:true})
    }
    answer.innerHTML=r.furthest?`<h2>Possible depth · ${range(r)}</h2>
      <p>${width==='0'?'With no extra allowance':'With '+width+' pixels allowed per axis'}, ${r.feasible} of ${r.pairs} pairs of pixel strips admit a common point. The strips differ in size and can overlap.</p>
      <p>${different?'These are different marks. The sightlines can still intersect, so a possible point alone cannot identify a common feature.':+r.at_one?'One spacing behind the plane fits with this pixel allowance. Smaller allowances narrow the possible range.':'A point one spacing behind the sheet falls outside this range. The two views could still show different things.'}</p>`:
      '<h2>No comparison at this cutoff</h2><p>There are no qualifying green pixels at the slot in J016. This gives no distance estimate.</p>'
  }
  for(const b of $$('[data-shared-pair]'))b.onclick=()=>{choice.value=b.dataset.sharedPair;draw()}
  hide.onclick=()=>{plain=!plain;draw()}
  choice.onchange=alignment.onchange=draw
  draw()
}
