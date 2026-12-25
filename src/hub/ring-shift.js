// A translation in the photograph, a depth-free test and a separate fit
// between mounted views. None of these controls updates the 3D placement.
function shiftControls() {
  return `<div class="red-tools corner-tools tilt-tools shift-tools">
    <div role="group" aria-label="Comparison">
      <button data-shift="positions">By the break</button>
      <button data-shift="lines">Any depth</button>
      <button data-shift="mounted">Mounted pair</button>
    </div>
    <div role="group" aria-label="Destination photograph">
      <button data-dest="X16">X16</button><button data-dest="H12">H12</button>
    </div>
    <label data-method hidden><input type="checkbox" data-affine> Allow shear and unequal scales</label>
    <button class="btn" data-shift-align>Align on break</button>
    <button class="btn" data-shift-source></button>
    <button class="btn" data-zoom-shift></button>
    <div data-shift-results aria-live="polite"></div>
    <details data-depth>
      <summary>Vary the recovered camera fit</summary>
      <label>Focal length in D302 <output data-focal-value></output>
        <input type="range" data-focal aria-label="D302 focal length in pixels">
      </label>
      <div data-depth-errors></div>
      <button class="link" data-reset-depth>Reset to best control fit</button>
    </details>
    <p data-shift-hint></p>
    <button class="link" data-shift-hide></button>
  </div>`
}

function bindShift() {
  const {photos,points,mounted,depth} = D.shift
  const root = $('.shift-tools',column)
  const ui = s => $(s,root)
  const results = ui('[data-shift-results]'), method = ui('[data-affine]')
  const align = ui('[data-shift-align]'), reference = ui('[data-shift-source]'), bare = ui('[data-shift-hide]')
  const zoom = ui('[data-zoom-shift]'), slider = ui('[data-focal]')
  const cameras = Object.keys(depth).map(Number).sort((a,b)=>a-b)
  slider.min = cameras[0]
  slider.max = cameras[cameras.length-1]
  slider.step = cameras[1]-cameras[0]
  slider.value = D.shift.focal
  let close = false, mode = 'positions', dest = 'X16', aligned = false, source = false, hidden = false, focus = 'lip'
  viewer.innerHTML = '<div class="corner-head"></div><svg role="img"><image/><g fill="none" stroke-linecap="round"></g></svg><div class="corner-key"></div>'
  const svg = $('svg',viewer), layer = $('g',svg)
  const plus = (p,q,t=1) => p.map((n,i)=>n+t*q[i])
  const diff = (p,q) => plus(p,q,-1)
  const gap = (p,q) => Math.hypot(...diff(p,q))
  const px = v => v.toFixed(1)+' px'
  const gold = '#ffcf46', blue = '#4bffff'
  function draw() {
    const pair = mode==='mounted', free = mode==='lines'
    const target = pair ? 'H12' : dest, from = pair ? 'X16' : 'N087'
    const id = source ? from : target
    const obs = key => points[key][target]
    const camera = depth[slider.value]
    const fitted = pair ? mounted[method.checked ? 'affine' : 'similarity'] :
      free ? D.shift.lines[target] : camera[target]
    ui('[data-depth]').hidden = mode!=='positions'
    ui('[data-focal-value]').textContent = slider.value+' px'
    ui('[data-depth-errors]').textContent = 'Control RMS '+camera.rms.toFixed(2)+' px · Break miss '+px(camera.breakMiss)
    ui('[data-reset-depth]').disabled = +slider.value===D.shift.focal
    const keys = Object.keys(fitted)
    if (!keys.includes(focus)) focus = 'lip'
    const delta = pair || !aligned ? [0,0] : diff(obs('outer'),free ? fitted.outer.foot : fitted.outer)
    function prediction(k) {
      if (!free) return plus(fitted[k],delta)
      const {foot,normal:n} = fitted[k]
      return plus(foot,n,delta[0]*n[0]+delta[1]*n[1])
    }
    const paint = k => k==='lip' || k==='tear'
    const rim = k => pair ? !paint(k) && !k.startsWith('mark') && k!=='curl' : !paint(k)
    const {src,crop,credit} = photos[id]
    const [x,y,w,h] = crop
    let box = pair || source ? crop : id==='X16' ?
      (free ? [-40,-34,154,116] : [-14,-6,120,90]) : [800,329,36,27]
    if (!source && mode==='positions' && (ui('[data-depth]').open || +slider.value!==D.shift.focal)) {
      box = id==='X16' ? [-42,-20,168,126] : [791,326,52,39]
    }
    if (pair && close) {
      const [u,v] = points[focus][id], span = id==='H12' ? 46 : 155
      const start = (t,min,length,size) => Math.max(min,Math.min(t-size/2,min+length-size))
      box = [start(u,x,w,span),start(v,y,h,span*.75),span,span*.75]
    }
    svg.setAttribute('viewBox',[box[0]-.5,box[1]-.5,box[2],box[3]].join(' '))
    for (const [k,v] of Object.entries({x:x-.5,y:y-.5,width:w,height:h,href:src})) $('image',svg).setAttribute(k,v)
    let title = source ? 'Reference' : pair ? 'Predictions from X16' : aligned ? 'Aligned on break' : free ? 'Possible positions' : 'Original placement'
    if (!source && mode==='positions' && +slider.value!==D.shift.focal) title += ' · '+slider.value+' px'
    $('.corner-head',viewer).textContent = id+'  ·  '+title+'  ·  '+credit
    svg.setAttribute('aria-label',id+' · '+title+' · '+points[focus].name)
    const unit = box[2]/540
    const line = ([x,y],[a,b]) => `<path d="M${x} ${y}L${a} ${b}"/>`
    const ring = ([x,y],size) => `<circle cx="${x}" cy="${y}" r="${size*unit}"/>`
    function ink(shape,color,width=2) {
      return `<g stroke="#18232e" stroke-width="${unit*(width+2.8)}">${shape}</g><g stroke="${color}" stroke-width="${unit*width}">${shape}</g>`
    }
    const at = k => points[k][id]
    let marks = ink(line(at('lip'),at('tear')),'white',1.6)
    if (!source && mode==='positions') marks += ink(line(prediction('lip'),prediction('tear')),blue)
    for (const k of keys) {
      const color = rim(k) ? gold : 'white', selected = k===focus
      if (selected && mode!=='positions') marks += ink(ring(at(k),16),color,1.4)
      if (free && !source && selected) {
        const [a,b] = fitted[k].normal, p = prediction(k), dir = [b,-a]
        marks += ink(line(plus(p,dir,-box[2]),plus(p,dir,box[2])),blue,1.6)+ink(line(p,obs(k)),blue)
      }
      marks += ink(ring(at(k),pair ? 8 : 10),color)
      if (source || (free && !selected)) continue
      const p = prediction(k), size = (pair ? 6 : 7)*unit
      marks += ink(line(plus(p,[-size,0]),plus(p,[size,0]))+line(plus(p,[0,-size]),plus(p,[0,size])),blue)
    }
    layer.innerHTML = marks
    const key = $('.corner-key',viewer)
    key.innerHTML = '<span style="color:white">'+(pair ? 'Sheet' : 'Paint')+'</span><span style="color:'+gold+'">Rim</span>'+
      (source ? '' : '<span style="color:'+blue+'">'+(free ? 'Possible positions' : '+ Prediction')+'</span>')
    layer.style.display = hidden ? 'none' : ''
    key.style.visibility = hidden ? 'hidden' : ''
    for (const b of $$('[data-shift]',root)) b.setAttribute('aria-pressed',String(b.dataset.shift===mode))
    for (const b of $$('[data-dest]',root)) b.setAttribute('aria-pressed',String(b.dataset.dest===dest))
    ui('[data-dest]').parentElement.hidden = pair
    ui('[data-method]').hidden = !pair
    zoom.hidden = !pair
    zoom.textContent = close ? 'Whole rim' : 'Zoom to detail'
    zoom.setAttribute('aria-pressed',String(close))
    align.hidden = pair
    align.textContent = aligned ? 'Restore positions' : 'Align on break'
    align.setAttribute('aria-pressed',String(aligned))
    reference.textContent = 'See '+(source ? target : from)
    bare.textContent = hidden ? 'Show markings' : 'Hide markings'
    const error = k => px(gap(obs(k),prediction(k)))
    const rows = pair ? [] : keys.map(k=>`<tr><td>${free ? '<button class="link" data-detail="'+k+'" aria-pressed="'+(focus===k)+'">'+points[k].name+'</button>' : points[k].name}</td><td>${aligned && k==='outer' ? 'Aligned' : error(k)}</td></tr>`)
    if (pair) {
      results.innerHTML = `<label>Inspect a detail in H12<select data-rim-detail>${keys.map(k=>`<option value="${k}" ${k===focus?'selected':''}>${points[k].name} · ${error(k)}</option>`).join('')}</select></label>
        <div class="readings">${['lip','tear'].map(k=>`<div>${points[k].name}<b>${error(k)}</b></div>`).join('')}</div>`
    } else {
      results.innerHTML = `<table><thead><tr><th>Detail</th><th>${free?'Closest miss':'Error'} in ${target}</th></tr></thead><tbody>${rows.join('')}</tbody></table>`
    }
    ui('[data-shift-hint]').textContent = pair ?
      'Seven details along the rim set the alignment. Each rim detail is left out of its own prediction. The white squares are visible only on display.' : free ?
      'Choose a detail. As its depth changes, its prediction moves along the cyan line. The table gives the shortest distance to that line.' :
      aligned ? 'Only the break sets the shift. Both paint ends and the nick are checks.' :
      'The upper gold circle marks the break. Align there to see how far the paint prediction still misses.'
    if (free && aligned) ui('[data-shift-hint]').textContent = 'Every line moved by the shortest shift that puts the break on its line. Choose a detail to see the remaining gap.'
    if (source && !pair) ui('[data-shift-hint]').textContent = 'Gold circles mark details on the rim in the field. White follows the paint boundary. Errors are measured in '+target+'.'
    if (id==='H12' && !pair) ui('[data-shift-hint]').textContent += ' The break is blurred in H12.'
  }
  root.onclick = e => {
    const b = e.target.closest('button')
    if (!b) return
    if (b===bare) hidden = !hidden
    else {
      hidden = false
      if (b.dataset.shift) { mode = b.dataset.shift; close = aligned = source = false; focus = 'lip' }
      if (b.dataset.dest) { dest = b.dataset.dest; source = false }
      if (b.dataset.detail) { focus = b.dataset.detail; source = false }
      if (b===align) { aligned = !aligned; source = false }
      if (b===ui('[data-reset-depth]')) { slider.value = D.shift.focal; source = false }
      if (b===zoom) close = !close
      if (b===reference) source = !source
    }
    draw()
    if (b.dataset.detail) ui('[data-detail='+focus+']').focus({preventScroll:true})
  }
  ui('[data-depth]').ontoggle = draw
  slider.oninput = () => { source = hidden = false; draw() }
  root.onchange = e => {
    if (e.target.matches('[data-rim-detail]')) focus = e.target.value
    source = hidden = false
    draw()
    if (e.target.matches('[data-rim-detail]')) ui('[data-rim-detail]').focus({preventScroll:true})
  }
  draw()
}
