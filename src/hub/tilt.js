// Mounted views use endpoint predictions. The field pair uses omitted neighbours.
function tiltControls() {
  return `<div class="red-tools corner-tools tilt-tools">
    <div role="group" aria-label="Test">
      <button data-test="mounted">Mounted paint line</button>
      <button data-test="field">Around R03</button>
    </div>
    <section data-display>
      <div role="group" aria-label="Mounted photographs">
        ${Object.keys(D.tilt.mounted).map(k => `<button data-mount="${k}">${k}</button>`).join('')}
      </div>
      <table><thead><tr><th>Line</th><th>Length</th><th data-metric>Lip error</th></tr></thead><tbody></tbody></table>
      <button class="btn" data-align>Align at lip</button>
      <p data-hint></p>
    </section>
    <section data-field-test hidden>
      <p>Median error for nine details in N088</p>
      <div role="group" aria-label="Tilt to test">
        <button data-plane="middle">Middle<b></b></button>
        <button data-plane="upper">Corner<b></b></button>
        <button data-plane="fold">Local fold<b></b></button>
      </div>
      <label><input type="checkbox" data-triples> Leave out three at a time</label>
      <button class="btn" data-reference>See N087</button>
      <p>We placed each tilt on the same patch. Lines join predictions to observed centres. R03 stayed out of the fit.</p>
    </section>
    <button class="link" data-bare-tilt>Hide markings</button>
  </div>`
}

function bindTilt() {
  const {photos, mounted, field, points, triples} = D.tilt
  const root = $('.tilt-tools', column)
  const check = $('[data-triples]', root), align = $('[data-align]', root), ref = $('[data-reference]', root)
  const bare = $('[data-bare-tilt]', root)
  const colors = {observed:'white', middle:'#ffcf46', upper:'#4bffff', fold:'#4bffff'}
  const labels = {observed:'Observed', middle:'Middle', upper:'Corner', fold:'Local fold'}
  const dist = (a,b) => Math.hypot(a[0]-b[0],a[1]-b[1])
  const px = n => n.toFixed(1)+' px'
  let test = 'mounted', camera = 'X16', plane = 'middle', aligned = false, first = false, hidden = false
  viewer.innerHTML = `<div class="corner-head"></div><svg role="img"><image/><g fill="none" stroke-linecap="round"></g></svg><div class="corner-key"></div>`
  const svg = $('svg', viewer), layer = $('g', svg)
  function ink(shape, color, width) {
    return `<g stroke="#18232e" stroke-width="${width*1.95}">${shape}</g><g stroke="${color}" stroke-width="${width}">${shape}</g>`
  }
  function segment([x,y],[u,v]) {
    return `<path d="M${x} ${y}L${u} ${v}"/>`
  }
  function ring([x,y], r) {
    return `<circle cx="${x}" cy="${y}" r="${r}"/>`
  }
  function showPhoto(id, description, key) {
    const {crop:[x,y,w,h],src,credit} = photos[id]
    $('.corner-head',viewer).textContent = `${id}  ·  ${description}  ·  ${credit}`
    $('.corner-key',viewer).innerHTML = key.map(([color,label])=>`<span style="color:${colors[color]}">${label}</span>`).join('')
    svg.setAttribute('viewBox', [x-.5,y-.5,w,h].join(' '))
    svg.setAttribute('aria-label',id+' · '+description+' · '+key.map(k=>k[1]).join(', '))
    const img = $('image',svg)
    for (const [k,v] of Object.entries({x:x-.5,y:y-.5,width:w,height:h,href:src})) img.setAttribute(k,v)
  }
  function display() {
    const lines = mounted[camera], start = lines.observed[0], end = lines.observed[1]
    const size = photos[camera].crop[2]/130
    const list = ['middle','upper','observed']
    showPhoto(camera,aligned ? 'Aligned at lip' : 'As projected', ['observed','middle','upper'].map(k=>[k,labels[k]]))
    $('[data-metric]',root).textContent = aligned ? 'Far end error' : 'Lip error'
    const rows = {}
    layer.innerHTML = list.map(k=>{
      const [p,q] = lines[k]
      const a = aligned ? start : p, b = [q[0]+a[0]-p[0],q[1]+a[1]-p[1]]
      const error = aligned ? dist(b,end) : dist(p,start)
      rows[k] = `<tr><td>${labels[k]}</td><td>${px(dist(p,q))}</td><td>${k==='observed' ? '—' : px(error)}</td></tr>`
      const line = segment(a,b)+ring(a,1.7*size)+ring(b,1.1*size)
      return ink(line,colors[k],size*(k==='observed' ? .42 : .61))
    }).join('')
    $('tbody',root).innerHTML = ['observed','middle','upper'].map(k=>rows[k]).join('')
    align.textContent = aligned ? 'Restore positions' : 'Align at lip'
    align.setAttribute('aria-pressed',String(aligned))
    $('[data-hint]',root).textContent = (aligned ? 'The lines now share a start. The gap at the far end tests length and direction together.' :
      'Align at the left end of the white line to compare length and direction.') +
      (camera.startsWith('D') ? ' Both ends are blurred in this photo.' : '')
  }
  function neighbours() {
    const active = check.checked ? triples : field
    const keys = Object.keys(active), obs = k => first ? points[k].slice(0,2) : points[k].slice(2)
    for (const b of $$('[data-plane]',root)) {
      const errors = keys.map(k=>dist(active[k][b.dataset.plane],points[k].slice(2))).sort((a,b)=>a-b)
      $('b',b).textContent = px(errors[4])
    }
    showPhoto(first ? 'N087' : 'N088',first ? 'Reference' : 'Predictions',
      [['observed','○ Observed'],['middle','R03'],...(first ? [] : [['upper','+ '+labels[plane]]])])
    const r = obs('R03')
    let marks = ink(ring(r,10),colors.middle,1.2)
    if (!first) for (const k of keys) {
      const q = active[k][plane], [x,y] = q
      marks += ink(segment(obs(k),q)+segment([x-3,y],[x+3,y])+segment([x,y-3],[x,y+3]),colors.upper,1.12)
    }
    layer.innerHTML = marks+keys.map(k=>ink(ring(obs(k),6),colors.observed,1.05)).join('')
    ref.textContent = first ? 'See predictions in N088' : 'See N087'
  }
  function draw() {
    const isMounted = test === 'mounted'
    $('[data-display]',root).hidden = !isMounted
    $('[data-field-test]',root).hidden = isMounted
    for (const [name,value] of Object.entries({test,mount:camera,plane})) {
      for (const b of $$(`button[data-${name}]`,root)) b.setAttribute('aria-pressed',String(b.dataset[name]===value))
    }
    if (isMounted) display()
    else neighbours()
    bare.textContent = hidden ? 'Show markings' : 'Hide markings'
    layer.style.display = hidden ? 'none' : ''
    $('.corner-key',viewer).style.visibility = hidden ? 'hidden' : ''
  }
  for (const b of $$('button', root)) b.onclick = () => {
    if (b === bare) hidden = !hidden
    else {
      hidden = false
      if (b.dataset.test) test = b.dataset.test
      if (b.dataset.mount) camera = b.dataset.mount
      if (b.dataset.plane) { plane = b.dataset.plane; first = false }
      if (b === align) aligned = !aligned
      if (b === ref) first = !first
    }
    draw()
  }
  check.onchange = () => { first = hidden = false; draw() }
  draw()
}
