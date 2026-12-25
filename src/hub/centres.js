// Tile coordinates are measured from the centre of the first pixel. Compare
// repeated sightings only after putting both into the original crop frame.
function readingDisplacements(data, read) {
  const first = new Map(), changes = [], repeats = []
  for (const [i,w] of data.windows.entries()) {
    if (read[i].x === null) continue
    const p = [read[i].x + Number(w.left), read[i].y + Number(w.top)]
    const key = w.view + '/' + w.mark
    const distance = q => Math.hypot(p[0] - q[0], p[1] - q[1])
    if (w.repeat === '0') {
      first.set(key,p)
      changes.push(distance(D.rim.frames[w.view].marks[w.mark]))
    } else if (first.has(key)) repeats.push(distance(first.get(key)))
  }
  return {changes, repeats}
}

function centresControls() {
  return `<div class="field-tools rim-tools centres-tools">
    <div class="field-settings">
      <label>Photograph<select data-centre-view>${D.rim.main.map(id=>
        `<option ${id==='J015'?'selected':''}>${id}</option>`).join('')}</select></label>
      <label>Round mark<select data-centre-mark></select></label>
    </div>
    <div data-centre-result></div>
    <details class="centres-compare"><summary>Compare my own CSV</summary>
      <p>Use a file saved in <a href="read-centres.html" target="_blank" rel="noopener">the separate exercise</a>. It stays here until you leave this step. No upload.</p>
      <input type="file" accept=".csv,text/csv" aria-label="Your reading file" data-centre-file>
      <p role="status" data-centre-feedback></p>
    </details>
    <details><summary>How much does the result change?</summary>
      <p>How often did adding the edge require a larger error allowance on a flat sheet?</p>
      <div data-centre-runs></div>
      <p>All three use the same photographs and edge pixels. The middle of the crop still carries information because we chose the crop around a known mark.</p>
      <p><a href="#/study/centres">Read the comparison</a> · <a href="#/reproduce/centres">Run the test</a></p>
    </details>
  </div>`
}

function bindCentres() {
  page.classList.add('rim-page','centres-page')
  const {tiles, windows, ovals, pairs} = D.centres
  const photo = $('[data-centre-view]'), mark = $('[data-centre-mark]'), file = $('[data-centre-file]')
  const feedback = $('[data-centre-feedback]')
  const viewNames = ['Earlier','Ellipse','Crop middle']
  const scores = pairs.map(rows => rows.filter(p=>Number(p.extra_px)>0).length)
  $('[data-centre-runs]').innerHTML = `<table><thead><tr><th scope="col">Start → test</th>${
    viewNames.map(s=>`<th scope="col">${s}</th>`).join('')}</tr></thead><tbody>
    ${pairs[0].map(({start,held},i)=>`<tr><th scope="row">${start} → ${held}</th>${
      pairs.map(rows=>`<td>${Number(rows[i].extra_px).toFixed(1)}</td>`).join('')}</tr>`).join('')}
    </tbody><tfoot><tr><th>Increases</th>${scores.map(n=>`<td>${n}/6</td>`).join('')}</tr></tfoot></table>
    <p>Extra allowance in pixels, along either axis in the test photograph. Zero means that both fits pass at the same tenth of a pixel.</p>`
  const frame = () => D.rim.frames[photo.value]
  const choices = () => windows.map((w,i)=>({...w,i})).filter(w=>w.view===photo.value && w.mark===mark.value)
  const buttons = [['before','Earlier'],['oval','Ellipse'],['middle','Crop middle'],['mine','My reading']]
  const enabled = new Set(['before','oval'])
  let own = null, wide = false, hide = false
  viewer.innerHTML = `<div class="field-head layer-bar rim-bar">
    <div role="group" aria-label="Which readings to show">
    ${buttons.map(([key,title])=>`<button data-centre-layer="${key}"${key==='mine'?' hidden':''}>${title}</button>`).join('')}
    </div>
    <div role="group" aria-label="Image and lines">
      <button data-centre-wide>Context</button><button data-centre-hide>Hide lines</button>
    </div></div>
    <div data-rim-plot></div>
    <div class="rim-credit"><div data-centre-key></div><div data-rim-source></div></div>`
  const plot = $('[data-rim-plot]',viewer)
  const stateName = {read:'Read',uncertain:'Unsure',skip:'Skipped',empty:'Unread'}
  const point = (w,layer) => {
    const mid = (Number(w.side)-1)/2, oval = ovals[w.i]
    if (layer==='before') return frame().marks[mark.value]
    const q = layer==='middle' ? {x:mid,y:mid} : layer==='oval' ? oval : own?.[w.i]
    if (q?.x==null) return null
    return [+w.left + Number(q.x), +w.top + Number(q.y)]
  }
  const gap = (a,b) => a && b ? Math.hypot(a[0]-b[0],a[1]-b[1]).toFixed(2) : '—'
  const yellow='#ffdf48', blue='#53ffec', rose='#ffbcea', white='#ffffff'
  const colours = {before:blue,oval:yellow,middle:white,mine:rose}
  function crop(w,full) {
    const f = frame()
    const [width,height] = full ? f.size : [+w.side,+w.side]
    const image = full ? f.src : 'data:image/png;base64,' + tiles[w.i].png
    const left = full ? 0 : +w.left, top = full ? 0 : +w.top
    const layers = []
    if (!hide && full) {
      for(const [name,[u,v]] of Object.entries(f.marks)){
        if(name===mark.value)continue
        layers.push(`<circle cx="${u}" cy="${v}" r="4" stroke="#142336" stroke-width="1.4" fill="white"/>`)
      }
      for(const r of choices()) layers.push(`<rect x="${r.left-.5}" y="${r.top-.5}" width="${r.side}" height="${r.side}" stroke="white" stroke-width="1.5" fill="none" stroke-dasharray="${r.repeat==='1'?'5 4':'none'}"/>`)
    }
    for (const [key] of buttons) {
      if(hide||!enabled.has(key))continue
      const v = point(w,key)
      if(!v)continue
      const [x,y] = v, e = ovals[w.i], d=full?8:2.4
      const trace = key==='oval' ? `<ellipse cx="${x}" cy="${y}" rx="${e.radius_a}" ry="${e.radius_b}" transform="rotate(${e.angle} ${x} ${y})"/><circle cx="${x}" cy="${y}" r="${d*.36}"/>`
        : key==='before' ? `<path d="M${x-d},${y}h${2*d}M${x},${y-d}v${2*d}"/>`
        : key==='middle' ? `<rect x="${x-d}" y="${y-d}" width="${2*d}" height="${2*d}"/>`
        : `<path d="M${x-d},${y-d}l${2*d},${2*d}M${x-d},${y+d}l${2*d},${-2*d}"/>`
      for (const [c,s] of [['#101f2b',.50],[colours[key],.26]]) layers.push(`<g data-point="${key}" stroke="${c}" stroke-width="${s*d}" stroke-linecap="round" fill="none">${trace}</g>`)
    }
    const label = (w.repeat==='0'?'First':'Repeat')+' · '+w.tile
    return `<div class="rim-image"><svg role="img" aria-label="${photo.value} ${mark.value} ${label}" viewBox="${left-.5} ${top-.5} ${width} ${height}">
      <image x="${left-.5}" y="${top-.5}" width="${width}" height="${height}" href="${image}"/>${layers.join('')}</svg>
      <div>${full ? photo.value+' · '+mark.value+' · first reading' : label}${own?' · '+stateName[own[w.i].state]:''}</div></div>`
  }
  function draw(){
    const [a,b] = choices()
    plot.classList.toggle('paired',!!b&&!wide)
    plot.innerHTML = crop(a,wide)+(b&&!wide?crop(b,false):'')
    for (const el of $$('[data-centre-layer]',viewer)){
      const k = el.dataset.centreLayer
      el.hidden = k==='mine'&&!own
      el.setAttribute('aria-pressed',!hide&&enabled.has(k))
    }
    $('[data-centre-hide]').textContent = hide?'Show lines':'Hide lines'
    $('[data-centre-wide]').textContent = wide?'Show crops':'Context'
    const key = ['Cyan + earlier','Gold ellipse','White □ middle','Pink × yours']
    $('[data-centre-key]').textContent = hide?'Photograph only':key.filter((v,i)=>enabled.has(buttons[i][0])).join(' · ')||'No readings selected'
    $('[data-rim-source]').innerHTML = `<a target="_blank" rel="noopener" href="${esc(frame().source)}">${photo.value} · Jeroen Akkermans</a> · <a target="_blank" rel="noopener" href="https://creativecommons.org/licenses/by-nc-sa/2.0/">CC BY-NC-SA 2.0</a> · crops and overlays`
    const table = buttons.slice(1,own?4:3).map(([id,name])=>`<tr><th scope="row">${name}</th><td>${gap(point(a,id),point(a,'before'))}</td>${b?`<td>${gap(point(a,id),point(b,id))}</td>`:''}</tr>`).join('')
    const shift = b?Number(gap(point(a,'oval'),point(b,'oval'))):0
    const repeat = !b?'This mark appears once in the exercise.':shift===0?'The ellipse returned to the same place in this photograph.':
      `Moving the crop changed the fitted centre by <strong>${shift.toFixed(2)} pixels</strong>. Both crops show the same mark.`
    $('[data-centre-result]').innerHTML = `<p>${repeat}</p>
      <table><thead><tr><th scope="col">Reading</th><th scope="col">First vs earlier</th>${b?'<th scope="col">First vs repeat</th>':''}</tr></thead><tbody>${table}</tbody></table>
      <p>Distances in original pixels. We do not know the true centre.</p>`
  }
  function populate(initial) {
    const keep = initial || mark.value
    mark.innerHTML = Object.keys(frame().marks).map(k=>{
      const twice = windows.some(w=>w.view===photo.value&&w.mark===k&&w.repeat==='1')
      return `<option value="${k}" ${k===keep?'selected':''}>${k}${twice?' · repeated':''}</option>`
    }).join('')
    draw()
  }
  photo.onchange = () => populate()
  mark.onchange = draw
  $('[data-centre-wide]').onclick = () => {wide=!wide;draw()}
  $('[data-centre-hide]').onclick = () => {hide=!hide;draw()}
  for(const el of $$('[data-centre-layer]',viewer)) el.onclick = () => {
    const k = el.dataset.centreLayer
    if(hide) enabled.clear()
    hide=false
    if(enabled.has(k))enabled.delete(k)
    else enabled.add(k)
    draw()
  }
  let change=0
  file.onchange=async()=>{
    const source=file.files[0], version=++change
    file.value=''
    if(!source)return
    try{
      if(source.size>65536)throw Error('Choose a small CSV from the exercise.')
      const rows = parseCentreCSV(await source.text(),tiles)
      if(version!==change)return
      const summary = readingDisplacements(D.centres,rows)
      const describe = list => {
        if(!list.length)return 'no measurements'
        const data = [...list].sort((a,b)=>a-b), i=(data.length-1)/2
        const median = (data[Math.floor(i)]+data[Math.ceil(i)])/2
        return 'median '+median.toFixed(2)+' px, largest '+data.at(-1).toFixed(2)+' px'
      }
      own=rows
      hide=false
      enabled.add('mine')
      const uncertain = rows.filter(row=>row.state==='uncertain').length
      feedback.textContent = `${summary.changes.length}/39 first readings against the earlier centres, ${describe(summary.changes)}. ${summary.repeats.length}/9 repeats, ${describe(summary.repeats)}. Includes ${uncertain} unsure readings across all crops. The table of flat fits still shows the archived runs.`
      draw()
    }catch(error){feedback.textContent=error.message+(own?' The previous file is still shown.':'')}
  }
  populate('l1')
}
