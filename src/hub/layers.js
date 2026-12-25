// A small local point model. Its axes, arbitrary scale and poses are separate
// from the aircraft workspace. Only the optional trace overlay uses old marks.
function layerControls() {
  return `<div class="red-tools corner-tools field-tools layer-tools">
    <div data-predictions>
      <div role="group" aria-label="Prediction to show">
        <button data-layer-model="flat">Flat</button>
        <button data-layer-model="shared">Same height</button>
        <button data-layer-model="free">Separate depths</button>
      </div>
      <table><caption data-prediction-caption></caption>
        <thead><tr><th>Miss in pixels</th><th>Flat</th><th data-common>Same</th><th>3D</th></tr></thead>
        <tbody data-layer-values></tbody>
      </table>
      <p data-layer-note></p>
    </div>
    <div data-outlines hidden>
      <div role="group" aria-label="Which outline">
        <button data-layer-trace="both">Both</button><button data-layer-trace="readerA">Reader A</button>
        <button data-layer-trace="readerB">Reader B</button><button data-layer-trace="earlier">First trace</button>
      </div>
      <p data-trace-meaning></p>
      <p><a href="#/story/width-check">Compare the 153 readings</a></p>
    </div>
    <div data-scene hidden>
      <label>Turn <input type="range" min="-180" max="180" value="-54" data-layer-yaw></label>
      <label>Tilt <input type="range" min="0" max="90" value="62" data-layer-tilt></label>
      <div role="group" aria-label="Model orientation">
        <button data-layer-view="top">Face on</button><button data-layer-view="side">Side on</button>
        <button data-layer-view="reset">Reset</button>
      </div>
      <button class="link" data-near-layer>Focus on U, G and D</button>
      <table><caption>Height as a share of L to R</caption>
        <tbody data-layer-z></tbody></table>
      <p>Drag to turn the fitted points. The grid marks the reference plane. The marks around it vary in height too. The grid does not trace the actual surface.</p>
    </div>
    <details><summary>Where do the predictions come from?</summary>
      <p>The five J photographs are by Jeroen Akkermans. We fitted cameras on twelve surrounding marks, left out U, G and D in one photograph and predicted them using the other four. L to R gives the unit of length.</p>
      <p>Flat places the points on the reference plane. Same height lets U and G sit together above or below it. The 3D model gives each its own depth.</p>
      <p>Photo C by Bülent Kılıç for AFP did not enter the fit. We align it using the round marks, first with a flat map and then with a map including height. The green corner is hardest to read in that image.</p>
      <p><a href="#/study/layer-check">See the fit, sources and alternatives</a></p>
    </details>
  </div>`
}

function bindLayers() {
  page.classList.add('layer-page')
  const data=D.layers, frames=data.frames, targets=['U','G','D']
  const colors={U:'#ffd064', G:'#56efdb', D:'#f6f8ff'}, names={U:'Upper corner',G:'Green corner',D:'Round detail'}
  const traced=Object.keys(data.outlines)
  let near=false, photo='J007', mode='points', model='free', trace='both', full=false, marks=true, automatic=false
  viewer.innerHTML=`<div class="layer-bar field-head" role="group" aria-label="Inspect T02">
      <button data-layer-mode="points">Predictions</button>
      <button data-layer-mode="traces">Outlines</button>
      <button data-layer-mode="scene">3D model</button>
    </div>
    <div data-layer-plot></div>
    <div class="layer-credit">
      <div data-layer-legend></div>
      <span data-layer-source></span>
    </div>`
  const bar=$('.layer-bar',viewer), plot=$('[data-layer-plot]',viewer)
  const yaw=$('[data-layer-yaw]'),tilt=$('[data-layer-tilt]')
  const controls=Object.keys(data.world).filter(k=>!targets.includes(k))
  bar.insertAdjacentHTML('beforeend',`<div class="layer-switch" role="group" aria-label="Photograph">${Object.keys(frames).map(v =>
    `<button data-layer-photo="${v}">${v}</button>`).join('')}</div><div class="layer-switch" data-layer-toggle>
      <button data-layer-plain>Hide marks</button><button data-layer-wide>All controls</button>
      <button data-layer-auto>Pixel rule</button></div>`)
  const flag=(selector,key,value) => {for (const b of $$(selector)) b.setAttribute('aria-pressed',String(b.dataset[key]===value))}
  const fixed = n => n.toFixed(2)
  function table() {
    const f=frames[photo], sixth=photo==='C'
    $('[data-layer-model=shared]').hidden=sixth
    $('[data-common]').hidden=sixth
    $('[data-prediction-caption]').textContent=sixth?'Photo C · different photographer':photo+' · three readings withheld'
    $('[data-layer-values]').innerHTML=targets.map(k=>`<tr><th scope="row">${k} · ${names[k]}</th>`+
      ['flat',...(sixth?[]:['shared']),'free'].map(m=>{
        const row=f.predictions.find(r=>r.point===k&&r.model===(sixth&&m==='free'?'volume':m))
        return `<td${model===m?' class="least"':''}>${row?fixed(row.error):'—'}</td>`
      }).join('')+'</tr>').join('')
    $('[data-layer-note]').textContent=automatic?
      (sixth?'The pixel rule misses the manual green corner by 8.4 pixels in C. The bottom looks nearly level here. The table still compares the manual readings.':
      'White diamonds show the two low points found directly from dark pixels at cutoff 75. The table compares the manual readings.') :
      sixth?'C was left out of all five camera fits. The low resolution makes the green corner hard to place.' :
      model==='shared'?'U and G share a height chosen from the other four photos. This test uses just those two corners.' :
      'The rings mark the readings. Crosses predict where those points should land. A smaller miss gives a closer match.'
    if (mode==='traces') {
      const d=data.test.filter(r=>r.photo===photo&&r.point==='D')
      const value=k=>Math.abs(+d.find(r=>r.trace===k).signed_pixels).toFixed(1)
      $('[data-trace-meaning]').textContent=`Round detail D lies ${value('readerA')} pixels inside reader A’s outline, ${value('readerB')} outside reader B’s and ${value('earlier')} outside the first trace. The outlines differ over a visible surface.`
    }
    const z=data.world, signed=x=>(x>0?'+':'')+(100*x).toFixed(1)+'%'
    $('[data-layer-z]').innerHTML=targets.map(k=>`<tr><th scope="row">${k} · ${names[k]}</th><td>${signed(z[k][2])}</td></tr>`).join('')+
      `<tr><th scope="row">U minus G</th><td><strong>${signed(z.U[2]-z.G[2])}</strong></td></tr>`
  }
  function picture() {
    const f=frames[photo], [w,h]=f.size, p=f.observed, sixth=photo==='C'
    const map=sixth&&model==='free'?'volume':model
    const delta=Math.hypot(p.R[0]-p.L[0],p.R[1]-p.L[1])
    const cx=(p.U[0]+p.G[0]+p.D[0])/3,cy=(p.U[1]+p.G[1]+p.D[1])/3
    const bounds=full?[-.5,-.5,w,h]:[cx-.54*delta,cy-.42*delta,1.08*delta,.84*delta]
    const px=Math.max(bounds[2]/Math.max(1,plot.clientWidth),bounds[3]/Math.max(1,plot.clientHeight))
    const r=Math.min(bounds[2]/32,Math.max(bounds[2]/65,7.3*px)), overlay=[]
    function label(x,y,txt,fill,anchor='middle'){
      return `<text x="${x}" y="${y}" font-size="${r*1.82}" fill="${fill}" font-weight="700" text-anchor="${anchor}" stroke="#101921" stroke-width="${.4*r}" paint-order="stroke">${txt}</text>`
    }
    if (marks&&full) for(const k of controls) {
      const [x,y]=p[k]
      overlay.push(`<circle cx="${x}" cy="${y}" r="${.5*r}" stroke="#182430" stroke-width="${r*.18}" fill="white"/>`+label(x,y-r,k,'white'))
    }
    if(marks&&mode==='traces') {
      for(const key of (trace==='both'?['readerA','readerB']:[trace])) {
        const dots=data.outlines[photo][key]
        for(const bg of [true,false]) overlay.push(`<polygon points="${dots.join(' ')}" fill="none" stroke="${bg?'#101922':key==='readerA'?colors.U:key==='readerB'?colors.G:colors.D}" stroke-width="${(bg?.49:.26)*r}" stroke-linejoin="round"/>`)
      }
    }
    if (marks) for (const k of (mode==='traces'?['D']:targets)) {
      const [x,y]=p[k], color=colors[k]
      const pred=f.predictions.find(q=>q.model===map&&q.point===k)
      for (const bg of [true,false]) {
        const stroke=bg?'#10171c':color, thick=(bg?.46:.22)*r
        if (pred && mode==='points') {
          const {pred_x:a,pred_y:b}=pred
          overlay.push(`<line x1="${x}" y1="${y}" x2="${a}" y2="${b}" stroke="${stroke}" stroke-width="${thick}" stroke-dasharray="${r*.7} ${r*.48}"/><path d="M${a-r*.65},${b}h${1.3*r} M${a},${b-r*.65}v${1.3*r}" stroke="${stroke}" stroke-width="${thick}"/>`)
        }
        overlay.push(`<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${stroke}" stroke-width="${thick}"/>`)
        if (automatic && k!=='D' && mode==='points') {
          const [a,b]=f.auto[k]
          overlay.push(`<path d="M${a},${b-r*1.5}l${r*1.5} ${r*1.5} -${r*1.5} ${r*1.5} -${r*1.5} -${r*1.5}Z" fill="none" stroke="${bg?'#10171c':'#ffffff'}" stroke-width="${thick}"/>`)
        }
      }
      overlay.push(label(x+(k==='D'?-1.45:1.45)*r,y+(k==='U'?-.85:1.35)*r,k,color,k==='D'?'end':'start'))
    }
    plot.innerHTML=`<svg viewBox="${bounds.join(' ')}" role="img" aria-label="T02 in ${photo}. ${marks?'U is the upper corner, G the green corner and D the round detail.':'No annotations.'}"><image href="${f.src}" x="-.5" y="-.5" width="${w}" height="${h}" preserveAspectRatio="none"/>${overlay.join('')}</svg>`
    $('[data-layer-legend]').textContent=!marks?'Photograph without overlays': mode==='traces'?
      (trace==='both'?'Gold · Reader A     /     Teal · Reader B':trace==='earlier'?'First trace':trace==='readerA'?'Reader A':'Reader B'):
      '○  Read by eye     /     +  Predicted'+(automatic?'     /     ◇  Pixel rule':'')
    $('[data-layer-source]').textContent=photo+'  ·  '+(sixth?'Bülent Kılıç / AFP':'Jeroen Akkermans / CC BY-NC-SA 2.0')
  }
  // Orthographic display of the measured points. Same scale on all three axes.
  function diagram() {
    const a=+yaw.value*Math.PI/180, t=+tilt.value*Math.PI/180
    const xyz=Object.entries(data.world).filter(([k])=>!near||targets.includes(k))
    function turn([x,y,z]) {
      const u=x*Math.cos(a)-y*Math.sin(a), v=x*Math.sin(a)+y*Math.cos(a)
      return [u,v*Math.cos(t)-z*Math.sin(t),v*Math.sin(t)+z*Math.cos(t)]
    }
    const all=xyz.map(([k,v])=>turn(v))
    const fit=axis=>Math.max(...all.map(d=>Math.abs(d[axis])))
    const f=Math.min(344/fit(0),212/fit(1),near?1250:460)
    const pos=p=>{const [x,y]=turn(p);return [380+f*x,250+f*y]}
    const line=(p,q,color='#4d626e',w=1,dash='')=>{
      const [x,y]=pos(p), [u,v]=pos(q)
      return `<line x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="${color}" stroke-width="${w}" stroke-dasharray="${dash}"/>`
    }
    const out=[]
    for (let i=-6;i<=6;i++) out.push(line([i/5,-.8,0],[i/5,.8,0]))
    for (let i=-4;i<=4;i++) out.push(line([-1.2,i/5,0],[1.2,i/5,0]))
    for (const [k,p] of xyz) {
      const [x,y]=p
      out.push(line(p,[x,y,0],colors[k]||'#9fb5c2',colors[k]?2:1.5,'4 3'))
    }
    const text=(x,y,label,color,size=19)=>`<text x="${x}" y="${y}" fill="${color}" stroke="#15191d" paint-order="stroke" stroke-width="4" font-size="${size}" font-weight="700" text-anchor="middle">${label}</text>`
    const fontFactor=Math.max(1, Math.min(1.65, 525/Math.max(1,plot.clientWidth)))
    const point=(p,k)=>{
      const [x,y]=pos(p), color=colors[k]||'#c0d4e1'
      out.push(`<circle cx="${x}" cy="${y}" r="${colors[k]?7:4.5}" fill="${color}" stroke="#14191d" stroke-width="2"/>`)
      if(colors[k]||((k==='L'||k==='R')&&Math.hypot(x-380,y-250)>50)){
        const sign=pos(data.world.D)[0]>pos(data.world.G)[0]?1:-1
        const off=k==='U'?[0,-14]:k==='D'?[17*sign,22]:k==='G'?[-17*sign,18]:[0,-12]
        out.push(text(x+off[0]*fontFactor,y+off[1]*fontFactor,k,color,(colors[k]?23:19)*fontFactor))
      }
    }
    for (const [k,p] of xyz.filter(([s])=>!colors[s])) point(p,k)
    for (const k of targets) point(data.world[k],k)
    const size=f*.2
    out.push(`<path d="M22 478v-8h${size}v8" fill="none" stroke="white" stroke-width="1.8"/>`+text(25+size/2,462,'20%','#fff',16))
    plot.innerHTML=`<svg viewBox="0 0 760 500" role="img" aria-label="The upper corner U stands above the local plane. The green corner G and the round mark D are below it. No vertical exaggeration.">${out.join('')}</svg>`
    $('[data-layer-legend]').textContent='Each grid interval is 20% of L to R'
    $('[data-layer-source]').textContent='Local coordinates · equal scales'
  }
  const draw=()=>{
    if(mode==='traces'&&!traced.includes(photo)) photo='J007'
    if(photo==='C'&&model==='shared')model='free'
    const scene=mode==='scene'
    $('[data-predictions]').hidden=mode!=='points'
    $('[data-outlines]').hidden=mode!=='traces'
    $('[data-scene]').hidden=!scene
    plot.classList.toggle('layer-orbit',scene)
    for (const b of $$('.layer-switch',bar)) b.hidden=scene
    for (const b of $$('[data-layer-photo]',bar)) b.hidden=mode==='traces'&&!traced.includes(b.dataset.layerPhoto)
    flag('[data-layer-photo]','layerPhoto',photo)
    flag('[data-layer-mode]','layerMode',mode)
    flag('[data-layer-model]','layerModel',model)
    flag('[data-layer-trace]','layerTrace',trace)
    $('[data-layer-plain]').textContent=marks?'Hide marks':'Show marks'
    $('[data-layer-wide]').textContent=full?'Close-up':'All controls'
    $('[data-layer-auto]').hidden=mode!=='points'
    $('[data-layer-auto]').setAttribute('aria-pressed',String(automatic))
    table()
    scene?diagram():picture()
  }
  for (const b of $$('[data-layer-mode]')) b.onclick=()=>{ mode=b.dataset.layerMode; marks=true;full=false;draw() }
  for (const b of $$('[data-layer-photo]')) b.onclick=()=>{photo=b.dataset.layerPhoto; draw()}
  for (const b of $$('[data-layer-model]')) b.onclick=()=>{model=b.dataset.layerModel;marks=true;draw()}
  for (const b of $$('[data-layer-trace]')) b.onclick=()=>{trace=b.dataset.layerTrace;marks=true;draw()}
  $('[data-layer-plain]').onclick=()=>{marks=!marks;draw()}
  $('[data-layer-wide]').onclick=()=>{full=!full;draw()}
  $('[data-layer-auto]').onclick=()=>{automatic=!automatic;marks=true;draw()}
  $('[data-near-layer]').onclick=()=>{
    near=!near; $('[data-near-layer]').textContent=near?'Show all points':'Focus on U, G and D'; diagram()
  }
  for (const b of $$('[data-layer-view]')) b.onclick=()=>{
    const [y,t]=({top:[0,0],side:[-90,90],reset:[-54,62]})[b.dataset.layerView]
    if(b.dataset.layerView==='side')near=true
    if(b.dataset.layerView==='reset')near=false
    $('[data-near-layer]').textContent=near?'Show all points':'Focus on U, G and D'
    yaw.value=y;tilt.value=t;diagram()
  }
  yaw.oninput=tilt.oninput=diagram
  let down
  plot.onpointerdown=e=>{
    if (mode!=='scene')return
    plot.setPointerCapture(e.pointerId)
    down=[e.clientX,e.clientY,+yaw.value,+tilt.value]
  }
  plot.onpointermove=e=>{
    if (!down || mode!=='scene')return
    yaw.value=((down[2]+(e.clientX-down[0])*.5+540)%360)-180
    tilt.value=down[3]-(e.clientY-down[1])*.4
    diagram()
  }
  plot.onpointercancel=plot.onlostpointercapture=plot.onpointerup=()=>{down=null}
  draw()
  const resize=new ResizeObserver(()=>{
    if (!plot.isConnected) { resize.disconnect();return }
    mode==='scene'?diagram():picture()
  })
  resize.observe(plot)
}
