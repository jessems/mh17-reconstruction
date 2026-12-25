// Compare two views of each panel. Never turn an undirected image axis into an arrow.
const axisGroups = {
  numeric:'Measured exit speed',
  reported:'Passage reported',
  prior:'Earlier selection'
}
const axisCuts = [45,60,75,90,105,120]
function axisControls() {
  return `<div class="field-tools width-tools axis-tools">
    <div class="field-settings">
      <label>Panel in the NASA series<select data-axis-test>${D.axis.cases.map(r =>
        `<option value="${r.test}" ${r.test==='DB223'?'selected':''}>${r.test} · ${r.outcome}</option>`).join('')}</select></label>
      <button class="link" data-axis-reset>Reset</button>
    </div>
    <label for="axis-cut">Keep pixels darker than <output for="axis-cut">75</output></label>
    <input type="range" id="axis-cut" min="45" max="120" value="75" step="15">
    <div data-axis-summary></div>
    <details><summary>Compare all six cutoffs and the earlier traces</summary>
      <div data-axis-table></div>
    </details>
    <div class="field-settings">
      <label>Compare tilted panels<select data-axis-group>${Object.entries(axisGroups).map(([g,t]) =>
        `<option value="${g}">${t}</option>`).join('')}</select></label>
    </div>
    <p data-axis-count></p>
    <details><summary>What the two lines mean</summary>
      <p>The dashed line is vertical in the picture. It represents the projected approach only if the photograph is upright and the approach follows the test barrel. The solid line is the long axis of the largest connected dark patch. Neither has an arrow.</p>
      <p>Near a length-to-width ratio of one, small changes in the edge can swing the line. Dots, shadows and bent metal can join the dark area. Use “Photo” to check what the selection includes.</p>
      <p>Tilts of 1° or less are left out of the group counts. The old groups at 22° and 50° describe gaps in the earlier readings. They are not tolerances.</p>
    </details>
  </div>`
}

function bindAxis() {
  page.classList.add('axis-page')
  const input = $('#axis-cut'), pick = $('[data-axis-test]'), group = $('[data-axis-group]')
  const deg = x => (+x).toFixed(1)+'°'
  let layer = 'both'
  viewer.innerHTML = `<div class="field-head layer-bar axis-bar">
    <div role="group" aria-label="Examples">${[['DB223','Measured exit'],['DB224','Exit described'],['DB209','No passage'],['DB200','Lodged']].map(([id,label]) =>
    `<button data-axis-jump="${id}" title="${id}">${label}</button>`).join('')}</div>
    <div role="group" aria-label="Photograph overlays">${[['none','Photo'],['line','Lines'],['both','Lines + pixels']].map(([mode,label]) =>
    `<button data-axis-layer="${mode}">${label}</button>`).join('')}</div>
    </div>
    <div data-axis-plot></div>
    <div class="axis-foot"><div data-axis-caption aria-live="polite"></div>
      <div class="axis-key"><span>Image vertical</span><span>Long axis</span><span>Selected pixels</span></div>
      <a data-axis-source target="_blank" rel="noopener"></a>
    </div>`
  const get = (test,cut) => D.axis.components.filter(r => r.test===test && +r.cutoff===cut)
  const draw = (r,i) => {
    const sx = 384/r.width, sy = 500/r.height
    const x = (+r.x+.5)*sx, y = (+r.y+.5)*sy
    const ang = r.bearing*Math.PI/180
    const size = Math.min(310,Math.max(135,Math.sqrt(r.n)*.95))
    const dx = size*sx*Math.cos(ang), dy = size*sy*Math.sin(ang)
    const top = y-112, bottom = y+112
    const outline = `<path d="M${x},${top}V${bottom}" stroke-dasharray="9 6"/>
      <path d="M${x-dx},${y-dy} L${x+dx},${y+dy}"/>`
    return `<svg x="${i*384}" y="0" width="384" height="500" viewBox="0 0 384 500" overflow="hidden">
      ${layer!=='both'?'':`<image x="${r.left*sx}" y="${r.top*sy}" width="${(r.right-r.left+1)*sx}" height="${(r.bottom-r.top+1)*sy}"
        preserveAspectRatio="none" opacity=".47" href="data:image/png;base64,${r.mask}"/>`}
      <g fill="none" class="axis-ink">
        <g stroke="#101317" stroke-width="6" opacity=".8">${outline}</g>
        <g stroke-width="3">${outline}</g>
        <circle cx="${x}" cy="${y}" r="4" fill="white" stroke="#15191d"/>
      </g></svg>`
  }
  const update = () => {
    const id = pick.value, cut = +input.value, test = D.axis.cases.find(r => r.test===id)
    const traces = D.axis.tracings.filter(r => r.test===id), pair = get(id,cut)
    const g = D.axis.selection.find(r => r.group===group.value && +r.selection===cut)
    const description = pair.map(r => r.side+' '+deg(r.from_vertical)).join(', ')
    $('.axis-tools output').textContent = cut
    input.setAttribute('aria-valuetext',cut+' on a scale from 0 to 255')
    for(const b of $$('[data-axis-layer]')) b.setAttribute('aria-pressed',String(b.dataset.axisLayer===layer))
    for(const b of $$('[data-axis-jump]')) b.setAttribute('aria-pressed',String(b.dataset.axisJump===id))
    $('[data-axis-plot]').innerHTML = `<svg role="img" viewBox="0 0 768 500" aria-label="NASA ${id}. Angles from vertical, ${description}.">
      <image width="768" height="500" href="${test.src}"/>
      ${layer==='none'?'':pair.map(draw).join('')}
      <path d="M384,0V500" stroke="#15191d" stroke-width="4"/>
    </svg>`
    $('[data-axis-caption]').textContent = id+' · '+description+' from vertical'
    $('.axis-key').hidden = layer==='none'
    $('.axis-key span:last-child').hidden = layer!=='both'
    const source = $('[data-axis-source]')
    source.href = 'https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page='+test.page
    source.textContent = 'NASA / FAA · '+id+' · PDF p. '+test.page
    const caution = test.angled==='False'?'Too close to square-on for a projected direction.':
      test.outcome==='no passage'?'The report records no full passage. A dark region can still be present.':
      id==='DB224'?'The report describes an exit in words. The folded flap is visible on the right.':
      id==='DB223'?'Try moving the cutoff one step. Both angles exceed 50° only at 75.':
      id==='DB207'?'Even the ideal rectangular footprint misses the observed line here.':
      'The two photographs show the same test.'
    $('[data-axis-summary]').innerHTML = `<p><b>${id}</b> · ${test.outcome} · ${deg(test.tilt)} tilt</p>
      <table><thead><tr><th>From the photos</th><th>Left</th><th>Right</th></tr></thead>
      <tbody>${[['From vertical',r=>deg(r.from_vertical)],['Length / width',r=>(+r.elongation).toFixed(2)],['Pixels',r=>(+r.n).toLocaleString('en-US')]].map(([text,fmt])=>
        `<tr><th scope="row">${text}</th>${pair.map(r=>`<td>${fmt(r)}</td>`).join('')}</tr>`).join('')}
      </tbody></table><p>${caution} ${pair.some(r=>r.touches==='True')?'<b>The selection reaches the photo edge.</b>':''}</p>`
    $('[data-axis-table]').innerHTML = `<table><thead><tr><th>Cutoff</th><th>Left</th><th>Right</th></tr></thead>
      <tbody>${axisCuts.map(t=>`<tr ${t===cut?'class="chosen"':''}><th scope="row">${t}</th>${get(id,t).map(r=>`<td>${deg(r.from_vertical)}</td>`).join('')}</tr>`).join('')}</tbody></table>
      <p>${traces.length?'Two AI tracings of the '+traces[0].side+' photo gave '+traces.map(r=>deg(r.from_vertical)).join(' and ')+'.':'This test was outside the earlier selection.'}
      ${test.ideal?'The ideal rectangle at '+deg(test.roll)+' roll gives '+deg(test.ideal)+' from vertical.':test.roll===''?'Roll was not measured.':''}</p>`
    $('[data-axis-count]').innerHTML = `At ${cut}, both faces fall within 22° of vertical in <b>${g.both_under_22} of ${g.n}</b> tests.
      Both exceed 50° in <b>${g.both_over_50} of ${g.n}</b>${g.large_ids?' ('+g.large_ids.split(' ').join(', ')+')':''}.`
  }
  for (const b of $$('[data-axis-jump]')) b.onclick=()=>{pick.value=b.dataset.axisJump;update()}
  for (const b of $$('[data-axis-layer]')) b.onclick=()=>{layer=b.dataset.axisLayer;update()}
  for (const el of [pick,group,input]) el.oninput = update
  $('[data-axis-reset]').onclick=()=>{pick.value='DB223';group.value='numeric';input.value='75';layer='both';update()}
  update()
}
