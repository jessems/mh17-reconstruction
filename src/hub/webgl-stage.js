// WebGL backend. The scene, overlays and camera are shared with canvas-stage.js.
function webGLStage(canvas, D, images, rgb) {
  const gl = canvas.getContext('webgl', {antialias: true, alpha: false})
  if (!gl) return null
  // ---------- programs
  function program(vs, fs) {
    const p = gl.createProgram()
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const s = gl.createShader(type)
      gl.shaderSource(s, src); gl.compileShader(s)
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s))
      gl.attachShader(p, s)
    }
    gl.linkProgram(p)
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p))
    const out = {p, a: {}, u: {}}
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_ATTRIBUTES); i++) { const n = gl.getActiveAttrib(p, i).name; out.a[n] = gl.getAttribLocation(p, n) }
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; out.u[n] = gl.getUniformLocation(p, n) }
    return out
  }
  const shellProg = program(
    'attribute vec3 pos,nor;attribute vec4 col;uniform mat4 M;uniform vec3 eye;varying vec4 c;varying float rim,lit;void main(){gl_Position=M*vec4(pos,1.);vec3 v=normalize(eye-pos);float d=dot(nor,v);rim=1.-abs(d);vec3 n=d<0.?-nor:nor;lit=.62+.38*max(0.,dot(n,normalize(v+vec3(-.2,-.2,.9))));c=col;}',
    'precision mediump float;varying vec4 c;varying float rim,lit;uniform float solid;void main(){float ghost=.035+.42*rim*rim*rim;gl_FragColor=vec4(c.rgb*lit*mix(.95,.86,solid),mix(ghost,1.,smoothstep(.55,1.,solid))*min(1.,solid*2.4));}')
  const partProg = program(
    'attribute vec3 pos;attribute vec2 uv;uniform mat4 M;varying vec2 t;void main(){gl_Position=M*vec4(pos,1.);t=uv;}',
    'precision mediump float;varying vec2 t;uniform sampler2D img;uniform float dim,alpha;void main(){vec3 c=texture2D(img,t).rgb;float g=dot(c,vec3(.3,.59,.11));gl_FragColor=vec4(mix(c,vec3(g)*.5+.06,dim),alpha);}')
  const lineProg = program(
    'attribute vec3 a,b;attribute vec2 k;attribute vec4 col;attribute float wide;uniform mat4 M;uniform vec2 size;varying vec4 c;void main(){vec4 A=M*vec4(a,1.),B=M*vec4(b,1.);float n=.02;if(A.w<n)A=mix(A,B,(n-A.w)/(B.w-A.w));if(B.w<n)B=mix(B,A,(n-B.w)/(A.w-B.w));vec2 p=A.xy/A.w,q=B.xy/B.w,d=normalize((q-p)*size+vec2(1e-6,0.));vec4 P=k.x<.5?A:B;P.xy+=vec2(-d.y,d.x)*k.y*wide/size*P.w;gl_Position=P;c=col;}',
    'precision mediump float;varying vec4 c;void main(){gl_FragColor=c;}')
  const flatProg = program('attribute vec3 pos;attribute vec4 col;uniform mat4 M;varying vec4 c;void main(){gl_Position=M*vec4(pos,1.);c=col;}', 'precision mediump float;varying vec4 c;void main(){gl_FragColor=c;}')
  const buffer = (data, usage = gl.STATIC_DRAW) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, usage); return b }
  function bind(prog, b, layout, stride) {
    gl.bindBuffer(gl.ARRAY_BUFFER, b)
    for (let i = 0; i < 8; i++) gl.disableVertexAttribArray(i)
    let at = 0
    for (const [name, n] of layout) {
      if (prog.a[name] >= 0) { gl.enableVertexAttribArray(prog.a[name]); gl.vertexAttribPointer(prog.a[name], n, gl.FLOAT, false, stride * 4, at * 4) }
      at += n
    }
  }

  // ---------- geometry
  const shell = []
  for (const faces of Object.values(D.airframe)) for (const [a, b, c, k, n] of faces) for (const v of [a, b, c]) shell.push(...v, ...n, ...rgb(k))
  const shellBuf = buffer(new Float32Array(shell)), shellCount = shell.length / 10
  shell.length = 0
  const textures = {}
  function texture(k) {
    const im = images[k]
    if (textures[k] && textures[k].image === im) return textures[k].id
    const id = textures[k]?.id || gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, id)
    if (im) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im)
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([90, 98, 104, 255]))
    for (const p of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, p, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR)
    textures[k] = {id, image: im}
    return id
  }
  function uploadPart(p) {
    if (p.buffered === p.points) return
    p.buf ||= gl.createBuffer()
    const v = p.points
    const [ox, oy, sx, sy] = D.textures[p.m.view].crop, data = new Float32Array(p.n * 5)
    let i = 0
    for (const f of p.m.faces) for (const j of f) { const q = v[j]; data[i++] = q[0]; data[i++] = q[1]; data[i++] = q[2]; data[i++] = (q[3] - ox) / sx; data[i++] = (q[4] - oy) / sy }
    gl.bindBuffer(gl.ARRAY_BUFFER, p.buf); gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW)
    p.buffered = v
  }
  const lineBuf = gl.createBuffer(), flatBuf = gl.createBuffer()
  function drawLines(list, matrix, ratio) {
    if (!list.length) return
    const data = []
    for (const [a, b, c, wide] of list) for (const [t, k] of [[0, -1], [0, 1], [1, 1], [0, -1], [1, 1], [1, -1]]) data.push(...a, ...b, t, k, ...c, wide * ratio)
    gl.useProgram(lineProg.p); gl.bindBuffer(gl.ARRAY_BUFFER, lineBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.DYNAMIC_DRAW)
    bind(lineProg, lineBuf, [['a', 3], ['b', 3], ['k', 2], ['col', 4], ['wide', 1]], 13)
    gl.uniformMatrix4fv(lineProg.u.M, false, matrix); gl.uniform2f(lineProg.u.size, canvas.width, canvas.height)
    gl.drawArrays(gl.TRIANGLES, 0, data.length / 13)
  }
  return function render({s, matrix, ratio, eye, show, visibleParts, tri, lines}) {
    if (gl.isContextLost()) throw Error('Graphics context lost')
    gl.viewport(0, 0, canvas.width, canvas.height)
    gl.clearColor(.082, .098, .114, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
    gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA)
    const solid = show.shell > .97
    const drawShell = () => {
      if (show.shell < .01) return
      gl.useProgram(shellProg.p); bind(shellProg, shellBuf, [['pos', 3], ['nor', 3], ['col', 4]], 10)
      gl.uniformMatrix4fv(shellProg.u.M, false, matrix); gl.uniform3fv(shellProg.u.eye, eye); gl.uniform1f(shellProg.u.solid, show.shell)
      gl.depthMask(solid); gl.drawArrays(gl.TRIANGLES, 0, shellCount); gl.depthMask(true)
    }
    if (solid) drawShell()
    if (show.parts > .01) {
      gl.useProgram(partProg.p); gl.uniformMatrix4fv(partProg.u.M, false, matrix); gl.uniform1f(partProg.u.alpha, show.parts); gl.uniform1i(partProg.u.img, 0)
      gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 2)
      for (const p of visibleParts) {
        if (s.clearance && p.name === 'Roof') continue
        uploadPart(p)
        gl.bindTexture(gl.TEXTURE_2D, texture(p.m.view)); bind(partProg, p.buf, [['pos', 3], ['uv', 2]], 5)
        gl.uniform1f(partProg.u.dim, s.focus && s.focus !== p.name ? .8 : 0); gl.drawArrays(gl.TRIANGLES, 0, p.n)
      }
      gl.disable(gl.POLYGON_OFFSET_FILL)
    }
    if (!solid) drawShell()
    if (tri.length) {
      gl.useProgram(flatProg.p); gl.bindBuffer(gl.ARRAY_BUFFER, flatBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(tri), gl.DYNAMIC_DRAW)
      bind(flatProg, flatBuf, [['pos', 3], ['col', 4]], 7); gl.uniformMatrix4fv(flatProg.u.M, false, matrix)
      gl.depthMask(false); gl.drawArrays(gl.TRIANGLES, 0, tri.length / 7); gl.depthMask(true)
    }
    gl.depthMask(false); drawLines(lines, matrix, ratio); gl.depthMask(true)
  }
}
