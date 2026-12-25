// This smooth surface is used only in the clearance chapter. Keep the measured
// horizontal positions of the gouges and move each onto the fitted cap.
function roofAt(roof, x, y) {
  const [a, b, c, d, e] = roof.shape
  return [x, y, a + b * (x - 2.5) + c * (x - 2.5) ** 2 - d * y * y * (1 + e * y * y)]
}

// The shared 3D view. Coordinates are metres: aft of the nose, starboard, up.
// Stage(host, data) returns {set(state), state, onpick}. Chapters and the openings
// page only ever describe a state; both renderers use the very same scene.
function Stage(host, D) {
  const canvas = host.querySelector('canvas.gl'), over = host.querySelector('canvas.marks')
  const controls = host.querySelector('#controls')
  const g2 = over.getContext('2d')
  const {cos, sin, min, max, hypot, PI} = Math
  const add = (a, b, t = 1) => [a[0] + t * b[0], a[1] + t * b[1], a[2] + t * b[2]]
  const sub = (a, b) => add(a, b, -1)
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
  const unit = a => { const l = hypot(...a) || 1; return a.map(v => v / l) }
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
  const rgb = (h, a = 1) => [(h >> 16) / 255, (h >> 8 & 255) / 255, (h & 255) / 255, a]
  const css = (c, a = c[3]) => `rgba(${c.slice(0, 3).map(v => Math.round(v * 255))},${a})`
  const COLOR = {mark: rgb(0xffb347), other: rgb(0x9fb2bd), select: rgb(0xffffff), axis: rgb(0xffb347), point: rgb(0x6fc3ff), panel: 'July panel'}
  const FOV = 30 * PI / 180
  const api = {state: null, onpick: null, ok: !!g2}
  if (!g2) return api

  // Only the surface renderer changes if a graphics context fails. Keep the
  // existing measurements, camera, input handlers and selection in place.
  const images = {}
  const loading = []
  let render
  function useCanvas() {
    if (api.renderer === 'canvas') return
    const surface = document.createElement('canvas')
    surface.className = 'software'
    canvas.replaceWith(surface)
    render = canvasStage(surface, D, images)
    host.dataset.renderer = api.renderer = 'canvas'
  }
  try { render = webGLStage(canvas, D, images, rgb) }
  catch (error) { console.warn('WebGL setup failed. Using Canvas.', error) }
  if (!render) useCanvas()
  else {
    host.dataset.renderer = api.renderer = 'webgl'
    canvas.addEventListener('webglcontextlost', e => {
      e.preventDefault()
      useCanvas()
      request()
    })
  }
  for (const [k, t] of Object.entries(D.textures)) {
    const im = new Image()
    loading.push(new Promise(resolve => {
      im.onload = () => { images[k] = im; request(); resolve() }
      im.onerror = () => resolve(k)
    }))
    im.src = t.src
  }
  api.ready = Promise.all(loading).then(results => results.filter(Boolean))

  // ---------- geometry
  let pose = D.poses.measured.map(r => [...r])
  const place = x => pose.map(r => r[0] * x[0] + r[1] * x[1] + r[2] * x[2] + r[3])
  const turn = x => unit(pose.map(r => r[0] * x[0] + r[1] * x[1] + r[2] * x[2]))
  const parts = Object.entries(D.mesh).map(([name, m]) => ({name, m, n: m.faces.length * 3}))
  function placePart(p) {
    p.points = p.name === COLOR.panel ? p.m.vertices.map(q => [...place(q), q[3], q[4]]) : p.m.vertices
  }
  parts.forEach(placePart)
  // A separate detail texture on the corrected surface, never a second layer of skin.
  const patch = {name: 'Roof', m: D.roof.patch, n: D.roof.patch.faces.length * 3}
  placePart(patch)
  // R03 has two camera textures on the same small patch. For the sensitivity
  // test apply the same rotation to the texture, the reading and its centre.
  const red = D.red, turnRed = v => red.ring.turn.map(row => dot(row, v))
  const rotateRed = v => add(red.x, turnRed(sub(v, red.x)))
  const redParts = {}
  for (const [key, m] of Object.entries(red.views)) for (const pose of ['field', 'ring']) {
    const part = pose === 'field' ? m : {...m, vertices: m.vertices.map(v => [...rotateRed(v), v[3], v[4]])}
    const patch = {name: 'Red paint', m: part, n: m.faces.length * 3}
    placePart(patch)
    redParts[key + pose] = patch
  }
  const redPatch = s => redParts[s.redPhoto + s.redPose]
  const redOverview = {name: 'Red paint', m: red.overview, n: red.overview.faces.length * 3}
  placePart(redOverview)
  // The overview uses the same triangles and source pixels for both poses.
  // The tilt-only control has a local plane, with no whole-sheet estimate.
  const bend = red.bend, bendParts = {}
  for (const [name, m] of Object.entries(bend.models)) {
    function prepare(key, mesh) {
      const part = {name:'Red strip', m:mesh, n:mesh.faces.length*3}
      placePart(part)
      bendParts[key] = part
    }
    const local = red.views.N087
    const rotate = p => add(m.x, m.turn.map(r => dot(r, sub(p, red.x))))
    prepare(name, {...local, vertices:local.vertices.map(v => [...rotate(v),v[3],v[4]])})
    if (m.vertices) prepare(name+'Sheet', {vertices:m.vertices, faces:bend.faces, view:'nose-curve'})
  }
  const detail = s => s?.view === 'red' || s?.view === 'bend'
  const gouges = Object.values(D.roof.marks)
  const centre = [0, 1, 2].map(i => gouges.reduce((t, q) => t + q.x[i], 0) / gouges.length)
  const isPanel = s => D.sites[s].region === 'Panel'
  const at = s => isPanel(s) ? place(D.sites[s].x) : D.sites[s].x
  const sites = Object.keys(D.sites).filter(s => D.sites[s].x)
  function outward(s) {
    const n = D.sites[s].n
    if (!n) return unit(sub(at(s), [4, 0, 0]))
    const w = isPanel(s) ? turn(n) : unit(n)
    return dot(w, sub(at(s), [4, 0, 0])) < 0 ? w.map(v => -v) : w
  }
  const axesOf = s => (D.sites[s].axes || []).map(a => isPanel(s) ? turn(a) : unit(a))

  // ---------- camera
  const normalLens = 1 / Math.tan(FOV / 2)
  const cam = {target: [31, 0, 0], dist: 120, yaw: .9, pitch: .25, lens: normalLens}
  let goal = null, matrix, eye, near, w, h, ratio = 1
  const eyeDir = c => [-cos(c.pitch) * cos(c.yaw), -cos(c.pitch) * sin(c.yaw), sin(c.pitch)]
  function around(points, pad = 1.08) {
    const lo = [0, 1, 2].map(i => min(...points.map(p => p[i]))), hi = [0, 1, 2].map(i => max(...points.map(p => p[i])))
    const target = lo.map((v, i) => (v + hi[i]) / 2), r = max(.35, hypot(...sub(hi, lo)) / 2)
    return {target, dist: r / sin(FOV / 2) * pad}
  }
  function preset(s) {
    let c
    const cockpit = parts.flatMap(p => p.m.vertices.filter((_, i) => i % 9 === 0).map(v => p.name === COLOR.panel ? place(v) : v.slice(0, 3))).concat(s.near ? [D.near.first, D.near.refit] : [])
    if (s.view === 'aircraft') c = around([[0, -24, -4], [63, 24, 10]], .64)
    else if (s.clearance) c = {target: [1.87, -.33, 1.08], dist: 7.35}
    else if (s.view === 'panel') c = around(parts.at(-1).m.vertices.filter((_, i) => i % 9 === 0).map(place), .98)
    else if (s.view === 'gouges') c = {target: patch.m.vertices[Math.floor(patch.m.vertices.length / 2)].slice(0, 3), dist: .91}
    else if (s.view === 'red') c = {target: red.x, dist: .087}
    else if (s.view === 'bend') {
      const m = bend.models[s.bend]
      c = s.sheet ? (s.bend === 'field' ? {target:m.centre, dist:.5} :
        {target:bend.surface[6][4], dist:.66}) : {target:m.x, dist:.089}
    }
    else if (s.view === 'cockpit' && s.red) c = {target: [1.27, -.68, .23], dist: 3.6}
    else if (s.view === 'site') c = {target: at(s.select), dist: 5.2 * (s.zoom || 1)}
    else if (s.view === 'fit') { const p = fit(s)?.p; c = around(p ? [...cockpit, p] : cockpit, p && hypot(...sub(p, [2, 0, 0])) > 15 ? .95 : 1.02) }
    else c = around(cockpit, .86)
    // Deep links can choose a camera before the first animation frame.
    const height = host.clientHeight, width = host.clientWidth
    c.dist *= max(1, 1.25 * height / max(1, width))
    c.yaw = s.yaw * PI / 180
    c.pitch = s.pitch * PI / 180
    c.lens = normalLens
    if (s.view === 'mapped' && width && height) {
      // A long lens keeps the cockpit large while looking along the fitted
      // lines. Change only the camera, never the measured 3D coordinates.
      c.target = [1.85, .2, .71]
      c.dist = 44
      const f = eyeDir(c).map(v => -v), right = unit(cross(f, [0, 0, 1])), up = cross(right, f)
      const halfW = max(width * .3, width * .45 - 7)
      const halfH = max(height * .22, min(height * .41, height / 2 - 52))
      const points = [...cockpit, ...sites.map(at), fit(s).p]
      // Focal length in units of half the viewport height. Leave room for
      // the dot, scale and controls even in a narrow, split-screen preview.
      c.lens = Infinity
      for (const p of points) {
        const v = sub(p, c.target)
        const extent = max(Math.abs(dot(v, right)) / halfW, Math.abs(dot(v, up)) / halfH)
        c.lens = min(c.lens, 2 * (c.dist + dot(v, f)) / (height * extent))
      }
    }
    if (s.view === 'fit' && height && width) {
      // Leave the caption and zoom controls clear even for the most remote
      // trial. Solve the perspective bounds in camera space, without moving
      // any of the sites or the fitted point.
      const f = eyeDir(c).map(v => -v), right = unit(cross(f, [0, 0, 1])), up = cross(right, f)
      const focal = height / (2 * Math.tan(FOV / 2))
      const safeY = max(height * .15, height / 2 - 62)
      const safeX = max(width * .15, width / 2 - 18)
      const points = sites.filter(visible).map(at)
      if (fit(s)?.p) points.push(fit(s).p)
      for (const p of points) {
        const v = sub(p, c.target)
        const angle = max(Math.abs(dot(v, up)) / safeY, Math.abs(dot(v, right)) / safeX)
        c.dist = max(c.dist, focal * angle - dot(v, f))
      }
    }
    return c
  }
  function project() {
    const f = unit(eyeDir(cam).map(v => -v))
    eye = add(cam.target, f, -cam.dist)
    const r = unit(cross(f, [0, 0, 1])), u = cross(r, f)
    const n = max(detail(api.state) ? .001 : .05, cam.dist * .04), z = cam.dist + 160, t = cam.lens, a = w / h
    near = n
    const V = [r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, -dot(r, eye), -dot(u, eye), dot(f, eye), 1]
    const P = [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (z + n) / (n - z), -1, 0, 0, 2 * z * n / (n - z), 0]
    matrix = new Float32Array(16)
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) matrix[4 * i + j] += V[4 * i + k] * P[4 * k + j]
  }
  function screen(p) {
    const m = matrix, q = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]
    if (q < .02) return null
    return [((m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / q + 1) * w / 2, (1 - (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / q) * h / 2]
  }

  // ---------- state
  const defaults = {view: 'aircraft', yaw: 50, pitch: 14, shell: 1, parts: false, marks: 'none', axes: false, fan: false, rays: false, fits: false, near: false, focus: null, select: null, pose: 'measured', trial: 'All', model: 'point'}
  const show = {shell: 1, parts: 0}
  const fit = (s = api.state) => D.results[s.pose]?.[s.trial]?.[s.model]
  const still = matchMedia('(prefers-reduced-motion: reduce)')
  let from = null, started = 0, frame = 0
  api.set = (next, {merge = false, keepCamera = false} = {}) => {
    if (!keepCamera) { hover = null; over.style.cursor = 'grab' }
    const s = api.state = {...defaults, ...(merge ? api.state : {}), ...next}
    const poseFrom = pose.map(r => [...r]), poseTo = D.poses[s.pose]
    pose = poseTo.map(r => [...r])
    goal = keepCamera ? {...cam} : preset(s)
    pose = poseFrom
    from = {cam: {...cam, target: [...cam.target]}, pose: poseFrom, shell: show.shell, parts: show.parts, moved: poseFrom.some((r, i) => r.some((v, j) => v !== poseTo[i][j]))}
    let turnBy = goal.yaw - from.cam.yaw
    turnBy = ((turnBy + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI
    goal.yaw = from.cam.yaw + turnBy
    started = still.matches || !api.shown ? -1 : performance.now()
    api.shown = true
    request()
  }
  function step(now) {
    if (!from) return
    const t = started < 0 ? 1 : min(1, (now - started) / 1100), e = t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2
    const mix = (a, b) => a + (b - a) * e, s = api.state
    if (goal) {
      cam.target = from.cam.target.map((v, i) => mix(v, goal.target[i]))
      cam.dist = Math.exp(mix(Math.log(from.cam.dist), Math.log(goal.dist)))
      cam.lens = Math.exp(mix(Math.log(from.cam.lens), Math.log(goal.lens)))
      cam.yaw = mix(from.cam.yaw, goal.yaw); cam.pitch = mix(from.cam.pitch, goal.pitch)
    }
    show.shell = mix(from.shell, s.shell); show.parts = mix(from.parts, s.parts ? 1 : 0)
    if (from.moved) { pose = from.pose.map((r, i) => r.map((v, j) => mix(v, D.poses[s.pose][i][j]))); placePart(parts.find(p => p.name === COLOR.panel)) }
    if (t < 1) request(); else from = null
  }

  // ---------- drawing
  const visible = s => {
    const m = api.state.marks
    if (m === 'none') return false
    if (s === api.state.select || m === 'all') return true
    if (m === 'measured') return !!D.sites[s].axes
    if (m === 'shape') return !!D.scores[s]
    return m === 'panel' && isPanel(s) && !!D.sites[s].axes
  }
  let hits = []
  function draw(now) {
    frame = 0
    ratio = min(2, devicePixelRatio || 1); w = host.clientWidth; h = host.clientHeight
    if (!api.state || !w || !h) return
    for (const c of (api.renderer === 'webgl' ? [canvas, over] : [over])) if (c.width !== Math.round(w * ratio) || c.height !== Math.round(h * ratio)) { c.width = Math.round(w * ratio); c.height = Math.round(h * ratio) }
    step(now); project()
    const s = api.state
    const visibleParts = s.view === 'gouges' ? [patch] : s.view === 'red' ? [redPatch(s)] :
      s.view === 'bend' ? [bendParts[s.bend + (s.sheet ? 'Sheet' : '')]] :
      s.view === 'cockpit' && s.red ? [...parts, redOverview] : parts

    const marks = sites.filter(visible), used = new Set(D.scenarios[s.trial]), f = fit(), lines = [], tri = []
    if (s.view === 'bend' && s.sheet && !s.bare) {
      const mesh = bend.models[s.bend].vertices
      const line = (a,b,alpha,w) => lines.push([a.slice(0,3),b.slice(0,3),rgb(0xa0e3f2,alpha),w])
      if (s.bend === 'fitted') {
        for (const [i,row] of bend.surface.entries()) for (const [j,p] of row.entries()) {
          if (j) line(row[j-1],p,i === 0 || i === 12 ? .86 : .34,1)
          if (i) line(bend.surface[i-1][j],p,j ? .34 : 1,j ? 1 : 2)
        }
      } else {
        bend.edge.slice(1).forEach((p,i) => line(bend.edge[i],p,1,2))
      }
      for (const face of bend.faces) face.forEach((a,i) => line(mesh[a],mesh[face[(i+1)%3]],.35,1))
    }
    if (s.clearance) {
      // Wire grid restricted to the tested roof region, in 10 cm steps.
      const vertex = (i, j) => roofAt(D.roof, 1.8 + i / 10, j / 10)
      for (let i = 0; i <= 9; i++) for (let j = -6; j <= 6; j++) {
        const v = vertex(i, j)
        if (i) lines.push([v, vertex(i - 1, j), rgb(0x87dce7, j ? .5 : .95), j ? 1 : 2])
        if (j > -6) lines.push([v, vertex(i, j - 1), rgb(0x87dce7, .5), 1])
      }
    }
    if (s.axes) for (const k of marks) for (const a of axesOf(k)) {
      const p = add(at(k), outward(k), .012), on = k === s.select
      lines.push([add(p, a, -1.6), add(p, a, 1.6), on ? COLOR.select : [...COLOR.axis.slice(0, 3), .5], on ? 1.6 : 1])
    }
    // Draw the hovered line last so it remains legible within the bundle.
    const closeUp = s.view === 'mapped'
    const highlighted = closeUp && s.rays && D.sites[hover]?.axes ? hover : null
    const ordered = highlighted ? [...marks.filter(k => k !== highlighted), highlighted] : marks
    if (s.rays && f) for (const k of ordered) if (D.sites[k].axes) {
      const on = k === s.select || k === highlighted
      const alpha = highlighted ? .26 : closeUp ? .76 : .55
      const c = on ? COLOR.select : used.has(k) ? [...COLOR.point.slice(0, 3), alpha] : [1, .45, .38, .6]
      if (f.p) lines.push([at(k), f.p, c, on ? 1.8 : closeUp && w > 500 ? 1.4 : 1.1])
      else { let d = f.dir; if (dot(d, outward(k)) < 0) d = d.map(v => -v); lines.push([at(k), add(at(k), d, 3), c, on ? 1.8 : 1.1]) }
    }
    if (s.fan && s.select && D.sites[s.select]?.axes) {
      const p = at(s.select), n = outward(s.select), R = .95
      for (const a of axesOf(s.select)) {
        const edge = t => add(add(p, n, R * cos(t)), a, R * sin(t)), N = 28, T = 80 * PI / 180
        for (let i = 0; i < N; i++) for (const [q, o] of [[p, .5], [edge(-T + 2 * T * i / N), .1], [edge(-T + 2 * T * (i + 1) / N), .1]]) tri.push(...q, ...COLOR.axis.slice(0, 3), o)
        lines.push([add(p, a, -.16), add(p, a, .16), COLOR.select, 2])
        for (let i = -3; i <= 3; i++) lines.push([p, edge(i * T / 3), [...COLOR.axis.slice(0, 3), .55], 1])
      }
    }
    const middle = name => { const p = parts.find(p => p.name === name), v = p.m.vertices.map(q => name === COLOR.panel ? place(q) : q); return [0, 1, 2].map(i => v.reduce((a, q) => a + q[i], 0) / v.length) }
    if (s.near) for (const name of ['Nose-ring strip', COLOR.panel]) lines.push([middle(name), D.near.first, [...COLOR.point.slice(0, 3), .8], 1.4])

    const scene = {s, matrix, eye, w, h, ratio, near, visibleParts, show, tri, lines}
    if (api.renderer === 'webgl') {
      try { render(scene) }
      catch (error) {
        console.warn('WebGL drawing failed. Using Canvas.', error)
        useCanvas()
        render(scene)
      }
    } else render(scene)

    // Labels and markers sit on a 2D layer so they stay crisp.
    g2.setTransform(ratio, 0, 0, ratio, 0, 0); g2.clearRect(0, 0, w, h)
    g2.font = '13px Lato, system-ui, sans-serif'; g2.textBaseline = 'middle'
    const taken = []
    if ((s.view === 'gouges' && s.gouges) || (detail(s) && !s.bare)) {
      // Draw through the centre of each reading. The prediction extends
      // past both ends so that a small difference in angle stays visible.
      const stroke = (p, axis, length, color, width) => {
        const a = screen(add(p, axis, -length / 2)), b = screen(add(p, axis, length / 2))
        if (!a || !b) return
        g2.beginPath(); g2.moveTo(...a); g2.lineTo(...b)
        g2.lineWidth = width + 2.5; g2.strokeStyle = '#101923ce'; g2.stroke()
        g2.lineWidth = width; g2.strokeStyle = color; g2.stroke()
      }
      if (s.view === 'bend') {
        const m = bend.models[s.bend], len = s.sheet ? .036 : .007
        const offset = sub(red.outlines[35].N087.x,red.x)
        const pos = s.sheet ? m.x : add(m.x,m.turn.map(r => dot(r,offset)))
        stroke(pos, m[s.prediction], len * 1.8, '#75ddff', 2.5)
        stroke(pos, m.axis, len, '#ffb347', 3)
      } else if (s.view === 'red') {
        const m = red.outlines[s.redCut ?? 35][s.redPhoto], tilted = s.redPose === 'ring'
        const pos = tilted ? rotateRed(m.x) : m.x
        stroke(pos, (tilted ? red.ring : red)[s.red], m.length * 1.7, '#75ddff', 2.5)
        stroke(pos, tilted ? turnRed(m.axis) : m.axis, m.length, '#ffb347', 3)
      } else {
        for (const mark of gouges) stroke(mark.x, mark[s.gouges], mark.length * 1.55, '#75ddff', 2)
        for (const mark of gouges) stroke(mark.x, mark.axis, mark.length, '#ffb347', 3)
      }
    }
    const label = (text, x, y, color = '#fff') => {
      const l = g2.measureText(text).width + 14
      let bx = min(w - l - 6, max(6, x + 12)), by = min(h - 30, max(8, y - 28))
      if (s.view === 'fit' && by < 51 && y + 38 < h - 45) by = y + 12
      if (s.view === 'mapped' && by < controls.offsetTop + controls.offsetHeight + 4 && bx + l > controls.offsetLeft - 6) {
        const left = controls.offsetLeft - l - 6
        if (left >= 6) bx = left
        else by = max(y + 12, controls.offsetTop + controls.offsetHeight + 5)
      }
      while (taken.some(b => bx < b[0] + b[2] && bx + l > b[0] && by < b[1] + 24 && by + 24 > b[1]) && by < h - 34) by += 26
      taken.push([bx, by, l])
      g2.fillStyle = 'rgba(12,16,19,.86)'; g2.beginPath(); g2.roundRect(bx, by, l, 22, 4); g2.fill()
      g2.fillStyle = color; g2.fillText(text, bx + 7, by + 11.5)
    }
    const dotAt = (x, y, r, fill, ring, lw = 1.5) => { g2.beginPath(); g2.arc(x, y, r, 0, 2 * PI); if (fill) { g2.fillStyle = fill; g2.fill() } if (ring) { g2.strokeStyle = ring; g2.lineWidth = lw; g2.stroke() } }
    hits = []
    if (s.view === 'bend' && s.sheet && !s.bare) {
      const q = screen(bend.models[s.bend].x), rim = screen(s.bend === 'field' ? bend.edge.at(-1) : bend.surface.at(-1)[0])
      if (q) label('R03', ...q, '#ffd9a3')
      if (rim) label('Nose seam', ...rim, '#b6e8f0')
    }
    if (s.view === 'cockpit' && s.red) {
      const q = screen(red.x)
      if (q) { dotAt(...q, 12, '#ffb34740', '#ffb347', 2); label('R03 · red paint', ...q, '#ffd9a3') }
    }
    if (s.clearance) {
      const a = screen(D.near[s.clearance]), b = screen(roofAt(D.roof, ...D.roof.marks[s.gouge].x))
      if (a && b) {
        g2.save()
        g2.setLineDash([7, 5])
        g2.beginPath(); g2.moveTo(...a); g2.lineTo(...b)
        g2.lineWidth = 4; g2.strokeStyle = '#15191dbb'; g2.stroke()
        g2.lineWidth = 2; g2.strokeStyle = '#ffb347'; g2.stroke()
        g2.restore()
      }
      for (const m of gouges) {
        const p = screen(roofAt(D.roof, ...m.x))
        if (p) dotAt(...p, 2.7, '#ffb347', '#15191d', 1)
      }
      if (a) { dotAt(...a, 6, '#75ddff', '#15191d', 2); label(s.clearance === 'refit' ? 'Refitted point' : 'First point', ...a, '#aeeaff') }
      if (b) { dotAt(...b, 6, '#ffb347', '#15191d', 2); label('Gouge ' + s.gouge, ...b, '#ffd9a3') }
    }
    if (s.view === 'cockpit' && s.gouges) {
      const q = screen(centre)
      if (q) { dotAt(...q, 19, '#ffb34740', '#ffb347', 2); label('Roof gouges', ...q, '#ffd9a3') }
    }
    for (const k of marks) {
      const p = at(k), q = screen(p)
      if (!q) continue
      const away = dot(outward(k), sub(eye, p)) < 0, on = k === s.select
      g2.globalAlpha = away && !on ? .3 : 1
      const measured = !!D.sites[k].axes
      if (on || k === highlighted) dotAt(...q, 9, null, '#fff', 2)
      dotAt(...q, measured ? 4.5 : 3.5, measured ? css(COLOR.mark, 1) : 'rgba(21,25,29,.9)', measured ? '#15191d' : css(COLOR.other, 1))
      g2.globalAlpha = 1
      hits.push([k, ...q])
    }
    if (s.fits && f?.p) {
      if (s.omitRings !== false && s.trial === 'All' && s.pose === 'measured' && s.model === 'point') for (const p of Object.values(D.omit)) { const q = screen(p); if (q) dotAt(...q, 2.5, null, css(COLOR.point, .8), 1) }
      const q = screen(f.p)
      if (q && q[0] >= 0 && q[0] <= w && q[1] >= 0 && q[1] <= h) {
        dotAt(...q, 13, css(COLOR.point, .22)); dotAt(...q, 6, css(COLOR.point, 1), '#15191d', 2)
        label(s.view === 'mapped' && w < 380 ? 'Fitted point' : 'Best-fitting point', ...q, '#bfe3ff')
      }
    }
    if (s.near) {
      const a = screen(D.near.refit), b = screen(D.near.first), c = screen(middle('Nose-ring strip')), d = screen(middle(COLOR.panel))
      if (a) dotAt(...a, 5, null, css(COLOR.point, 1), 2)
      if (b) { dotAt(...b, 13, css(COLOR.point, .22)); dotAt(...b, 6, css(COLOR.point, 1), '#15191d', 2); label('Nearby point, unconfirmed', ...b, '#bfe3ff') }
      if (c) label('Nose-ring strip', ...c)
      if (d) label('Roadside panel', ...d)
    }
    if (s.select && marks.includes(s.select)) { const q = screen(at(s.select)); if (q) label(D.names[s.select] || s.select, ...q) }
    if (hover && hover !== s.select) { const q = hits.find(x => x[0] === hover); if (q) label(D.names[hover] || hover, q[1], q[2]) }
    if (s.view === 'aircraft' && show.shell > .97) {
      const q = screen([1.8, -1.6, .6])
      if (q) { dotAt(...q, 22, null, css(COLOR.mark, 1), 1.5); label('Cockpit', q[0] + 12, q[1], '#ffd9a3') }
    }
    const metre = h / 2 * cam.lens / cam.dist, steps = [.0005, .001, .002, .005, .01, .02, .05, .1, .25, .5, 1, 2, 5, 10, 20], bar = steps.filter(v => v * metre < min(150, w * .3)).at(-1) || steps[0]
    g2.strokeStyle = g2.fillStyle = 'rgba(230,236,240,.75)'; g2.lineWidth = 1.5
    g2.beginPath(); g2.moveTo(18, h - 24); g2.lineTo(18, h - 18); g2.lineTo(18 + bar * metre, h - 18); g2.lineTo(18 + bar * metre, h - 24); g2.stroke()
    g2.fillText(bar < .01 ? bar * 1000 + ' mm' : bar < 1 ? bar * 100 + ' cm' : bar + ' m', 18, h - 34)
  }
  function request() { frame ||= requestAnimationFrame(draw) }
  api.redraw = request

  // ---------- input
  const held = new Map()
  let hover = null, travel = 0, pinch = 0
  const nearest = (x, y, r) => hits.map(([k, a, b]) => [hypot(a - x, b - y), k]).filter(v => v[0] < r).sort((a, b) => a[0] - b[0])[0]?.[1]
  const local = e => { const b = over.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top] }
  const release = () => { if (from) { goal = null } }
  over.addEventListener('pointerdown', e => { over.setPointerCapture(e.pointerId); held.set(e.pointerId, local(e)); travel = 0; pinch = 0 })
  over.addEventListener('pointermove', e => {
    const p = local(e), q = held.get(e.pointerId)
    if (!q) {
      const k = nearest(...p, 14) || null
      if (k !== hover) { hover = k; over.style.cursor = k ? 'pointer' : 'grab'; request() }
      return
    }
    held.set(e.pointerId, p); release()
    if (held.size === 2) {
      const [a, b] = [...held.values()], d = hypot(a[0] - b[0], a[1] - b[1])
      if (pinch) cam.dist = min(220, max(detail(api.state) ? .015 : .6, cam.dist * pinch / d))
      pinch = d; travel = 99
    } else {
      const dx = p[0] - q[0], dy = p[1] - q[1]
      travel += hypot(dx, dy)
      if (e.shiftKey || e.buttons === 4) {
        const f = eyeDir(cam).map(v => -v), r = unit(cross(f, [0, 0, 1])), u = cross(r, f), k = 2 * cam.dist / cam.lens / h
        cam.target = add(add(cam.target, r, -dx * k), u, dy * k)
      } else { cam.yaw -= dx * .006; cam.pitch = min(1.5, max(-1.5, cam.pitch + dy * .006)) }
    }
    request()
  })
  const up = e => { if (held.delete(e.pointerId) && travel < 6 && e.type === 'pointerup') { const k = nearest(...local(e), e.pointerType === 'touch' ? 24 : 16); if (k) api.onpick?.(k) } }
  over.addEventListener('pointerup', up); over.addEventListener('pointercancel', up)
  over.addEventListener('pointerleave', () => { if (hover) { hover = null; request() } })
  const zoom = k => { release(); cam.dist = min(220, max(detail(api.state) ? .015 : .6, cam.dist * k)); request() }
  over.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(max(-120, min(120, e.deltaY)) * .0016)) }, {passive: false})
  over.addEventListener('keydown', e => {
    const move = {ArrowLeft: [.12, 0], ArrowRight: [-.12, 0], ArrowUp: [0, .1], ArrowDown: [0, -.1]}[e.key]
    if (move) { release(); cam.yaw += move[0]; cam.pitch = min(1.5, max(-1.5, cam.pitch + move[1])); request(); e.preventDefault(); e.stopPropagation() }
    if (e.key === '+' || e.key === '=') zoom(.85)
    if (e.key === '-') zoom(1.18)
  })
  api.zoom = zoom
  api.reset = () => api.set(api.state)
  new ResizeObserver(() => {
    if (!api.state || !host.clientWidth || !host.clientHeight) return
    if (goal) {
      const c = preset(api.state)
      const camera = from ? goal : cam
      camera.dist = c.dist
      camera.lens = c.lens
    }
    request()
  }).observe(host)
  return api
}
