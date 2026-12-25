// A site is below a threshold only if every included width is strictly smaller.
// Keep the row order fixed when a reader, photograph or plane is changed.
function widthSummary(data, scale, plane, omit, cut) {
  const sites = new Map(data.order.map(site => [site, []]))
  for (const r of data.traces) {
    if (r.plane !== plane) continue
    const mm = +r.fitted_mm * data.scales[scale] / data.scales.fitted
    sites.get(r.site).push({reader:r.reader, view:r.view, mm, used:r.reader !== omit && r.view !== omit})
  }
  return Array.from(sites, ([name, readings]) => {
    const selected = readings.filter(r => r.used).map(r => r.mm)
    const min = Math.min(...selected), max = Math.max(...selected)
    return {name, readings, n:selected.length, min, max, below:max < cut}
  })
}

function widthControls() {
  const scaleNames = {fitted:'Fitted', front:'Smaller trial', screws:'Screws', screw_low:'Screws, low', screw_high:'Screws, high', larger:'Larger trial'}
  return `<div class="field-tools width-tools">
    <label for="width-cut">Compare widths below <output for="width-cut">18.4 mm</output></label>
    <input type="range" id="width-cut" min="5" max="42" value="18.4" step=".1">
    <div class="field-settings">
      <label>Panel scale, m per unit<select data-width-scale>${Object.entries(scaleNames).map(([key,label]) =>
        `<option value="${key}">${label} · ${D.widths.scales[key].toFixed(3)}</option>`).join('')}</select></label>
      <label>Local sheet plane<select data-width-plane><option value="prior">Original fit</option>
        ${['0.085','0.13','0.18'].map(p => `<option value="${p}">Radius ${p}</option>`).join('')}</select></label>
      <label>Readings<select data-width-omit>
        <option value="none">Use all nine</option><option value="readerA">Omit reader A</option><option value="readerB">Omit reader B</option>
        <option value="earlier">Omit first trace</option>${['J007','J012','J015'].map(v => `<option value="${v}">Omit ${v}</option>`).join('')}
      </select></label>
      <button class="link" data-width-reset>Reset</button>
    </div>
    <div data-width-detail></div>
    <details><summary>How to read the chart</summary>
      <p>A dot, square or diamond marks the smallest gap between parallel lines enclosing one outline. The grey line runs from the smallest to the largest such measurement at the site. It shows the range of the included readings. The printed maximum is rounded after the comparison.</p>
      <p>Pick a site to see all nine values. Changing the plane refits the surface with points within the chosen radius in model units. The scale sets the lengths in mm. Three tracings share each photograph.</p>
      <p>The rows stay in order of the original maximum. Try omitting reader A at T02. The tracings disagree on the edge of a green patch.</p>
    </details>
  </div>`
}

function bindWidths() {
  page.classList.add('width-page')
  const cut = $('#width-cut'), scale = $('[data-width-scale]'), plane = $('[data-width-plane]'), omit = $('[data-width-omit]')
  const categories = [['earlier','First trace'], ['readerA','Reader A'], ['readerB','Reader B']]
  const views = ['J007','J012','J015']
  const pct = n => (n/42*100).toFixed(4)+'%'
  const mm = n => n.toFixed(2)
  let selected = 'T02', summary = []
  viewer.innerHTML = `<div class="width-head"><strong data-count-width aria-live="polite"></strong>
      <div class="width-key">${categories.map(([id,label]) => `<span data-width-key="${id}"><i class="w-mark ${id}"></i>${label}</span>`).join('')}</div></div>
    <div class="width-scroll" role="group" aria-label="Outline widths in millimetres">
      <div class="w-row width-axis"><span>Site</span><span class="w-span">${[0,10,20,30,40].map(n => `<b style="left:${pct(n)}">${n}</b>`).join('')}</span><span>Max mm</span></div>
      <div class="width-list">${D.widths.order.map(k => `<button class="w-row" data-width-site="${esc(k)}"><span>${esc(k)}</span><span class="w-span"></span><span></span></button>`).join('')}</div>
    </div>
    <div class="width-foot"><span data-width-line></span><span>Choose a site for all nine readings</span></div>`
  const detail = () => {
    const r = summary.find(row => row.name === selected)
    for (const b of $$('[data-width-site]',viewer)) b.setAttribute('aria-pressed',String(b.dataset.widthSite === selected))
    $('[data-width-detail]').innerHTML = `<table><caption><a href="#/openings/${encodeURIComponent(selected)}">${esc(selected)} · see photographs</a>
      <span>${r.n} readings · mm</span></caption>
      <thead><tr><th>Outline</th>${views.map(v => `<th>${v}</th>`).join('')}</tr></thead>
      <tbody>${categories.map(([k,label]) => `<tr><th scope="row">${label}</th>${views.map(v => {
        const x = r.readings.find(t => t.view === v && t.reader === k)
        return `<td class="${!x.used ? 'unused' : x.mm >= +cut.value ? 'least' : ''}">${x.used ? mm(x.mm) : '<s>'+mm(x.mm)+'</s><span class="w-sr"> omitted</span>'}</td>`
      }).join('')}</tr>`).join('')}</tbody></table>
      <p>${r.below ? 'All included readings fall below' : r.readings.filter(x => x.used && x.mm >= +cut.value).length+' of '+r.n+' readings reach or exceed'} ${(+cut.value).toFixed(1)} mm at ${esc(selected)}.</p>`
  }
  const update = () => {
    summary = widthSummary(D.widths,scale.value,plane.value,omit.value,+cut.value)
    const threshold = (+cut.value).toFixed(1)+' mm'
    $('.width-tools output').textContent = threshold
    cut.setAttribute('aria-valuetext',threshold)
    $('[data-count-width]').textContent = summary.filter(r => r.below).length+' of 17 below '+threshold
    $('[data-width-line]').textContent = 'Threshold · '+threshold
    for (const label of $$('[data-width-key]', viewer)) label.classList.toggle('unused',label.dataset.widthKey === omit.value)
    for (const [i, b] of $$('[data-width-site]',viewer).entries()) {
      const r = summary[i]
      b.title = r.name+' · '+mm(r.min)+' to '+mm(r.max)+' mm · '+(r.below?'all below':'at least one at or above')+' '+threshold
      b.setAttribute('aria-label',b.title)
      b.lastElementChild.textContent = mm(r.max)
      b.classList.toggle('below', r.below)
      $('.w-span',b).innerHTML = `<span class="w-range" style="left:${pct(r.min)};width:${pct(r.max-r.min)}"></span>
        <span class="w-cut" style="left:${pct(+cut.value)}"></span>${r.readings.filter(t => t.used).map(t => `<i class="w-mark ${t.reader}" title="${t.view} · ${mm(t.mm)} mm" style="left:${pct(t.mm)}"></i>`).join('')}`
    }
    detail()
  }
  const showSelection = () => {
    const scroll=$('.width-scroll',viewer), button=$('[data-width-site][aria-pressed=true]',viewer)
    scroll.scrollTop += button.getBoundingClientRect().bottom-scroll.getBoundingClientRect().bottom
  }
  for (const b of $$('[data-width-site]',viewer)) b.onclick = () => { selected=b.dataset.widthSite; detail() }
  for (const field of [scale,plane,omit,cut]) field.oninput = update
  $('[data-width-reset]').onclick = () => {
    selected='T02'; cut.value=18.4; scale.value='fitted'; plane.value='prior'; omit.value='none'; update(); showSelection()
  }
  update(); showSelection()
}
