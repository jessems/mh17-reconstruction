// Software rasterizer for browsers that cannot start or retain WebGL. Use
// the same scene and camera as WebGL, including the panel's changing pose.
// Only the drawing resolution is capped. Measurements use the source data.
function canvasStage(canvas, D, images) {
  const ctx = canvas.getContext('2d', {alpha: false})
  const {floor, ceil, min, max, abs, sqrt} = Math
  const maps = new Map()
  let pixels, rgba, depth, width, height, matrix, near

  // Read the embedded photos lazily. Keep only photos in the current view.
  function texture(id) {
    if (maps.has(id)) return maps.get(id)
    const im = images[id]
    if (!im) return null
    const source = document.createElement('canvas')
    source.width = im.naturalWidth
    source.height = im.naturalHeight
    const c = source.getContext('2d', {willReadFrequently: true})
    c.drawImage(im, 0, 0)
    const data = c.getImageData(0, 0, source.width, source.height)
    maps.set(id, data)
    source.width = source.height = 0
    return data
  }

  // Store clip coordinates, then screen coordinates, 1/w, u/w and v/w.
  // Clip edges at the camera's near plane before dividing by w.
  function vertex(x, y, q, u, v) {
    const inv = q >= near ? 1/q : 0
    return [x, y, q, u, v, (1+x*inv)*width/2, (1-y*inv)*height/2, inv, u*inv, v*inv]
  }
  function project(p, u = 0, v = 0) {
    const x = p[0], y = p[1], z = p[2], m = matrix
    return vertex(m[0]*x + m[4]*y + m[8]*z + m[12], m[1]*x + m[5]*y + m[9]*z + m[13],
      m[3]*x + m[7]*y + m[11]*z + m[15], u, v)
  }
  function cut(a, b) {
    const t = (near-a[2])/(b[2]-a[2])
    const mix = i => a[i] + (b[i]-a[i])*t
    return vertex(mix(0), mix(1), near, mix(3), mix(4))
  }
  function triangle(a, b, c, paint) {
    if (a[7] && b[7] && c[7]) return fill(a, b, c, paint)
    if (!a[7] && !b[7] && !c[7]) return
    const poly = []
    let prev = c
    for (const p of [a, b, c]) {
      if (!!prev[7] !== !!p[7]) poly.push(cut(prev, p))
      if (p[7]) poly.push(p)
      prev = p
    }
    for (let i = 2; i < poly.length; i++) fill(poly[0], poly[i-1], poly[i], paint)
  }

  // Barycentric weights at pixel centres. The nearest surface has the
  // largest reciprocal depth. Interpolate photo coordinates in perspective.
  function fill(a, b, c, paint) {
    const ax = a[5], ay = a[6], bx = b[5], by = b[6], cx = c[5], cy = c[6]
    const x0 = max(0, ceil(min(ax,bx,cx)-.5)), x1 = min(width-1, floor(max(ax,bx,cx)-.5))
    if (x0 > x1) return
    const y0 = max(0, ceil(min(ay,by,cy)-.5)), y1 = min(height-1, floor(max(ay,by,cy)-.5))
    if (y0 > y1) return
    const area = (by-cy)*(ax-cx) + (cx-bx)*(ay-cy)
    if (abs(area) < 1e-8) return
    const dx = (by-cy)/area, dy = (cx-bx)/area, ex = (cy-ay)/area, ey = (ax-cx)/area
    const {image, dim, write, alpha} = paint
    let r = paint.r, g = paint.g, blue = paint.b
    for (let y = y0; y <= y1; y++) {
      let l = (x0+.5-cx)*dx + (y+.5-cy)*dy
      let m = (x0+.5-cx)*ex + (y+.5-cy)*ey
      for (let x = x0, j = y*width+x; x <= x1; x++, j++, l+=dx, m+=ex) {
        const n = 1-l-m
        if (l < -1e-8 || m < -1e-8 || n < -1e-8) continue
        const z = a[7]*l + b[7]*m + c[7]*n
        if (z <= depth[j]) continue
        if (write) depth[j] = z
        if (image) {
          const u = min(image.width-1, max(0, floor((a[8]*l+b[8]*m+c[8]*n)/z)))
          const v = min(image.height-1, max(0, floor((a[9]*l+b[9]*m+c[9]*n)/z)))
          const k = (v*image.width+u)*4
          r = image.data[k]; g = image.data[k+1]; blue = image.data[k+2]
          if (dim) {
            const grey = (.3*r + .59*g + .11*blue)*.5 + 15.3
            r += dim*(grey-r); g += dim*(grey-g); blue += dim*(grey-blue)
          }
        }
        const k = 4*j
        rgba[k] += (r-rgba[k])*alpha
        rgba[k+1] += (g-rgba[k+1])*alpha
        rgba[k+2] += (blue-rgba[k+2])*alpha
      }
    }
  }

  // Shell faces share vertices. Reproject each distinct vertex once per frame.
  const indices = new Map(), vertices = []
  function index(p) {
    if (!indices.has(p)) { indices.set(p, vertices.length); vertices.push(p) }
    return indices.get(p)
  }
  const faces = Object.values(D.airframe).flatMap(group => group.map(([a,b,c,k,n]) =>
    [index(a),index(b),index(c),k,n]))
  indices.clear()
  function shell(eye, amount, solid) {
    if (amount < .01) return
    const pts = vertices.map(p => project(p))
    const paint = {write:solid}
    const t = min(1, max(0, (amount-.55)/.45)), opacity = t*t*(3-2*t)
    for (const [i,j,k,color,normal] of faces) {
      if (!pts[i][7] && !pts[j][7] && !pts[k][7]) continue
      const p = vertices[i], x = eye[0]-p[0], y = eye[1]-p[1], z = eye[2]-p[2]
      const d = min(1, abs(normal[0]*x+normal[1]*y+normal[2]*z)/max(1e-8,sqrt(x*x+y*y+z*z)))
      const lit = (.62+.38*d)*(.95-.09*amount)
      paint.r = (color>>16)*lit; paint.g = (color>>8&255)*lit; paint.b = (color&255)*lit
      paint.alpha = ((.035+.42*(1-d)**3)*(1-opacity)+opacity)*min(1,amount*2.4)
      triangle(pts[i],pts[j],pts[k],paint)
    }
  }

  function photo(p, alpha, dim) {
    const id = p.m.view, image = texture(id)
    const [x0,y0,sx,sy] = D.textures[id].crop
    const u = (image?.width || 1)/sx, v = (image?.height || 1)/sy
    const pts = p.points.map(q => project(q, (q[3]-x0)*u, (q[4]-y0)*v))
    const paint = {r:90,g:98,b:104,image,dim,alpha,write:true}
    for (const [a,b,c] of p.m.faces) triangle(pts[a],pts[b],pts[c],paint)
  }

  // Split each line wherever it passes behind a surface. Clip to the viewport
  // first so zooming through a segment cannot produce an unbounded loop.
  function line(a, b, color, size) {
    if (!a[7] && !b[7]) return
    if (!a[7]) a = cut(a,b)
    if (!b[7]) b = cut(b,a)
    const dx = b[5]-a[5], dy = b[6]-a[6]
    let lo = 0, hi = 1
    for (const [x, delta, end] of [[a[5],dx,width],[a[6],dy,height]]) {
      if (!delta) { if (x<0 || x>=end) return; continue }
      const u = -x/delta, v = (end-x)/delta
      lo = max(lo,min(u,v)); hi = min(hi,max(u,v))
    }
    if (hi <= lo) return
    const steps = max(1,ceil(max(abs(dx),abs(dy))*(hi-lo)))
    ctx.beginPath()
    let pen = false
    for (let i = 0; i <= steps; i++) {
      const t = lo + (hi-lo)*i/steps
      const x = a[5]+dx*t, y = a[6]+dy*t
      const z = a[7]+(b[7]-a[7])*t
      const j = min(height-1,max(0,floor(y)))*width + min(width-1,max(0,floor(x)))
      if (z < depth[j]*.99999) { pen = false; continue }
      if (!pen) ctx.moveTo(x,y)
      else ctx.lineTo(x,y)
      pen = true
    }
    ctx.strokeStyle = 'rgba('+color.slice(0,3).map(v=>Math.round(255*v)).join(',')+','+color[3]+')'
    ctx.lineWidth = size
    ctx.stroke()
  }

  return function render(scene) {
    const {s, eye, visibleParts, lines, tri, w, h, ratio, show} = scene
    matrix = scene.matrix
    near = scene.near
    const scale = min(ratio, sqrt(1200000/(w*h)))
    const W = max(1,Math.round(w*scale)), H = max(1,Math.round(h*scale))
    if (width !== W || height !== H) {
      canvas.width = width = W
      canvas.height = height = H
      pixels = ctx.createImageData(W,H)
      rgba = pixels.data
      depth = new Float32Array(W*H)
    }
    depth.fill(0)
    for (let j=0; j<rgba.length; j+=4) {
      rgba[j]=21; rgba[j+1]=25; rgba[j+2]=29; rgba[j+3]=255
    }
    const solid = show.shell > .97
    if (solid) shell(eye,show.shell,true)
    const parts = show.parts > .01 ? visibleParts.filter(p=>!s.clearance || p.name!=='Roof') : []
    for (const id of maps.keys()) if (!parts.some(p=>p.m.view===id)) maps.delete(id)
    for (const p of parts) photo(p,show.parts,s.focus && s.focus!==p.name ? .8 : 0)
    if (!solid) shell(eye,show.shell,false)
    for (let i=0; i<tri.length; i+=21) {
      const at = j => project(tri.slice(i+j,i+j+3))
      const paint = {r:tri[i+3]*255,g:tri[i+4]*255,b:tri[i+5]*255,alpha:(tri[i+6]+tri[i+13]+tri[i+20])/3}
      triangle(at(0),at(7),at(14),paint)
    }
    ctx.putImageData(pixels,0,0)
    for (const [a,b,color,size] of lines) line(project(a),project(b),color,size*scale)
  }
}
