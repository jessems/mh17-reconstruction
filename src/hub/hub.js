// Routes, pages and figures. All content arrives in D, built by scripts/hub.mjs.
const $ = (s, root = document) => root.querySelector(s), $$ = (s, root = document) => [...root.querySelectorAll(s)]
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
const column = $('#column'), page = $('#main'), stageBox = $('#stage'), viewer = $('#viewer'), controls = $('#controls')
const OUTCOMES = {
  holds: ['Holds up', 'The result repeats under its own checks.'],
  partial: ['Partly', 'Useful, but only under stated conditions.'],
  open: ['Unresolved', 'The photographs allow more than one answer.'],
  fails: ['Fails', 'We tested the idea and it did not hold.'],
  reference: ['Groundwork', 'Supplies measurements that other studies use.'],
  archived: ['Set aside', 'Kept for audit, not used in the findings.']
}
const SHAPES = {
  holds: '<circle cx="7" cy="7" r="6" fill="currentColor"/><path d="M4 7.2l2.1 2.1L10 5.2" stroke="#fff" stroke-width="1.7" fill="none"/>',
  partial: '<circle cx="7" cy="7" r="5.2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M7 1.8a5.2 5.2 0 0 0 0 10.4z" fill="currentColor"/>',
  open: '<circle cx="7" cy="7" r="5.2" fill="none" stroke="currentColor" stroke-width="1.6"/>',
  fails: '<path d="M2.5 2.5l9 9m0-9l-9 9" stroke="currentColor" stroke-width="2.2"/>',
  reference: '<path d="M2 11.5V6m5 5.5v-9m5 9V8" stroke="currentColor" stroke-width="2.2"/>',
  archived: '<path d="M2 7h10" stroke="currentColor" stroke-width="2.2"/>'
}
const tag = k => `<span class="tag ${k}"><svg viewBox="0 0 14 14" aria-hidden="true">${SHAPES[k]}</svg>${OUTCOMES[k][0]}</span>`
const size = n => n > 1e6 ? Math.round(n / 1e6) + ' MB' : Math.round(n / 1e3) + ' KB'
let D, stage, study, currentTrial = {}

// scripts/release.py supplies the file list when packaging the research kit.
const localFiles = null
const included = href => !localFiles || /^(?:#|https?:|mailto:)/.test(href) ||
  localFiles.has(decodeURI(href.split(/[?#]/)[0]).replace(/^\.\//, ''))

function linkTo(href) {
  if (href.startsWith('index.html#/')) return {href: href.slice(10)}
  if (/^https?:/.test(href)) return {href, blank: true}
  if (href.startsWith('/')) return null
  if (href.startsWith('#')) return {href: location.hash.split('?')[0]}
  const [file, part = ''] = href.split('#')
  if (file === 'overview.html') return {href: '#/overview'}
  if (file === 'INCONSISTENCIES.md') return {href: '#/questions'}
  if (file === 'REPRODUCE.md') return {href: '#/reproduce'}
  if (file === 'README.md') return {href: '#/story/question'}
  const byDoc = D.studies.find(s => s.doc === file)
  if (byDoc) return {href: '#/study/' + byDoc.id}
  if (file === 'aircraft.html') { const s = D.studies.find(s => s.workspace?.includes(part)); if (s) return {href: '#/study/' + s.id} }
  const byView = D.studies.find(s => s.originalViewer === href) || D.studies.find(s => s.originalViewer === file)
  if (byView) return {href: '#/study/' + byView.id}
  return included(href) ? {href, blank: true} : null
}
const inlineText = s => markdown(s, linkTo).replace(/^<p>|<\/p>$/g, '')
const studyLink = id => { const s = D.studies.find(s => s.id === id); return `<a href="#/study/${id}">${esc(s.title)}</a>` }

// ---------- figures
// The chart samples the same roof and line as the shared 3D view. The quoted
// minimum comes from the exact stationary point in the measurement script.
function clearanceControls() {
  const buttons = Object.keys(D.roof.marks).map(k => `<button data-gouge="${k}" aria-label="Gouge ${k}">${k}</button>`).join('')
  return `<figure class="clearance"><figcaption>Vertical gap above the fitted roof</figcaption>
    <div role="group" aria-label="Point on trial"><button data-point="first">First point</button><button data-point="refit">Refitted point</button></div>
    <div role="group" aria-label="Gouge">${buttons}</div>
    <div data-profile aria-live="polite"></div></figure>`
}
function bindClearance(initial) {
  const box = $('.clearance', column)
  const state = {...initial}
  const update = () => {
    const {clearance, gouge} = state
    const path = D.roof.paths[clearance][gouge], start = roofAt(D.roof, ...D.roof.marks[gouge].x)
    const delta = D.near[clearance].map((v, i) => v - start[i]), length = Math.hypot(...delta)
    const px = cm => 42 + 7 * cm, py = mm => 88 - mm
    const points = Array.from({length: 81}, (_, i) => {
      const [x, y, z] = start.map((v, j) => v + i * .005 * delta[j] / length)
      return px(i / 2) + ',' + py(1000 * (z - roofAt(D.roof, x, y)[2])).toFixed(2)
    })
    const desc = path.depth > 0 ? `${path.depth.toFixed(1)} mm below the roof at ${(100 * path.distance).toFixed(1)} cm` : 'Above the roof all the way to the mark'
    const color = path.depth > 0 ? '#af451c' : '#1f63b0'
    $('[data-profile]', box).innerHTML = `<svg viewBox="0 0 340 168" role="img" aria-label="Gouge ${gouge}. ${desc}.">
      <rect x="42" width="280" y="88" height="40" fill="#faece3"/>
      ${[80, 40, 0, -40].map(v => `<path d="M42 ${py(v)}h280" stroke="${v ? '#cdd3d7' : '#525d66'}"/><text x="36" y="${py(v) + 4}" text-anchor="end">${v === 80 ? '80 mm' : String(v).replace('-', '−')}</text>`).join('')}
      ${[0, 10, 20, 30, 40].map(v => `<text x="${px(v)}" y="143" text-anchor="middle">${v}</text>`).join('')}
      <text x="182" y="163" text-anchor="middle">Distance along the line from ${gouge} (cm)</text>
      <polyline points="${points.join(' ')}" fill="none" stroke="${color}" stroke-width="2.5"/>
      <circle cx="${px(100 * path.distance)}" cy="${py(-path.depth)}" r="4" fill="${color}"/></svg>
      <p><strong>${gouge} · ${desc}</strong></p>`
    for (const b of $$('button', box)) b.setAttribute('aria-pressed', String(b.dataset.gouge === gouge || b.dataset.point === clearance))
  }
  for (const b of $$('button', box)) b.onclick = () => {
    if (b.dataset.point) state.clearance = b.dataset.point
    if (b.dataset.gouge) state.gouge = b.dataset.gouge
    stage.set?.(state, {keepCamera: true})
    update()
  }
  update()
}


// Let the reader compare both photographs without changing the selected
// hypothesis. The alternate tilt uses the measured neighbouring patch.
function redControls() {
  return `<div class="red-tools">
    <div class="cutoff" role="group" aria-label="Loss of red relative to surrounding paint">
      <span>Loss of red</span>${Object.keys(D.red.outlines).map(v => `<button data-cut="${v}">${v}%</button>`).join('')}
    </div>
    <div role="group" aria-label="Field photograph"><button data-photo="N087">N087</button><button data-photo="N088">N088</button></div>
    <div role="group" aria-label="Patch orientation"><button data-tilt="field">As found</button><button data-tilt="ring">Ring tilt</button></div>
    <button class="btn" data-locate>Locate on cockpit</button> <button class="link" data-clean>Hide lines</button></div>`
}
function bindRed(c, rows) {
  const state = {redCut: 35, ...c.stage}, locate = $('[data-locate]', column), clean = $('[data-clean]', column)
  let wide = false
  const update = (keepCamera = false) => {
    const active = state.redPose === 'ring' ? D.red.ring : D.red
    const n = active.n
    const cam = wide ? {view:'cockpit', yaw:60, pitch:11, shell:.12} :
      {yaw:Math.atan2(-n[1], -n[0])*180/Math.PI, pitch:Math.asin(n[2])*180/Math.PI}
    stage.set?.({...state, ...cam}, {keepCamera})
    const model = c.figure.rows.find(r => r.stage.red === state.red).label
    $('#caption').textContent = wide ? 'R03 · estimated location as found' :
      state.bare ? state.redPhoto + ' · Jeroen Akkermans' :
      state.redPhoto + '   /   Gold · R03   /   Blue · ' + model
    rows.forEach((b, i) => {
      const key = c.figure.rows[i].stage.red
      b.setAttribute('aria-pressed', String(key === state.red))
      const cells = b.closest('tr').cells
      D.red.errors[state.redCut][key].forEach((value, j) => {
        cells[j+1].textContent = value.toFixed(c.figure.digits)
        cells[j+1].classList.toggle('current-angle', key === state.red && j === Number(state.redPose === 'ring'))
      })
    })
    for (const b of $$('[data-cut]', column)) b.setAttribute('aria-pressed', String(+b.dataset.cut === state.redCut))
    for (const b of $$('.red-tools [data-photo], .red-tools [data-tilt]', column)) {
      b.setAttribute('aria-pressed', String(b.dataset.photo === state.redPhoto || b.dataset.tilt === state.redPose))
    }
    locate.textContent = wide ? 'Inspect R03' : 'Locate on cockpit'
    clean.hidden = wide
    clean.textContent = state.bare ? 'Show lines' : 'Hide lines'
  }
  rows.forEach(b => b.onclick = () => {
    state.red = c.figure.rows[b.dataset.row].stage.red
    state.bare = false
    const keep = !wide
    wide = false
    update(keep)
  })
  for (const b of $$('[data-cut]', column)) b.onclick = () => {
    state.redCut = +b.dataset.cut
    state.bare = false
    const keep = !wide
    wide = false
    update(keep)
  }
  for (const b of $$('[data-photo]', column)) b.onclick = () => {
    const keep = !wide
    state.redPhoto = b.dataset.photo
    wide = false
    update(keep)
  }
  for (const b of $$('[data-tilt]', column)) b.onclick = () => {
    state.redPose = b.dataset.tilt
    wide = false
    update()
  }
  locate.onclick = () => { wide = !wide; update() }
  clean.onclick = () => { state.bare = !state.bare; update(true) }
  update()
}

function bendControls() {
  return `<div class="red-tools">
    <div role="group" aria-label="How to place the sheet"><button data-bend="field">As found</button><button data-bend="fitted">Fit distances</button><button data-bend="tilt">Tilt only</button></div>
    <button class="btn" data-sheet>Inspect R03</button> <button class="link" data-overlay>Hide lines</button>
  </div>`
}
function bindBend(c, rows) {
  const state = {...c.stage}
  const poses = $$('[data-bend]', column), sheet = $('[data-sheet]', column), overlay = $('[data-overlay]', column)
  const update = (keepCamera = false) => {
    const m = D.red.bend.models[state.bend]
    const n = m.n, cam = state.sheet ? {yaw:78,pitch:28} :
      {yaw:Math.atan2(-n[1],-n[0])*180/Math.PI, pitch:Math.asin(n[2])*180/Math.PI}
    stage.set({...state,...cam}, {keepCamera})
    const index = poses.findIndex(b => b.dataset.bend === state.bend)
    poses.forEach((b,j) => b.setAttribute('aria-pressed',String(index === j)))
    rows.forEach((b,i) => {
      const active = c.figure.rows[i].stage.prediction === state.prediction
      b.setAttribute('aria-pressed',String(active))
      Array.from(b.closest('tr').cells).forEach((cell,j) => cell.classList.toggle('current-angle',active && j === index+1))
    })
    sheet.textContent = state.sheet ? 'Inspect R03' : state.bend === 'tilt' ? 'Show fitted sheet' : 'Show sheet'
    overlay.textContent = state.bare ? 'Show lines' : 'Hide lines'
    const label = c.figure.rows.find(r => r.stage.prediction === state.prediction).label
    $('#caption').textContent = poses[index].textContent + (state.bare ? '   /   N087 · Jeroen Akkermans' :
      '   /   Gold · R03   /   Blue · ' + label)
  }
  poses.forEach(b => b.onclick = () => {
    state.bend = b.dataset.bend
    if (state.bend === 'tilt') state.sheet = false
    update()
  })
  sheet.onclick = () => {
    if (state.bend === 'tilt') state.bend = 'fitted'
    state.sheet = !state.sheet
    update()
  }
  overlay.onclick = () => { state.bare = !state.bare; update(true) }
  rows.forEach((b,i) => b.onclick = () => {
    state.prediction = c.figure.rows[i].stage.prediction
    state.bare = false
    update(true)
  })
  update()
}

function figure(f, i) {
  if (f.type === 'mapped') {
    const placed = Object.values(D.sites).filter(s => s.x)
    const angles = placed.filter(s => s.axes).length
    return `<figure class="map-key">
      <figcaption>${esc(f.title)} <a href="#/openings">Explore all ${placed.length}</a></figcaption>
      <div class="key"><span><i></i>${angles} with angles</span><span><i class="hollow"></i>${placed.length - angles} with positions only</span></div>
      <label><input type="checkbox" data-show-fit checked><span>Lines to fit</span></label>
      <p>${inlineText(f.note)}</p>
    </figure>`
  }
  if (f.type === 'clearance') return clearanceControls()
  if (f.type === 'photos') return `<figure data-fig="${i}"><figcaption>${esc(f.title || D.names[f.site] + ' in ' + D.photos[f.site].length + ' photographs')}</figcaption>${crops(f.site)}</figure>`
  if (f.type === 'choices') {
    const head = f.columns ? `<thead><tr><th scope="col">${esc(f.itemLabel || 'Included')}</th>${f.columns.map(c => `<th scope="col">${esc(c)}</th>`).join('')}</tr></thead>` : ''
    return `<figure class="choices"><figcaption>${esc(f.title)}</figcaption><table>${head}<tbody>${f.rows.map((r, j) => `<tr><td><button class="pick" data-row="${j}">${esc(r.label)}</button></td>${(r.cells || []).map(c => `<td>${c.toFixed(f.digits ?? 1).replace('-', '−')}</td>`).join('')}</tr>`).join('')}</tbody></table>${f.note ? `<p class="note">${esc(f.note)}</p>` : ''}</figure>`
  }
  const k = f.scale || 1, x = v => (v * k - f.min) / (f.max - f.min) * 100, show = v => (v * k).toFixed(f.digits) + f.unit
  const colour = ['var(--a)', 'var(--b)'], ref = f.reference
  const ticks = [0, 1, 2, 3].map(j => f.min + (f.max - f.min) * j / 3)
  const rows = f.rows.map((r, j) => {
    const [p, q] = r.cells, close = q != null && Math.abs(x(p) - x(q)) < 9, el = r.stage ? 'button' : 'div'
    const val = (v, other) => { const edge = v < other && x(v) < 14, right = other == null || v >= other || edge; return `<em class="${right ? '' : 'left'}" style="left:${x(v)}%${edge ? ';background:#fff;padding-right:4px' : ''}">${show(v)}</em>` }
    const labels = q == null ? val(p) : close ? (Math.round(p * k * 10 ** f.digits) === Math.round(q * k * 10 ** f.digits) ? val(Math.max(p, q)) : val(Math.max(p, q), Math.min(p, q)) + (Math.min(x(p), x(q)) > 14 ? val(Math.min(p, q), Math.max(p, q)) : '')) : val(p, q) + (Math.min(p, q) === q && x(q) < 14 ? '' : val(q, p))
    const all = f.series.map((s, n) => `${s.name}: ${show(r.cells[n])}`).join(', ')
    return `<${el} class="row" ${r.stage ? `data-row="${j}"` : ''} title="${esc(all)}"><span>${esc(r.label)}</span><span class="track" role="img" aria-label="${esc(all)}">${ref ? `<span class="ref" style="left:${x(ref.value)}%"></span>` : ''}${q != null ? `<span class="bar" style="left:${Math.min(x(p), x(q))}%;width:${Math.abs(x(p) - x(q))}%"></span>` : ''}${labels}${r.cells.map((v, n) => `<b class="${n ? 'sq' : ''}" style="left:${x(v)}%;background:${colour[n]}${q != null && Math.abs(x(p) - x(q)) < 2 ? ';margin-top:' + (n ? 0 : -11) + 'px' : ''}"></b>`).join('')}</span></${el}>`
  }).join('')
  return `<figure><figcaption>${esc(f.title)}</figcaption><div class="key">${f.series.map((s, n) => `<span><i class="${n ? 'sq' : ''}" style="background:${colour[n]}"></i>${esc(s.name)}</span>`).join('')}${ref ? `<span>┆ ${esc(ref.label)}</span>` : ''}</div><div class="dots">${rows}<div class="axis">${ticks.map(t => `<span style="left:${(t - f.min) / (f.max - f.min) * 100}%">${+t.toFixed(1)}</span>`).join('')}</div></div><p class="note">${f.lower == null ? 'Higher is better. ' : f.lower ? 'Lower is better. ' : ''}${esc(f.note || '')}</p></figure>`
}
function crops(site) {
  const list = D.photos[site] || []
  return `<div class="crops">${list.map(([v, src, line]) => `<div class="crop"><img alt="${esc(D.names[site])} in photograph ${v}" src="data:image/webp;base64,${src}">${line ? `<svg viewBox="0 0 288 288" aria-hidden="true"><polygon points="${line.join(' ')}"/></svg>` : ''}<span>${v}</span></div>`).join('')}</div>${list.some(p => p[2]) ? '<button class="link" data-outline>Hide outlines</button>' : ''}`
}
column.addEventListener('click', e => {
  const b = e.target.closest('[data-outline]')
  if (!b) return
  const on = b.previousElementSibling.classList.toggle('bare')
  b.textContent = on ? 'Show outlines' : 'Hide outlines'
})

function cornerControls() {
  return `<div class="red-tools corner-tools">
    <div role="group" aria-label="Photograph">
      <button data-corner="N087">Field</button>
      <button data-corner="D302">Recovered</button>
      <button data-corner="test">Check the fit</button>
    </div>
    <div data-measure>
      <label for="span">Horizontal span along the seam <output for="span"></output></label>
      <input id="span" type="range" min="35" max="280" step="5" value="35">
      <div class="readings"><div>Field <b data-deg="N087"></b></div><div>Recovered <b data-deg="D302"></b></div></div>
      <p>We aligned the photos using 12 nearby details. The angles show what the field camera sees. The tilt of the metal remains uncertain.</p>
    </div>
    <div data-fit hidden>
      <p>The white ring marks the corner in the original close-up. We left it out of both fits.</p>
      <div class="readings"><div>Middle plane <b data-miss="middle"></b></div><div>12 nearby details <b data-miss="warp"></b></div></div>
      <p>Extending the plane from the middle of the strip misses the corner. Matching nearby details locates it more closely.</p>
    </div>
    <button class="link" data-trace>Hide lines</button>
  </div>`
}

function bindCorner() {
  const {views, raw, box, points} = D.corner
  const tabs = $$('[data-corner]', column), slider = $('#span'), toggle = $('[data-trace]', column)
  let view = 'N087', bare = false
  viewer.innerHTML = `<div class="corner-head"></div><svg role="img" xmlns="http://www.w3.org/2000/svg"><image/><g fill="none" stroke-linecap="round" stroke-linejoin="round"></g></svg><div class="corner-key"></div>`
  const svg = $('svg', viewer), layer = $('g', svg), img = $('image', svg)
  const gold = '#ffcf46', blue = '#4bffff'
  const circle = ([x,y], r, color) => `<circle cx="${x}" cy="${y}" r="${r}" stroke="#12212a" stroke-width="${r*.48}"/><circle cx="${x}" cy="${y}" r="${r}" stroke="${color}" stroke-width="${r*.29}"/>`
  const line = (coords, color, width=2, dash='') => [1,0].map(bg => `<polyline points="${coords.join(' ')}" stroke="${bg ? '#12212a' : color}" stroke-width="${width*(bg ? 1.85 : 1)}" ${dash && !bg ? `stroke-dasharray="${dash}"` : ''}/>`).join('')
  function measure() {
    const i = (slider.valueAsNumber-35)/5
    const {paint, edge, series} = views[view], {px, end, angle} = series[i]
    $('output', column).textContent = px+' px'
    for (const el of $$('[data-deg]', column)) el.textContent = views[el.dataset.deg].series[i].angle.toFixed(1)+'°'
    const [x,y] = paint[0], back = Math.atan2(end[1]-y, end[0]-x) - Math.PI
    const ray = (t,r) => [x+r*Math.cos(t), y+r*Math.sin(t)]
    const arc = Array.from({length:41}, (_,j) => ray(back+j/40*angle*Math.PI/180, 31))
    layer.innerHTML = line(edge.filter(([x,y]) => x < box[2] && y < box[1]+box[3]), blue, 1.5) + line(paint, gold) + line([ray(back,43),end], 'white', 2, '5 4') +
      line(arc, 'white', 1.8) + circle(paint[0], 6, 'white') + circle(end, 5, 'white')
    svg.setAttribute('aria-label', `Upper paint corner, ${px} pixels across, ${angle.toFixed(1)} degrees in the aligned photograph`)
  }
  function show() {
    const test = view === 'test', field = view === 'N087'
    tabs.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.corner === view)))
    $('[data-measure]', column).hidden = test
    $('[data-fit]', column).hidden = !test
    $('.corner-head', viewer).textContent = field ? 'N087  ·  Field photograph  ·  Jeroen Akkermans' :
      'D302  ·  '+(test ? 'Original view' : 'Aligned with N087')+'  ·  Dutch Safety Board'
    $('.corner-key', viewer).innerHTML = test ?
      '<span>○ Observed</span><span>× Middle plane</span><span>+ Nearby details</span>' :
      '<span>Span – – –</span><span>Paint</span><span>Metal lip</span>'
    svg.setAttribute('viewBox', test ? '219 62 110 83' : box.join(' '))
    const [x,y,w,h] = test ? [0,0,490,489] : box
    Object.entries({x:x-.5,y:y-.5,width:w,height:h,href:test ? raw : views[view].src}).forEach(([k,v]) => img.setAttribute(k,v))
    if (!test) return measure()
    const cross = ([x,y], color, angle) => `<g transform="translate(${x} ${y}) rotate(${angle})">${line([[-2,0],[2,0]], color,.52)}${line([[0,-2],[0,2]], color,.52)}</g>`
    layer.innerHTML = circle(points.observed, 3.8, 'white') + cross(points.middle, gold, 45) + cross(points.warp, blue, 0)
    for (const el of $$('[data-miss]', column)) {
      const q = points[el.dataset.miss]
      el.textContent = Math.hypot(q[0]-points.observed[0], q[1]-points.observed[1]).toFixed(1)+' px'
    }
    svg.setAttribute('aria-label','Observed corner and two predictions in the recovered-piece photograph')
  }
  for (const button of tabs) button.onclick = () => { view = button.dataset.corner; show() }
  slider.oninput = measure
  toggle.onclick = () => {
    bare = !bare
    layer.style.display = bare ? 'none' : ''
    toggle.textContent = bare ? 'Show lines' : 'Hide lines'
  }
  show()
}

// ---------- pages
// The three views share a single fit. The side view exposes the depth
// compressed by the opening camera. The last view locates the cockpit.
function bindMapped(start) {
  const side = D.story.chapters.find(c => c.id === 'origin').stage
  const views = [
    ['Cockpit', start],
    ['Side view', {...start, view: 'fit', yaw: side.yaw, pitch: side.pitch, shell: side.shell}],
    ['Aircraft', {view: 'aircraft', yaw: 52, pitch: 14, shell: 1}]
  ]
  const lines = $('[data-show-fit]', column)
  if (!stage.ok) { lines.closest('label').hidden = true; return }
  controls.innerHTML = `<div role="group" aria-label="Camera view">${views.map(([name, state]) =>
    `<button type="button" data-camera-view="${state.view}">${name}</button>`).join('')}</div>`
  const buttons = $$('[data-camera-view]', controls)
  let showLines = start.rays
  function choose(i) {
    const state = views[i][1]
    buttons.forEach((b, j) => b.setAttribute('aria-pressed', String(i === j)))
    lines.disabled = state.view === 'aircraft'
    lines.checked = !lines.disabled && showLines
    $('#caption').textContent = lines.disabled ? 'Drag to rotate' : 'Drag to rotate · Select a mark to inspect it'
    stage.set({...state, rays: lines.checked, fits: lines.checked})
  }
  buttons.forEach((button, i) => button.onclick = () => choose(i))
  lines.onchange = () => {
    showLines = lines.checked
    stage.set({rays: showLines, fits: showLines}, {merge: true, keepCamera: true})
  }
  choose(0)
}

function layout(kind) {
  page.className = kind
  stageBox.hidden = kind !== 'split'
  viewer.hidden = kind !== 'study' && kind !== 'corner'
  viewer.onclick = null
  viewer.replaceChildren()
  controls.onchange = null
  controls.replaceChildren(); $('#caption').textContent = ''
}
const pages = {
  overview() {
    layout('wide')
    page.classList.add('ov-page')
    column.innerHTML=overview(D)
    document.title='What happened at the cockpit? | MH17'
  },
  story(id, selection) {
    const all = D.story.chapters, n = Math.max(0, all.findIndex(c => c.id === id)), c = all[n]
    layout(c.stage.shared || c.stage.later || c.stage.spacing || c.stage.colour || c.stage.rear || c.stage.centres || c.stage.perspective || c.stage.rimCheck || c.stage.axisCheck || c.stage.layerCheck || c.stage.widthCheck || c.stage.fieldCheck || c.stage.corner || c.stage.stripTilt || c.stage.ringShift ? 'corner' : 'split')
    if (c.stage.view === 'fit' || c.stage.view === 'mapped') page.classList.add('fit-page')
    if (c.scope) page.classList.add('welcome')
    column.innerHTML = `<div class="story"><h1>${esc(c.title)}</h1>
      ${c.scope ? `<p class="mission">${esc(D.story.mission)} <a href="${esc(D.story.repository)}" target="_blank" rel="noopener">Source on GitHub</a></p>` : ''}
      <div class="text">${c.text.map(t => `<p>${inlineText(t)}</p>`).join('')}</div>
      ${c.figure ? figure(c.figure, 0) : ''}
      ${c.more ? `<p>${inlineText(c.more)}</p>` : ''}
      ${c.stage.red && stage.ok ? redControls() : ''}
      ${c.stage.bend && stage.ok ? bendControls() : ''}
      ${c.stage.rimCheck ? rimControls() : ''}
      ${c.stage.perspective ? perspectiveControls() : ''}
      ${c.stage.centres ? centresControls() : ''}
      ${c.stage.shared ? sharedControls() : ''}
      ${c.stage.later ? laterControls() : ''}
      ${c.stage.spacing ? spacingControls() : ''}
      ${c.stage.colour ? colourControls() : ''}
      ${c.stage.rear ? rearControls() : ''}
      ${c.stage.axisCheck ? axisControls() : ''}
      ${c.stage.layerCheck ? layerControls() : ''}
      ${c.stage.widthCheck ? widthControls() : ''}
      ${c.stage.fieldCheck ? fieldControls() : ''}
      ${c.stage.corner ? cornerControls() : ''}
      ${c.stage.ringShift ? shiftControls() : ''}
      ${c.stage.stripTilt ? tiltControls() : ''}
      ${c.stage.gouges && stage.ok ? '<button class="btn" data-roof>Locate on cockpit</button> <button class="link" data-bare>Hide lines</button>' : ''}
      ${c.findings ? findings() + `<p style="margin-top:16px"><a class="btn" href="#/extend">What to test next</a></p>` : ''}
      ${c.scope ? `<p class="scope">${inlineText(D.story.scope)}</p>` : ''}
      ${c.studies ? `<div class="related"><h2>Behind this step</h2><ul>${c.studies.map(s => `<li>${studyLink(s)}</li>`).join('')}</ul></div>` : ''}</div>
      <div class="pager"><nav class="rail" aria-label="Chapters">${all.map((x, i) => `<a href="#/story/${x.id}" title="${esc(x.title)}" aria-label="${i + 1}. ${esc(x.title)}" class="${i < n ? 'done' : ''}" ${i === n ? 'aria-current="step"' : ''}></a>`).join('')}</nav>
      <div class="steps"><label><span aria-hidden="true">${n + 1} of ${all.length}</span><select id="chapter-jump" aria-label="Choose a chapter">${all.map((x, i) => `<option value="${x.id}" ${i === n ? 'selected' : ''}>${i + 1}. ${esc(x.title)}</option>`).join('')}</select></label>${n ? `<a class="btn" href="#/story/${all[n - 1].id}">Back</a>` : ''}${n < all.length - 1 ? `<a class="btn main" href="#/story/${all[n + 1].id}">${n ? 'Next' : 'Begin'}</a>` : `<a class="btn main" href="#/openings">Explore the openings</a>`}</div></div>`
    const jump = $('#chapter-jump')
    jump.onchange = () => go('story', jump.value)
    if (c.stage.view === 'mapped') bindMapped(c.stage)
    else if (c.stage.shared) bindShared()
    else if (c.stage.later) bindLater(selection)
    else if (c.stage.spacing) bindSpacing()
    else if (c.stage.colour) bindColour(selection)
    else if (c.stage.rear) bindRear(selection)
    else if (c.stage.centres) bindCentres()
    else if (c.stage.perspective) bindPerspective()
    else if (c.stage.rimCheck) bindRim()
    else if (c.stage.axisCheck) bindAxis()
    else if (c.stage.layerCheck) bindLayers()
    else if (c.stage.widthCheck) bindWidths()
    else if (c.stage.fieldCheck) bindField()
    else if (c.stage.corner) bindCorner()
    else if (c.stage.ringShift) bindShift()
    else if (c.stage.stripTilt) bindTilt()
    else if (!c.stage.red && !c.stage.bend) stage.set?.({...c.stage})
    if (c.figure?.type === 'clearance') bindClearance(c.stage)
    if (stage.ok && c.stage.view !== 'mapped') $('#caption').textContent = c.stage.caption || ''
    const rows = $$('[data-row]', column)
    const press = j => rows.forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.row === j)))
    if (c.stage.red && stage.ok) bindRed(c, rows)
    else if (c.stage.bend && stage.ok) bindBend(c, rows)
    else if (rows.length) {
      press(c.figure.rows.findIndex(r => r.stage && Object.entries(r.stage).every(([k, v]) => k === 'caption' || (c.stage[k] ?? {pose: 'measured'}[k]) === v)))
      const locate = $('[data-roof]', column), bare = $('[data-bare]', column)
      let choice = c.stage, wide = false, hidden = false
      const show = keepCamera => {
        const next = wide ? {...choice, view: 'cockpit', yaw: -40, pitch: 40, shell: .16, caption: 'Above the right windscreen'} :
          hidden ? {...choice, gouges: null, caption: 'N012 · Jeroen Akkermans'} : choice
        stage.set?.(next, {keepCamera})
        if (stage.ok) $('#caption').textContent = next.caption || ''
        if (locate) {
          locate.textContent = wide ? 'Inspect gouges' : 'Locate on cockpit'
          bare.hidden = wide
          bare.textContent = hidden ? 'Show lines' : 'Hide lines'
        }
      }
      if (locate) {
        locate.onclick = () => { wide = !wide; show(false) }
        bare.onclick = () => { hidden = !hidden; show(true) }
      }
      rows.forEach(b => b.onclick = () => {
        press(+b.dataset.row)
        choice = {...c.stage, ...c.figure.rows[b.dataset.row].stage}
        const keep = !!locate && !wide
        wide = hidden = false
        show(keep)
      })
    }
    document.title = c.title + ' | MH17'
  },
  openings(site) {
    layout('split')
    if (site && !D.sites[site]?.x) site = null
    const placed = Object.keys(D.sites).filter(s => D.sites[s].x)
    if (site) dossier(site)
    else {
      const regions = [['Panel', 'July panel'], ['Roof', 'Roof'], ['Plate', 'Front plate'], ['Windows', 'Windscreen'], ['Sill', 'Sills']]
      column.innerHTML = `<div class="stack"><h1>Mapped cockpit features</h1><p class="sub">Choose one here or on the model. Filled markers have a measured angle. Hollow markers have a position only.</p>
      ${regions.map(([r, name]) => { const list = placed.filter(s => D.sites[s].region === r).sort((a, b) => !!D.sites[b].axes - !!D.sites[a].axes || D.names[a].localeCompare(D.names[b], 'en', {numeric: true})); return `<h2>${name}</h2><ul class="list">${list.map(s => `<li><button data-site="${esc(s)}"><i class="${D.sites[s].axes ? '' : 'no'}"></i>${esc(D.names[s])}</button></li>`).join('')}</ul>` }).join('')}
      <p class="sub">Another ${Object.keys(D.sites).length - placed.length} records have no reliable position. See the <a href="#/study/joint">full inventory</a>.</p></div>`
      $$('[data-site]', column).forEach(b => b.onclick = () => go('openings', b.dataset.site))
    }
    const base = {marks: 'all', parts: true, shell: .3, pose: currentTrial.pose || 'measured', trial: currentTrial.trial || 'All', model: currentTrial.model || 'point', rays: !!currentTrial.rays, axes: !!currentTrial.axes, fits: !!currentTrial.rays, fan: site ? currentTrial.fan ?? true : false, select: site}
    const flank = site && ['Panel'].includes(D.sites[site].region)
    stage.set?.(site ? {...base, view: 'site', zoom: .62, yaw: flank ? 58 : D.sites[site].region === 'Roof' ? -30 : D.sites[site].x[1] > .3 ? -28 : 20, pitch: D.sites[site].region === 'Roof' ? 38 : 14} : {...base, view: 'cockpit', yaw: 50, pitch: 14})
    if (stage.ok) stageControls(base)
    document.title = (site ? D.names[site] : 'Openings') + ' | MH17'
  },
  studies() {
    layout('wide')
    column.innerHTML = `<h1>Studies</h1><p class="lead">Each study asks one question of the photographs. The label says how its answer held up.</p>${localFiles ? '<p class="sub">This kit includes the complete Story and research notes. Standalone viewers and some supporting files are in the full project.</p>' : ''}
      <div class="legend">${Object.entries(OUTCOMES).map(([k, v]) => `<div>${tag(k)} ${v[1]}</div>`).join('')}</div>
      <div class="tools"><input type="search" id="q" placeholder="Search the notes" aria-label="Search the notes"><select id="outcome" aria-label="Outcome"><option value="">All outcomes</option>${Object.entries(OUTCOMES).map(([k, v]) => `<option value="${k}">${v[0]}</option>`).join('')}</select><label ${localFiles ? 'hidden' : ''}><input type="checkbox" id="live"> Has a 3D or photo viewer</label></div><div id="results"></div>`
    const list = () => {
      const q = $('#q').value.trim().toLowerCase(), o = $('#outcome').value, live = $('#live').checked
      const hit = D.studies.filter(s => (!o || s.outcome === o) && (!live || s.viewer) && (!q || q.split(/\s+/).every(w => (s.title + ' ' + s.answer + ' ' + s.md).toLowerCase().includes(w))))
      $('#results').innerHTML = D.themes.map(t => { const rows = hit.filter(s => s.theme === t.id); return rows.length ? `<section class="theme"><h2>${esc(t.title)}</h2><p>${esc(t.about)}</p>${rows.map(s => `<article class="study-row">${tag(s.outcome)}<div><h3><a href="#/study/${s.id}">${esc(s.title)}</a></h3><p>${inlineText(s.answer)}</p></div><span class="go">${s.viewer ? 'Interactive' : 'Notes'}</span></article>`).join('')}</section>` : '' }).join('') || '<p class="lead" style="margin-top:30px">No study matches. Try fewer words or another outcome.</p>'
    }
    $('#q').oninput = $('#outcome').onchange = $('#live').onchange = list
    list(); document.title = 'Studies | MH17'
  },
  study(id) {
    const s = D.studies.find(x => x.id === id)
    if (!s) return go('studies')
    layout(s.viewer ? 'study' : 'wide'); study = s
    const cases = D.issues.filter(i => i.studies.includes(id))
    column.innerHTML = `<div class="study-head"><a href="#/studies">All studies</a><h1>${esc(s.title)}</h1><p class="answer">${inlineText(s.answer)}</p><div class="actions">${tag(s.outcome)}${(s.more || []).map(([l, h]) => `<a href="${h}" target="_blank" rel="noopener">${esc(l)}</a>`).join('')}${cases.length ? `<a href="#/questions/${id}">${cases.length} logged ${cases.length === 1 ? 'discrepancy' : 'discrepancies'}</a>` : ''}${included(s.doc) ? `<a href="${s.doc}" target="_blank" rel="noopener">Source note</a>` : ''}</div></div><div class="md">${markdown(s.md.replace(/^# .*\n/, ''), linkTo)}</div>`
    if (s.viewer) {
      viewer.innerHTML = `<div class="top"><span>${esc(s.viewer.split('#')[0])}, ${size(s.bytes)}</span><a href="${s.viewer}" target="_blank" rel="noopener">Open in a new tab</a></div>`
      const load = () => {
        $('.ask', viewer)?.remove()
        const f = document.createElement('iframe')
        f.title = s.title; f.src = s.viewer
        // Served over http, links inside older viewers can open the note in this page.
        f.onload = () => { try { f.contentDocument.addEventListener('click', e => { const a = e.target.closest?.('a[href]'), h = a?.getAttribute('href'); if (h && /\.md(#|$)/.test(h)) { const to = linkTo(h); if (to && !to.blank) { e.preventDefault(); location.hash = to.href } } }, true) } catch {} }
        viewer.append(f)
      }
      if (s.bytes < 9e6) load()
      else { viewer.insertAdjacentHTML('beforeend', `<div class="ask"><p>This viewer embeds its photographs and takes ${size(s.bytes)} to load.</p><button class="dark">Load viewer</button></div>`); $('.ask button', viewer).onclick = load }
    }
    document.title = s.title + ' | MH17'
  },
  questions(from) {
    layout('wide')
    const s = D.studies.find(x => x.id === from), types = [...new Set(D.issues.map(i => i.type))].sort()
    column.innerHTML = `<h1>Discrepancies</h1><p class="lead">Every place where two measurements, photographs or models disagree. Each entry records what we saw, why it matters and what would settle it.</p>
      <div class="tools"><input type="search" id="q" placeholder="Search discrepancies" aria-label="Search discrepancies"><select id="state" aria-label="Status"><option value="">Open and explained</option><option value="Open">Open</option><option value="Explained">Explained</option></select><select id="type" aria-label="Type"><option value="">All types</option>${types.map(t => `<option>${esc(t)}</option>`).join('')}</select><select id="from" aria-label="Study"><option value="">All studies</option>${D.studies.filter(x => D.issues.some(i => i.studies.includes(x.id))).map(x => `<option value="${x.id}">${esc(x.title)}</option>`).join('')}</select></div><p class="sub" id="count"></p><div id="results"></div>`
    if (s) $('#from').value = s.id
    const list = () => {
      const q = $('#q').value.trim().toLowerCase(), st = $('#state').value, ty = $('#type').value, fr = $('#from').value
      const hit = D.issues.filter(i => (!st || i.status === st) && (!ty || i.type === ty) && (!fr || i.studies.includes(fr)) && (!q || q.split(/\s+/).every(w => [i.id, i.title, i.record, i.impact, i.check].join(' ').toLowerCase().includes(w))))
      $('#count').textContent = `${hit.length} shown, ${hit.filter(i => i.status === 'Open').length} open`
      $('#results').innerHTML = hit.map(i => `<details class="issue"${hit.length < 3 ? ' open' : ''}><summary><code>${i.id}</code><span>${i.status === 'Open' ? '<span class="tag open"><svg viewBox="0 0 14 14" aria-hidden="true">' + SHAPES.open + '</svg>Open</span>' : '<span class="tag holds"><svg viewBox="0 0 14 14" aria-hidden="true">' + SHAPES.holds + '</svg>Explained</span>'}</span><b>${esc(i.title)}</b></summary><div class="body"><p>${esc(i.record)}</p><p>${esc(i.impact)}</p><p><b>What would settle it.</b> ${esc(i.check)}</p><p>${i.refs.map(([l, h]) => { const t = linkTo(h); return t ? `<a href="${esc(t.href)}"${t.blank ? ' target="_blank" rel="noopener"' : ''}>${esc(l)}</a>` : esc(l) }).join(', ')}</p></div></details>`).join('') || '<p class="lead">Nothing matches these filters.</p>'
    }
    for (const k of ['q', 'state', 'type', 'from']) $('#' + k)[k === 'q' ? 'oninput' : 'onchange'] = list
    list(); document.title = 'Discrepancies | MH17'
  },
  reproduce,
  extend() {
    layout('wide')
    column.innerHTML = `<h1>What to test next</h1>${localFiles ? '<p class="sub">Use the full project to build new interactive studies. You can try different readings in this kit under <a href="#/reproduce">Reproduce</a>.</p>' : ''}<p class="lead">Tests that could move the result.</p><ol class="next">${D.story.next.map(n => `<li><h3>${esc(n.title)}</h3><p>${esc(n.why)}</p><p>${esc(n.how)} Starts from ${studyLink(n.study)}.</p></li>`).join('')}</ol><div class="md" style="margin-top:44px">${markdown(D.guide, linkTo)}</div>`
    document.title = 'Extend | MH17'
  }
}
const findings = () => `<ul class="findings">${D.story.findings.map(f => `<li>${tag(f.outcome)}<span>${esc(f.text)} <a href="#/study/${f.study}" aria-label="Evidence: ${esc(f.text)}">Evidence</a></span></li>`).join('')}</ul>`

function dossier(site) {
  const s = D.sites[site], pose = currentTrial.pose || 'measured', trial = currentTrial.trial || 'All', r = D.results[pose][trial], score = D.scores[site]
  const near = D.studies.filter(x => x.sites[site]).sort((a, b) => b.sites[site] - a.sites[site]).slice(0, 7), cases = D.issues.filter(i => i.sites.includes(site))
  const shift = pose === 'measured' && trial === 'All' && D.omit[site] ? Math.hypot(...D.omit[site].map((v, i) => v - r.point.p[i])) : null
  const deg = v => v == null ? '–' : v.toFixed(0) + '°'
  const shapes = [['9N314', 'Buk 9N314 set'], ['3 boxes', 'Three plain blocks'], ['9N314M', 'Buk 9N314M set'], ['3 disks', 'Three small discs'], ['20mm', '20 mm round'], ['30mm', '30 mm round']]
  column.innerHTML = `<div class="stack"><a class="back" href="#/openings">All openings</a><h1>${esc(D.names[site])}</h1>
    <p class="sub">${esc(({Panel: 'July panel', Plate: 'Front plate', Windows: 'Windscreen', Sill: 'Sill', Roof: 'Roof'})[s.region])}. ${s.axes ? `Angle measured in ${s.axes.length} photograph${s.axes.length > 1 ? 's' : ''}.` : s.status === 'Disputed location' ? 'The photographs disagree about its position.' : 'Position only.'}</p>
    ${D.photos[site] ? crops(site) : ''}
    ${site === 'P10' ? '<p class="note"><a href="#/story/rim-check">Check the height of the edge</a>, <a href="#/story/spacing">extend the rows of round marks</a> or <a href="#/story/perspective">try to explain it with a flat sheet</a>. <a href="#/story/centres">Change the centre readings</a> to see what survives.</p>' : ''}
    ${['P10','Below P10','P11'].includes(site) ? `<p class="note"><a href="#/story/colour/${encodeURIComponent(site)}">Compare the colour at ${esc(site)} with the background</a></p>` : ''}
    ${['P10','Below P10','P11'].includes(site) ? `<p class="note"><a href="#/story/later/${encodeURIComponent(site)}">Find this mark in nine July views</a>, including the long-lens photograph.</p>` : ''}
    ${site==='P11'?'<p class="note"><a href="#/story/shared">Could two photographs show the same point through the slot?</a></p>':''}
    ${D.rear.names.includes(site) ? `<p class="note"><a href="#/story/rear/${encodeURIComponent(site)}">Where would ${esc(site)} appear from behind?</a></p>` : ''}
    ${site === 'T02' ? '<p class="note"><a href="#/story/layer-check">Inspect the five-view depth test</a>. The upper edge and green patch are at different depths. Two tracings leave out an area the third includes.</p>' : ''}
    ${score ? '<p class="sub"><a href="#/story/width-check">Compare the width readings</a> · <a href="#/study/known-damage">Why shape cannot identify an object</a></p>' : ''}
    ${site === 'pit' ? '<p class="note">This earlier opening fit used a misplaced roof marker. See the <a href="#/study/grey-skin">corrected location at the end of the paint line</a> and the <a href="#/story/grey-skin">gouge comparison</a>.</p>' : ''}
    ${s.axes ? `<h2>How well do the fits predict its angle?</h2><table class="plain"><tr><td>Shared point</td><td>misses by ${deg(r.point.errors[site])}</td></tr><tr><td>Parallel paths</td><td>misses by ${deg(r.parallel.errors[site])}</td></tr></table>${shift != null ? `<p class="note">Leaving out this opening moves the fitted point ${shift.toFixed(1)} m.</p>` : ''}` : ''}
    ${score ? `<h2>Which shapes predict its outline?</h2><table class="plain"><thead><tr><th scope="col">Object</th><th scope="col">Overlap with left-out view</th></tr></thead>${shapes.map(([k, l]) => `<tr><td>${l}</td><td>${(score[k] * 100).toFixed(0)}%</td></tr>`).join('')}</table>` : ''}
    ${near.length ? `<h2>Studies that discuss it</h2><ul class="links">${near.map(x => `<li>${studyLink(x.id)}</li>`).join('')}</ul>` : ''}
    ${cases.length ? `<h2>Logged discrepancies</h2><ul class="links">${cases.slice(0, 6).map(i => `<li>${esc(i.title)} <span class="sub">${i.id}, ${i.status.toLowerCase()}</span></li>`).join('')}</ul>${cases.length > 6 ? `<p class="note">${cases.length - 6} more in <a href="#/questions">Discrepancies</a>.</p>` : ''}` : ''}
    ${s.record && included('census.html') ? `<p style="margin-top:14px"><a href="census.html#${encodeURIComponent(s.record)}" target="_blank" rel="noopener">Full inventory record</a></p>` : ''}</div>`
  column.scrollTop = 0
}
function stageControls(state) {
  const names = {All: 'All 31 openings', Original: 'Original 17', Balanced: 'Regions weighted equally', 'Without extra': 'Without mesh estimates', 'Openings only': 'Clear openings only', 'No weak marks': 'Without weak marks', 'Hide Panel': 'Without the panel', 'Hide Roof': 'Without the roof', 'Hide Plate': 'Without the front plate', 'Hide Windows': 'Without the windows'}
  const check = (k, l) => `<label><input type="checkbox" data-layer="${k}" ${state[k] ? 'checked' : ''}>${l}</label>`
  controls.innerHTML = check('axes', 'Long axes') + check('rays', 'Lines to fit') + (state.select ? check('fan', 'Possible paths') : '') +
    `<label>Fit <select data-pick="trial">${Object.keys(D.scenarios).map(k => `<option value="${k}" ${k === state.trial ? 'selected' : ''}>${names[k] || k}</option>`).join('')}</select></label><label>As <select data-pick="model"><option value="point">Shared point</option><option value="parallel" ${state.model === 'parallel' ? 'selected' : ''}>Parallel paths</option></select></label><label>Panel from <select data-pick="pose">${[['measured', 'Corrected matches'], ['front', 'Earlier front matches'], ['side', 'Side photo'], ['fixedScale', 'Earlier size']].map(([k, l]) => `<option value="${k}" ${k === state.pose ? 'selected' : ''}>${l}</option>`).join('')}</select></label>`
  controls.onchange = e => {
    const {layer, pick} = e.target.dataset, change = layer ? {[layer]: e.target.checked} : {[pick]: e.target.value}
    Object.assign(currentTrial, change)
    if (layer === 'rays') change.fits = e.target.checked
    if (pick && pick !== 'pose' && !stage.state.rays) { change.rays = change.fits = currentTrial.rays = true; $('[data-layer=rays]', controls).checked = true }
    const widen = change.rays && stage.state.view === 'cockpit' || pick === 'trial' && stage.state.view === 'fit'
    if (layer === 'rays' && !e.target.checked && stage.state.view === 'fit') change.view = 'cockpit'
    stage.set(widen ? {...change, view: 'fit'} : change, {merge: true, keepCamera: !widen && change.view !== 'cockpit'})
    if (stage.state.select) dossier(stage.state.select)
  }
}

// ---------- routing
const go = (...path) => { location.hash = '#/' + path.map(encodeURIComponent).join('/') }
const menu = $('#sections-toggle')
const closeMenu = () => menu.setAttribute('aria-expanded','false')
menu.onclick = () => menu.setAttribute('aria-expanded',String(menu.getAttribute('aria-expanded')!=='true'))
document.addEventListener('click',e=>{if(!menu.contains(e.target))closeMenu()})
document.addEventListener('focusin',e=>{if(!e.target.closest('header'))closeMenu()})
document.addEventListener('keydown',e=>{
  if(e.key==='Escape' && menu.getAttribute('aria-expanded')==='true'){closeMenu();menu.focus()}
})
let last = null
function route() {
  const h = location.hash
  // Addresses from before this page existed belong to the photo archive.
  if (h && !h.startsWith('#/') && h !== '#main') { if (h === '#aircraft' || !included('photo-archive.html')) return go('story'); return location.replace('photo-archive.html' + h) }
  if (h === '#main') return
  const [name = 'story', arg, selection] = h.slice(2).split('/').map(decodeURIComponent), view = pages[name] ? name : 'story'
  pages[view](arg,view==='story'?selection:undefined)
  if (last !== null) { column.scrollTop = 0; page.scrollTop = 0 }
  last = view
  closeMenu()
  const active = view === 'study' ? 'studies' : view
  $$('header nav a').forEach(a => a.dataset.tab === active ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'))
  $('span',menu).textContent=$('header nav a[aria-current]')?.textContent||'Story'
  stage.redraw?.()
}
addEventListener('keydown', e => {
  if (e.defaultPrevented || menu.getAttribute('aria-expanded')==='true' || last !== 'story' || e.altKey || e.ctrlKey || e.metaKey || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName) || e.target.classList?.contains('marks')) return
  const all = D.story.chapters, n = all.findIndex(c => location.hash.split('/')[2]===c.id), to = all[Math.max(0, n) + ({ArrowRight: 1, ArrowLeft: -1}[e.key] || NaN)]
  if (to) go('story', to.id)
})

async function boot() {
  const bytes = Uint8Array.from(atob(PACKED), c => c.charCodeAt(0))
  D = await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
  for (const s of D.studies) {
    s.originalViewer = s.viewer
    if (s.viewer && !included(s.viewer)) s.viewer = null
    if (s.more) s.more = s.more.filter(([, href]) => included(href))
  }
  for (const k of Object.keys(D.sites)) D.names[k] ||= k
  D.airframe = airframe(D.frame, D.registration, 5)
  stage = Stage(stageBox, D)
  if (!stage.ok) { $('#camera').hidden = true; stageBox.insertAdjacentHTML('beforeend', '<p class="nogl">This browser cannot draw the model because Canvas is unavailable. The text, figures and studies still work.</p>') }
  stage.onpick = k => go('openings', k)
  $('#camera').onclick = e => { const b = e.target.closest('button'); if (!b) return; b.dataset.zoom ? stage.zoom(+b.dataset.zoom) : stage.reset() }
  addEventListener('hashchange', route)
  route()
  if (stage.ok) stage.ready.then(() => {
    stage.redraw()
    requestAnimationFrame(() => $('.opening-preview')?.remove())
  })
}
boot().catch(e => {
  column.innerHTML = `<h1>The page could not start</h1><p>${esc(e.message)}</p><p>Try a current version of Chrome, Firefox or Safari, or <a href="overview.html">read the illustrated overview without JavaScript</a>.</p>`
  throw e
})
