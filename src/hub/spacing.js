// The camera paths play no role in the row extrapolation. All of these
// points live in one unwarped crop at a time.
function spacingControls(){
  return `<div class="field-tools rim-tools space-tools">
    <div class="field-settings">
      <label>Photograph<select data-s-view><option>J012</option><option>J007</option><option>J015</option><option>C</option></select></label>
      <label data-s-method>Mark centres<select data-s-reading><option value="earlier">Earlier readings</option>
        <option value="ellipse">Fit ellipses</option><option value="window">Crop middles</option></select></label>
      <label data-s-model>Projection<select data-s-law><option value="perspective">Allow perspective</option>
        <option value="affine">Equal image steps</option></select></label>
      <label data-s-trace>Trace of P10<select data-s-boundary>
        <option value="readerB">Reader B</option><option value="readerA">Reader A</option><option value="first">First trace</option>
      </select></label>
      <label data-s-forecast>Predict<select data-s-held><option value="next">Towards P10</option>
        <option value="s1">Withhold S1</option><option value="s4">Withhold S4</option>
        <option value="r1">Withhold R1</option><option value="r4">Withhold R4</option>
      </select></label>
      <label data-s-restrict>Measure in<select data-s-scope><option value="box">Search box</option>
        <option value="shared">Inside all 3 traces</option></select></label>
      <label data-s-cutoff>Brightness below<select data-s-level>${D.spacing.levels.map(n=>`<option>${n}</option>`).join('')}</select></label>
      <label data-s-blur>Smoothing<select data-s-sigma><option>1.3</option><option>0</option></select></label>
    </div>
    <div data-s-budget>
      <label for="s-error">Error allowed along each axis <output for="s-error"></output></label>
      <input id="s-error" min="0" max="96" type="range" step="1" value="18">
      <button class="link" data-s-first>Tightest fit</button>
      <button class="link" data-s-edge>Reach trace</button>
    </div>
    <div data-s-result aria-live="polite"></div>
    <details><summary>What does a meeting mean?</summary>
      <p>We ask whether two lines of regularly spaced marks could share one more position. Each line has its own direction, spacing and perspective. We use only the seven visible centres for this fit.</p>
      <p>The allowance is the maximum permitted change to each image coordinate. It includes reading errors and departures from the ideal pattern. It is no measure of actual movement of the metal.</p>
      <p>Crop middles ignore the pixels. The windows were already chosen around marks. Even the middles can produce a meeting inside the outline, so some information comes from the choice of windows.</p>
      <p><a href="#/study/spacing">All calculations and caveats</a> · <a href="#/reproduce/spacing">Repeat the test</a></p>
    </details>
    <p><a href="#/openings/P10">Locate P10 on the aircraft</a></p>
  </div>`
}

function spacingPosition(example,key){
  const j=Number(key.slice(1)),[a,b,g]=example[key[0]], [x,y]=example.point
  return [(x+j*a)/(1+j*g),(y+j*b)/(1+j*g)]
}

function bindSpacing(){
  page.classList.add('rim-page','space-page')
  const data=D.spacing,view=$('[data-s-view]'),read=$('[data-s-reading]'),model=$('[data-s-law]')
  const boundary=$('[data-s-boundary]'),held=$('[data-s-held]'),light=$('[data-s-level]'),blur=$('[data-s-sigma]')
  const scope=$('[data-s-scope]')
  const change=$('#s-error'),message=$('[data-s-result]')
  const fixed=n=>(+n).toFixed(1)
  const gold='#ffdb57',cyan='#6bfff2',white='#ffffff',pink='#fface1',dark='#101318'
  let mode='extend',close=false,hidden=false,choice=[1,1]
  light.value='90'
  viewer.innerHTML=`<div class="field-head rim-bar">
    <div role="group" aria-label="Row test">
      <button data-s-mode="extend">Extend rows</button><button data-s-mode="meet">Meet at P10</button>
      <button data-s-mode="steps">Other spacings</button><button data-s-mode="span">Dark span</button>
    </div>
    <div role="group" aria-label="Display" data-s-display><button data-s-zoom>Detail</button><button data-s-hide>Hide lines</button></div></div>
    <div class="spacing-plot"></div>
    <div class="rim-credit"><div data-s-key></div><div data-s-credit></div></div>`
  const plot=$('.spacing-plot'),key=$('[data-s-key]'),credit=$('[data-s-credit]')
  function match(r){return r.view===view.value&&r.reading===read.value&&r.model===model.value}
  function grid(fit){
    const values=data.steps.filter(match)
    const lowest=Math.min(...values.map(r=>+r.minimum))
    const steps=['0.5','1.0','1.5','2.0']
    plot.innerHTML=`<div class="space-grid">
      <div>Smallest allowance needed to meet</div>
      <p>In pixels along each axis</p>
      <table aria-label="Smallest allowed error for each number of steps">
        <thead><tr><th rowspan="2">Steps<br>along S</th><th colspan="4">Steps along L</th></tr>
        <tr>${steps.map(n=>`<th scope="col">${n}</th>`).join('')}</tr></thead>
        <tbody>${steps.map(i=>`<tr><th scope="row">${i}</th>${steps.map(j=>{
          const val=values.find(x=>+x.steps_l===+j&&+x.steps_s===+i)
          const best=+val.minimum===lowest
          return `<td><button data-s-cell="${i} ${j}" class="${best?'lowest':''}"
            aria-label="S ${i}, L ${j}, ${val.minimum} pixels" aria-pressed="${choice[0]===+i&&choice[1]===+j}">${val.minimum}</button></td>`
        }).join('')}</tr>`).join('')}</tbody>
      </table></div>`
    for(const b of $$('[data-s-cell]',plot))b.onclick=()=>{
      choice=b.dataset.sCell.split(' ').map(Number)
      for(const n of $$('[data-s-cell]',plot))n.setAttribute('aria-pressed',String(b===n))
      describe()
    }
    function describe(){
      const selected=values.find(r=>+r.steps_s===choice[0]&&+r.steps_l===choice[1])
      const others=+fit.alternatives_at_least_as_good
      message.innerHTML=`<p>Go <b>${choice[0]}</b> step${choice[0]===1?'':'s'} along S and <b>${choice[1]}</b> along L. A meeting needs an allowance of <b>${selected.minimum} px</b>.</p>
        <p>One step along each needs ${fit.minimum} px. ${others?others+' other '+(others===1?'choice fits':'choices fit')+' at least as closely.':'It beats the other 15 choices tested.'}</p>
        <p>We tried these offsets after noticing the alignment. The rows might stop, bend or change spacing. None of these fits establishes a missing fitting.</p>`
    }
    describe()
    key.textContent='Cyan · lowest allowance   /   Gold border · selected pair'
    credit.textContent='Each photograph is evaluated separately.'
  }

  function draw(){
    const v=view.value,press=v==='C'
    if(press)read.value='earlier'
    const span=mode==='span',meet=mode==='meet',steps=mode==='steps',extend=mode==='extend'
    read.disabled=press
    $('[data-s-method]').hidden=span
    $('[data-s-model]').hidden=!(meet||steps)
    $('[data-s-forecast]').hidden=!extend
    $('[data-s-restrict]').hidden=!span||press
    $('[data-s-cutoff]').hidden=$('[data-s-blur]').hidden=!span
    $('[data-s-trace]').hidden=press||steps||span||extend&&held.value!=='next'
    $('[data-s-budget]').hidden=!meet
    $('[data-s-edge]').hidden=press
    $('[data-s-display]').hidden=steps
    $('[data-s-zoom]').setAttribute('aria-pressed',String(close))
    $('[data-s-zoom]').textContent=close?'Wider':'Detail'
    $('[data-s-hide]').textContent=hidden?'Show lines':'Hide lines'
    for(const b of $$('[data-s-mode]'))b.setAttribute('aria-pressed',String(b.dataset.sMode===mode))
    const fit=data.common.find(match)
    const series=data.regions[[v,read.value,model.value].join('/')]
    plot.classList.toggle('matrix',steps)
    if(steps){grid(fit);return}
    const f=D.rim.frames[v], marks=data.marks[v][read.value]
    const curve=data.curves[v]?.[boundary.value]
    const full=data.forecasts.filter(r=>r.view===v&&r.reading===read.value)
    const predictions=full.filter(r=>r.hidden===held.value)
    const controls=full.filter(r=>r.hidden!=='next')
    const given=r=>{
      const step=r.end>r.start?1:-1
      return [0,1,2].map(i=>r.row+(+r.start[1]+step*i))
    }
    const views=extend&&held.value!=='next'?[...given(predictions[0]),held.value]:
      ['s1','s2','s3','s4','l1','l2','l3']
    const focus=views.map(id=>marks[id])
    const [l,t,r,b]=f.bounds
    if(!extend||held.value==='next')focus.push([l,t],[r,b])
    const target=extend&&held.value!=='next'?marks[held.value]:[(l+r)/2,(t+b)/2]
    const left=Math.min(...focus.map(p=>p[0])),top=Math.min(...focus.map(p=>p[1]))
    const width=Math.max(...focus.map(p=>p[0]))-left,height=Math.max(...focus.map(p=>p[1]))-top
    const pad=Math.max(width,height)*.14
    const radius=Math.max(b-t,r-l)*.66
    const box=close?[target[0]-radius,target[1]-radius*.8,2*radius,1.6*radius]:[left-pad,top-pad,width+2*pad,height+2*pad]
    const u=Math.max(box[2]/Math.max(1,plot.clientWidth),box[3]/Math.max(1,plot.clientHeight))
    const out=[]
    const stroke=(path,col,wide=2,dash='')=>`<path fill="none" d="${path}" stroke="${col}" stroke-width="${wide*u}" stroke-dasharray="${dash}" stroke-linejoin="round"/>`
    const seg=(a,b,col,dash=false)=>stroke('M'+a+'L'+b,col,2,dash?5*u+' '+4*u:'')
    const dot=([x,y],color,d=4)=>`<circle cx="${x}" cy="${y}" r="${d*u}" fill="${color}" stroke="${dark}" stroke-width="${1.3*u}"/>`
    const tag=([x,y],title,col,side=1)=>`<text x="${x+11*u*side}" y="${y+5*u}" fill="${col}" font-weight="bold" font-size="${14*u}" stroke="${dark}" stroke-width="${3*u}" paint-order="stroke" text-anchor="${side===1?'start':'end'}">${title}</text>`
    const tone=id=>id[0]==='l'?cyan:gold
    if(!span&&curve&&(meet||held.value==='next')){
      const path='M'+curve.join('L')+'Z'
      out.push(`<g data-s-outline>${stroke(path,dark,3)}${stroke(path,white,1.25)}</g>`)
    }
    if(extend){
      for(const q of predictions){
        const ids=given(q),point=[+q.x,+q.y],c=tone(q.row)
        out.push(seg(marks[ids[2]],marks[q.start],c),seg(marks[q.start],point,c,true))
        for(const id of ids)out.push(dot(marks[id],c),tag(marks[id],id.toUpperCase(),c,id[0]==='l'?-1:1))
        out.push(`<g data-s-guess>${dot(point,c,5.2)}</g>`)
        if(q.hidden!=='next')out.push(seg(point,marks[q.hidden],pink),dot(marks[q.hidden],pink,4.5))
      }
      const worst=Math.max(...controls.map(c=>+c.miss_px))
      if(held.value==='next'){
        const [a,d]=predictions
        message.innerHTML=`<p>The gold and cyan predictions are <b>${fixed(Math.hypot(a.x-d.x,a.y-d.y))} px apart</b> in ${v}. ${press?'There is no outline comparison in C.':predictions.every(q=>+q.inside_of_three===3)?'Both fall inside all three traces of P10.':'At least one prediction falls outside a trace of P10.'}</p>
          <p>Withhold a visible mark. The same rule misses by up to ${fixed(worst)} px on four checks. The two predictions above are separate. Choose <b>Meet at P10</b> to require a single position.</p>`
        key.textContent='Gold · row S   /   Cyan · row L'+(press?'':'   /   White · trace of P10')
      }else{
        message.innerHTML=`<p>We left ${held.value.toUpperCase()} out. Its prediction misses by <b>${fixed(predictions[0].miss_px)} px</b>.</p>
          <p>These checks use rows with four visible marks. Only three centres were recorded on L. The other rows cannot guarantee how far L continues.</p>`
        key.textContent='Gold · prediction   /   Pink · centre left out'
      }
    }
    if(meet){
      change.max=Math.round(+fit.display_max*10)
      const example=series[change.value],a=+change.value/10
      $('[for=s-error] output').textContent=fixed(a)+' px'
      change.setAttribute('aria-valuetext',fixed(a)+' pixels per axis')
      for(const name of ['l','s']){
        const ids=views.filter(n=>n[0]===name),colour=tone(name)
        if(example)out.push(seg(example.point,spacingPosition(example,ids.at(-1)),colour))
        for(const id of ids){
          const [x,y]=marks[id]
          out.push(`<rect x="${x-a}" y="${y-a}" width="${2*a}" height="${2*a}" fill="${white}" fill-opacity=".12" stroke="${dark}" stroke-width="${1.25*u}"/>`)
          out.push(dot([x,y],white,3))
          if(example)out.push(dot(spacingPosition(example,id),colour,3))
        }
      }
      if(example){
        const poly=example.poly
        out.push(`<polygon data-s-area points="${poly.join(' ')}" fill="${gold}" fill-opacity=".45" stroke="${gold}" stroke-width="${2*u}"/>`)
        out.push(dot(example.point,white,3))
      }
      message.innerHTML=`<p>${example?'One position can serve both rows.':'The two rows cannot meet within these limits.'} The smallest working allowance in ${v} is <strong>${fit.minimum} px</strong>.</p>
         ${press?'<p>There is no traced outline for C.</p>':`<p>The possible area reaches this trace at <b>${fit[boundary.value]} px</b>. ${!example?'':a>=+fit[boundary.value]?'At least one allowed position touches the outline or lies beyond it.':'All the allowed positions are inside this trace.'}</p>`}
         <p>The boxes allow movement around the measured centres. ${example?'The coloured points give one fitting example. The shaded area includes every possible meeting point.':'Increase the allowance or change how the centres are read.'}</p>`
      key.textContent=example?'Gold area · possible meeting positions'+(press?'':'   /   White line · P10'):'No common fit at this allowance'
    }
    if(span){
      const trial=id=>data.spans.find(z=>z.view===v&&+z.sigma===+blur.value&&+z.level===+light.value&&z.scope===id)
      const q=trial(press?'box':scope.value)
      const mask=q.pixels.map(([y,x,last])=>'M'+(x-.5)+' '+(y-.5)+'h'+(last-x+1)+'v1H'+(x-.5)+'Z').join('')
      out.push(stroke(`M${l-.5} ${t-.5}H${r-.5}V${b-.5}H${l-.5}Z`,white,1.3,4*u+' '+4*u))
      out.push(`<path data-s-mask fill="${gold}" fill-opacity=".31" d="${mask}"/>`)
      const a=[+q.x1,+q.y1],d=[+q.x2,+q.y2]
      out.push(seg(a,d,gold),dot(a,gold),dot(d,gold))
      if(data.tiles[v]){
        const [x,y,side]=data.tiles[v]
        const path=`M${x-.5} ${y-.5}h${side}v${side}h${-side}Z`
        out.push(stroke(path,cyan,1.7),seg([x-.5,y-.5],[x+side-.5,y+side-.5],cyan))
      }
      message.innerHTML=`<p>The farthest two of the ${q.n} highlighted pixels are <b>${fixed(q.span)} px</b> apart. ${press?'':`The comparison square is ${q.tile_side} px wide. Its diagonal is ${fixed(q.diagonal)} px.`}</p>
        ${press?'':`<p>In the search box the patch spans ${fixed(trial('box').span)} px. Keeping only pixels inside all three traces gives ${fixed(trial('shared').span)} px. ${+trial('shared').span-+q.diagonal<3?'That is within three pixels of the diagonal.':''}</p>`}
        ${+q.clipped?'<p>The dark region touches the edge of the search box. Its full extent is uncertain.</p>':''}
        <p>The line can cross light pixels. A shadow can extend past a physical edge. ${press?'There is no comparison square for C.':'The square is a reading window around S1, larger than the visible round mark.'} This comparison gives no diameter of an object.</p>`
      key.textContent='Dashed · search box   /   Gold · dark patch and span'+(press?'':'   /   Cyan · square around S1')
    }
    const [x0,y0]=data.cOrigin
    const [x,y,x2,y2]=press?D.colour.maps.C.bounds:[0,0,...f.size]
    const img=press?D.colour.photos.C:f.src
    plot.innerHTML=`<svg role="img" aria-label="${v} · ${mode==='span'?'dark patch':'row extension'} near P10" viewBox="${box.join(' ')}">
      <image x="${x-(press?x0:0)-.5}" y="${y-(press?y0:0)-.5}" width="${x2-x}" height="${y2-y}" href="${img}"/>${hidden?'':out.join('')}</svg>`
    if(hidden)key.textContent='Photograph without overlays'
    credit.innerHTML=`<a href="${esc(f.source)}" target="_blank" rel="noopener">${v}</a> · ${press?'Bülent Kılıç / AFP via TIME':'Jeroen Akkermans · <a target="_blank" rel="noopener" href="https://creativecommons.org/licenses/by-nc-sa/2.0/">CC BY-NC-SA 2.0</a>'} · cropped for comparison`
  }

  function reset(){
    if(view.value==='C')read.value='earlier'
    const fit=data.common.find(match)
    change.max=Math.round(+fit.display_max*10)
    change.value=Math.round(+fit.minimum*10)
    choice=[1,1]
    draw()
  }
  for(const node of $$('[data-s-mode]'))node.onclick=()=>{
    mode=node.dataset.sMode;hidden=false;close=false;reset()
  }
  view.onchange=read.onchange=model.onchange=held.onchange=reset
  scope.onchange=light.onchange=blur.onchange=boundary.onchange=draw
  change.oninput=draw
  $('[data-s-first]').onclick=reset
  $('[data-s-edge]').onclick=()=>{change.value=Math.round(data.common.find(match)[boundary.value]*10);draw()}
  $('[data-s-zoom]').onclick=()=>{close=!close;draw()}
  $('[data-s-hide]').onclick=()=>{hidden=!hidden;draw()}
  reset()
  const resize=new ResizeObserver(()=>{if(plot.isConnected&&!plot.classList.contains('matrix'))draw();else if(!plot.isConnected)resize.disconnect()})
  resize.observe(plot)
}
