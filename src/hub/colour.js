// Each sample lives at an integer pixel centre in photo B. Push its four
// corners into the other photographs, leaving the photographs unchanged.
function colourProject(mapping,x,y){
  if(!mapping)return [x,y]
  const [a,b,c,d,e,f,g,h,i]=mapping.matrix
  const w=g*x+h*y+i
  return [(a*x+b*y+c)/w,(d*x+e*y+f)/w]
}
function colourBoundary(pixels){
  // Cancel every shared cell edge. A mask may include islands or inner holes.
  const points=new Set()
  const id=(x,y)=>x+','+y
  for(const [y,l,r] of pixels)for(let x=l;x<=r;x++)points.add(id(x,y))
  const out=[]
  for(const [y,l,r] of pixels)for(let x=l;x<=r;x++){
    for(const [dx,dy] of [[0,-1],[1,0],[0,1],[-1,0]]){
      if(!points.has(id(x+dx,y+dy)))
        out.push([[x+(dx+dy)/2,y+(dy-dx)/2],[x+(dx-dy)/2,y+(dy+dx)/2]])
    }
  }
  return out
}
const colourModes={
  raw:['','first_three','RGB difference','Distance between red, green and blue values. Smaller means closer to the background.'],
  light:['brightness_','brightness_first','Brightness only','Absolute difference between the averages of the three colour channels.'],
  centred:['centred_','centred_first','Remove brightness','Subtract the average of each pixel’s three channels before comparing colours.'],
  fraction:['fraction_','fraction_first','Colour proportions','Divide each colour channel by the sum of the three. This reduces the influence of overall intensity.']
}
const colourNames={both:'Both July photos',C:'C only',J:'J only'}
function colourAt(data,x,y){
  const [l,t,right,bottom]=data.spec.box
  if(!Number.isInteger(x)||!Number.isInteger(y)||x<l||x>=right||y<t||y>=bottom)return null
  const [c,j,r,g,b]=data.samples[(y-t)*(right-l)+x-l]
  const bg=data.reference[0]
  const distance=Math.hypot(r-bg.red,g-bg.green,b-bg.blue)
  // The table carries six decimals. Restore ties such as distance sqrt(48).
  return {c,j,r,g,b,distance,inside:+distance.toFixed(6)<=+bg.radius}
}
function colourControls(){
  return `<div class="rim-tools field-tools colour-tools">
    <div class="field-settings">
      <label>Dark in<select data-c-source>${Object.entries(colourNames).map(([id,name])=>`<option value="${id}">${name}</option>`).join('')}</select></label>
      <label>Brightness below<select data-c-threshold>${D.colour.spec.thresholds.map(level=>`<option>${level}</option>`).join('')}</select></label>
      <label>Area<select data-c-point></select></label>
      <label>Compare by<select data-c-metric>${Object.entries(colourModes).map(([key,v])=>`<option value="${key}">${v[2]}</option>`).join('')}</select></label>
    </div>
    <p class="colour-actions"><button class="link" data-c-reset>Main test</button><button class="link" data-c-fail>Show a failure</button><button class="link" data-c-probe>Read a pixel</button></p>
    <div class="colour-probe" hidden>
      <div><label>B · x <input type="number" data-c-x></label><label>y <input type="number" data-c-y></label>
      <button class="link" data-c-slot>P11 example</button></div>
      <p data-c-sample role="status"></p>
    </div>
    <div data-c-score aria-live="polite"></div>
    <details><summary>How the comparison works</summary>
      <p>Align the pictures on 13 other details. Keep connected areas of at least 12 pixels in the search box. A label means the area comes close to our chosen point in each selected July photo. Two areas can share a label.</p>
      <p>Use the median red, green and blue values of the two background rectangles together. Compare each area with a band 3 to 8 pixels around it. A lower distance means a closer colour match. The band can include other marks.</p>
      <p>The background range uses the 95th percentile of raw RGB distances in the two rectangles. It is a description of this background. It cannot prove that an individual pixel shows a gap.</p>
      <p><a href="#/study/colour">Reasoning and limitations</a> · <a href="#/reproduce/colour">Reproduce the test</a></p>
    </details>
  </div>`
}

function bindColour(initial){
  page.classList.add('rim-page','colour-page')
  const data=D.colour
  const area=$('[data-c-point]'),level=$('[data-c-threshold]'),field=$('[data-c-source]'),metric=$('[data-c-metric]')
  const answer=$('[data-c-score]')
  const blue='#78eee7',gold='#ffda57'
  let mode='detail',plain=false,current=[],point,probe=null
  const xInput=$('[data-c-x]'),yInput=$('[data-c-y]')
  for(const [i,el] of [xInput,yInput].entries()){
    el.min=data.spec.box[i];el.max=data.spec.box[i+2]-1
  }
  viewer.innerHTML=`<div class="field-head rim-bar">
    <div role="group" aria-label="Display">
      <button data-c-view="detail">Photos</button><button data-c-view="wide">Locate</button>
      <button data-c-view="ranking">Rank areas</button><button data-c-view="checks">All settings</button>
    </div>
    <button data-c-toggle>Hide lines</button>
    </div>
    <div class="colour-plot"></div>
    <div class="rim-credit"><div data-c-key></div><div data-c-credit></div></div>`
  const plot=$('.colour-plot'), key=$('[data-c-key]'),credit=$('[data-c-credit]'),toggle=$('[data-c-toggle]')
  const link=(id,title)=>`<a target="_blank" rel="noopener" href="${esc(D.catalogue.sources[id].page)}">${title}</a>`
  const sourceB=link('B','B · DSB photo, p. 79')
  const markName=r=>r.site||'Area '+r.component
  const readable=r=>r.site&&current.filter(q=>q.site===r.site).length>1?r.site+' · '+r.component:markName(r)
  const display=x=>Number(x).toFixed(metric.value==='fraction'?4:1)
  function selection(site){
    current=data.trials[field.value+level.value]
    const sorted=[...current].sort((a,b)=>+a.rank-+b.rank)
    const chosen=sorted.find(q=>q.site===site)||sorted.find(q=>q.site==='P10')||sorted[0]
    area.innerHTML=sorted.map(r=>`<option value="${r.component}">${esc(readable(r))}</option>`).join('')
    area.value=chosen.component
  }
  function borders(r,view){
    const at=p=>colourProject(data.maps[view],...p).map(x=>x.toFixed(3)).join(' ')
    return colourBoundary(r.pixels).map(([p,q])=>'M'+at(p)+'L'+at(q)).join('')
  }
  function svg(id,bounds,marks,description){
    const [x,y,w,h]=bounds
    const [l,t,r,b]=data.maps[id]?.bounds||[0,0,1224,842]
    const style=`stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"`
    const lines=marks.map(([path,colour])=>`<path ${style} d="${path}" stroke="#180e09" stroke-width="3.5"/><path ${style} d="${path}" stroke="${colour}" stroke-width="1.7"/>`).join('')
    // Clip to the requested crop so that letterboxing never includes extra
    // foreground in the two displayed reference patches.
    return `<svg role="img" aria-label="${esc(description)}" viewBox="${x} ${y} ${w} ${h}">
      <svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="${x} ${y} ${w} ${h}" overflow="hidden">
        <image href="${data.photos[id]}" x="${l-.5}" y="${t-.5}" width="${r-l}" height="${b-t}"/>
        <g fill="none">${plain?'':lines}</g>
      </svg></svg>`
  }
  function photos(){
    const r=point,name=readable(r)
    const shift=probe&&(Math.abs(probe[0]-r.x)>33||Math.abs(probe[1]-r.y)>20)
    const frames=['C','J','B'].map(id=>{
      const [x,y]=colourProject(data.maps[id],...(shift?probe:[+r.x,+r.y]))
      const width=id==='B'?88:123,height=width*.68
      const [l,t,right,bottom]=data.maps[id]?.bounds||[0,0,1224,842]
      const box=[Math.max(l-.5,Math.min(right-width-.5,x-width/2)),Math.max(t-.5,Math.min(bottom-height-.5,y-height/2)),width,height]
      const label=id==='B'?'B · same location':id+' · July'+(field.value!=='both'&&field.value!==id?' · unused':'')
      const lines=[[borders(r,id),gold]]
      if(probe){
        const [a,b]=colourProject(data.maps[id],...probe),u=width/88
        lines.push([`M${a-6*u} ${b}h${4*u}m${4*u} 0h${4*u}M${a} ${b-6*u}v${4*u}m0 ${4*u}v${4*u}`,blue])
      }
      return `<div class="rim-image" data-c-frame="${id}">${svg(id,box,lines,label+' · '+name)}<div>${label}</div></div>`
    })
    const backing=data.spec.references.map(k=>{
      const [x,y,r,b]=data.patches[k]
      return svg('B',[x-.5,y-.5,r-x,b-y],[],'Photo B · '+k)
    }).join('')
    plot.innerHTML=frames.join('')+`<div class="rim-image"><div class="colour-refs">${backing}</div><div>B · both background samples</div></div>`
    const frame=$('[data-c-frame=B] > svg',plot)
    frame.onclick=e=>{
      const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(frame.getScreenCTM().inverse())
      const box=frame.viewBox.baseVal
      if(p.x<box.x||p.y<box.y||p.x>=box.x+box.width||p.y>=box.y+box.height)return
      const x=Math.round(p.x),y=Math.round(p.y)
      if(!colourAt(data,x,y)){key.textContent='Outside the search box. Choose a pixel closer to the marked area.';return}
      probe=[x,y];plain=false;draw()
    }
    key.textContent=plain?'Unmarked details':probe?'Cyan · pixel at ('+probe.join(', ')+') in B'+(shift?'':'   /   Gold · '+name):name+' in gold · Choose a pixel in B to inspect it'
    credit.innerHTML=link('C','C · Bülent Kılıç / AFP')+' · '+link('J','J · Jeroen Akkermans')+
      ' · <a href="https://creativecommons.org/licenses/by-nc-sa/2.0/" target="_blank" rel="noopener">CC BY-NC-SA 2.0</a> · '+sourceB
  }
  function showPixel(){
    const visible=mode==='detail'&&probe
    $('.colour-probe').hidden=!visible
    $('[data-c-probe]').textContent=visible?'Close pixel':'Read a pixel'
    if(!visible)return
    const [x,y]=probe
    xInput.value=x;yInput.value=y
    const sample=colourAt(data,x,y),d=sample.distance,bg=data.reference[0]
    const selection=current.find(q=>q.pixels.some(([v,l,r])=>v===y&&l<=x&&x<=r))
    const reading=(name,z)=>{
      const [u,v]=colourProject(data.maps[name],x,y)
      return `${name} (${u.toFixed(1)}, ${v.toFixed(1)}) · brightness ${z.toFixed(1)}`
    }
    const group=selection?'In '+esc(readable(selection)):'Outside every retained area'
    $('[data-c-sample]').innerHTML=`${reading('C',sample.c)}<br>${reading('J',sample.j)}<br>
      ${group} at this setting.<br>B · RGB (${sample.r}, ${sample.g}, ${sample.b}). Difference <b>${d.toFixed(2)}</b> from (${bg.red}, ${bg.green}, ${bg.blue}), ${sample.inside?'inside':'outside'} the ${(+bg.radius).toFixed(2)} range.`
  }
  function locate(){
    const rect=([a,b,x,y])=>`M${a-.5} ${b-.5}H${x-.5}V${y-.5}H${a-.5}Z`
    const marks=data.spec.references.map(k=>[rect(data.patches[k]),blue])
    marks.push([rect(data.spec.box),'white'])
    const a=+point.x,b=+point.y
    marks.push([`M${a-22} ${b}a22 22 0 1 1 44 0a22 22 0 1 1 -44 0`,gold])
    plot.innerHTML=svg('B',[-.5,-.5,1224,842],marks,'Photo B · selected area and background references')
    key.textContent=plain?'Photo B without overlays':'Gold · '+readable(point)+'   /   White · search area   /   Cyan · background'
    credit.innerHTML=sourceB
  }
  function ranking(){
    const prefix=colourModes[metric.value][0],d=prefix+'distance'
    const sorted=[...current].sort((a,b)=>+a[d]-+b[d])
    const max=Math.max(...sorted.flatMap(r=>[+r[d],+r['band_'+d]]))
    plot.innerHTML=`<div class="colour-chart"><p>Closest to the background first</p>${sorted.map(r=>
      `<button data-c-row="${r.component}" aria-pressed="${r===point}">
         <span>${esc(readable(r))}</span>
         <span class="colour-line"><i style="width:${100*r[d]/max}%"></i><b style="left:${100*r['band_'+d]/max}%"></b></span>
         <span>${display(r[d])}</span>
      </button>`).join('')}</div>`
    key.textContent='Bar · area   /   White tick · nearby band'
    credit.textContent='Select a row to inspect the photographs.'
    for(const b of $$('[data-c-row]',plot))b.onclick=()=>{
      area.value=b.dataset.cRow;mode='detail';plain=false;draw()
      $('[data-c-view=detail]').focus({preventScroll:true})
    }
  }
  function checks(){
    const measure=colourModes[metric.value][1]
    const scores=data.spec.combinations.map(s=>{
      const rows=data.fits.filter(q=>q.source===s)
      const count=rs=>rs.filter(r=>+r[measure]).length
      return `<div class="colour-set"><h3>${colourNames[s]} · ${count(rows)} of ${rows.length}</h3>${data.spec.thresholds.map(b=>{
        const group=rows.filter(r=>+r.level===b)
        return `<button data-c-case="${s}" data-level="${b}" aria-pressed="${s===field.value&&b===+level.value}">
          <span>&lt; ${b}</span>
          <span class="colour-blocks" aria-hidden="true">${group.map(q=>`<i class="${+q[measure]?'hit':+q.unique?'miss':'split'}" title="${esc(q.fit)}"></i>`).join('')}</span>
          <span>${count(group)}/${group.length}</span></button>`
      }).join('')}</div>`
    }).join('')
    plot.innerHTML=`<div class="colour-chart colour-tests"><p>Do all three marks rank first?</p>${scores}</div>`
    key.textContent='Cyan · yes   /   Grey · no   /   Hollow · split or missing'
    credit.textContent='20 alignments per row. Select a row to see its main alignment.'
    for(const b of $$('[data-c-case]',plot))b.onclick=()=>{
      level.value=b.dataset.level;field.value=b.dataset.cCase
      selection(point.site);mode='ranking';draw()
      $('[data-c-view=ranking]').focus({preventScroll:true})
    }
  }
  function draw(){
    point=current.find(q=>q.component===area.value)
    const [prefix,test,desc,tip]=colourModes[metric.value],d=prefix+'distance'
    const trials=data.fits.filter(r=>r.source===field.value)
    const pass=trials.filter(r=>+r[test]).length
    const missing=trials.filter(r=>!+r.unique).length
    const rank=point[prefix+'rank']
    for(const b of $$('[data-c-view]'))b.setAttribute('aria-pressed',String(b.dataset.cView===mode))
    toggle.hidden=mode==='ranking'||mode==='checks'
    toggle.textContent=plain?'Show lines':'Hide lines'
    plot.className='colour-plot colour-'+mode
    if(mode==='detail')photos()
    else if(mode==='wide')locate()
    else if(mode==='ranking')ranking()
    else checks()
    showPixel()
    const parts=current.filter(r=>r.site&&r.site===point.site).length
    const split=parts>1?`<p>The ${esc(point.site)} label reaches ${parts} separate areas. This setting cannot count as a unique match.</p>`:''
    const miss=+point[d]>=+point['band_'+d]?`<p>The nearby band matches the background at least as closely as this area.</p>`:''
    answer.innerHTML=`<p><strong>${esc(readable(point))}</strong> ranks ${rank} of ${current.length}. ${tip}</p>
      <table aria-label="Comparison of colour distances"><tbody>
        <tr><th>Selected area</th><td>${display(point[d])}</td></tr>
        <tr><th>Nearby band</th><td>${display(point['band_'+d])}</td></tr>
        ${metric.value==='raw'?`<tr><th>Within background range</th><td>${point.within} of ${point.n}</td></tr>`:''}
      </tbody></table>
      ${split}${miss}
      <p>${colourNames[field.value]} · ${desc}. The three marks come first in <b>${pass} of ${trials.length}</b> settings. ${missing} settings have a split or missing mark.</p>
      ${point.site?`<p><a href="#/openings/${encodeURIComponent(point.site)}">Find ${esc(point.site)} on the aircraft</a></p>`:''}`
  }
  function start(site,fail=false){
    level.value=fail?'100':String(data.spec.threshold);field.value=fail?'J':'both';metric.value='raw'
    plain=false;probe=null;mode='detail';selection(site);draw()
  }
  $('[data-c-reset]').onclick=()=>start('P10')
  $('[data-c-fail]').onclick=()=>start('P10',true)
  for(const b of $$('[data-c-view]'))b.onclick=()=>{probe=null;mode=b.dataset.cView;draw()}
  $('[data-c-probe]').onclick=()=>{
    probe=probe?null:[Math.round(+point.x),Math.round(+point.y)]
    plain=false;mode='detail';draw()
  }
  $('[data-c-slot]').onclick=()=>{
    start('P11');probe=[627,314];draw()
  }
  xInput.onchange=yInput.onchange=()=>{
    const pos=[xInput,yInput].map(el=>el.validity.valid&&el.value!==''?Number(el.value):NaN)
    if(colourAt(data,...pos))probe=pos
    plain=false;draw()
  }
  toggle.onclick=()=>{plain=!plain;draw()}
  field.onchange=level.onchange=()=>{selection(point.site);draw()}
  area.onchange=()=>{probe=null;if(mode==='checks')mode='detail';draw()}
  metric.onchange=draw
  start(initial||'P10')
}
