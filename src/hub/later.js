// Comparisons stay on the native axes. No warping or colour correction.
// A pixel centre has integer coordinates. The image boundary is half a pixel away.
function laterControls(){
  const d=D.later
  const group=(keys,label,html)=>`<div data-l-show="${keys}" hidden><h2>${label}</h2>${html}</div>`
  const options=(list,fn)=>list.map(v=>`<option value="${esc(v)}">${esc(fn?fn(v):v)}</option>`).join('')
  const earlier=Object.keys(d.frames).filter(k=>k!=='J016'&&k!=='J011')
  return `<div class="rim-tools field-tools later-tools">
    <div class="field-settings">
      <label data-l-show="photos all predict">Mark<select data-l-site>${options(d.labels)}</select></label>
      <label data-l-show="photos">Compare with J016<select data-l-photo>${options([...earlier,'J011'],v=>v+' · '+d.frames[v].time+(v==='J011'?' · blurred':''))}</select></label>
      <label data-l-show="photos all pixels">Green cutoff<select data-l-level>${options(d.levels)}</select></label>
      <label data-l-show="match">Landmark<select data-l-tie>${options(Object.keys(d.match),k=>d.match[k].role==='screw'?k+' · screw':k)}</select></label>
      <label data-l-show="predict">Prediction<select data-l-shift><option value="0">From 17 landmarks</option><option value="2">Add local shift</option></select></label>
      <label data-l-show="pixels">Added blur<select data-l-blur>${options(d.blur,k=>k?'σ '+k+' px':'None')}</select></label>
    </div>
    <label class="late-cloud" data-l-show="predict"><input type="checkbox" data-l-cloud> Show all 204 predictions per mark</label>
    <div data-l-answer aria-live="polite"></div>
    ${group('photos all','How to read the counts','<p>Choose a mark from the list. Count pixels inside each circle where green exceeds both red and blue by at least the cutoff. A circle spans 32% of the distance from the hook to the slot. That keeps the sampling area roughly comparable as the scale changes. The circles can include metal next to a mark.</p>')}
    ${group('match','How to check the match','<p>The 17 circles locate the same landmarks in two photographs. Choose a landmark on either photo or in the list to see its error when left out. The dashed boxes mark the area of interest. The five squares are screws, measured separately. J015 is one of five early views used to fit the cameras.</p>')}
    ${group('predict','The adjustment','<p>Five screw heads on the sill landed too far up and left. Shift each prediction by their median error, 8.33 px right and 4.85 px down. The three targets played no part in that calculation. We had already seen them.</p><p>Four ways of finding a centre and 51 changes of camera or alignment give 204 predictions per mark. All use the same photographs.</p>')}
    ${group('pixels','What counts as a patch','<p>Keep groups of eight or more touching pixels, counting diagonals. Green must exceed both other channels by the cutoff. For the dark group, mean brightness must be below 100 out of 255. The tests run separately.</p><p>Added blur averages nearby pixels with a Gaussian filter. The value shown is the standard deviation in pixels. It tests sensitivity to lost detail.</p>')}
    <p><a href="#/study/later">Read the method</a> · <a href="#/reproduce/later">Repeat this test</a></p>
    </div>`
}
function bindLater(initial){
  page.classList.add('rim-page','later-page')
  const d=D.later,all=Object.keys(d.frames).filter(k=>k!=='J011')
  const photo=$('[data-l-photo]'),level=$('[data-l-level]'),site=$('[data-l-site]'),tie=$('[data-l-tie]')
  const shifted=$('[data-l-shift]'),cloud=$('[data-l-cloud]'),blur=$('[data-l-blur]')
  const answer=$('[data-l-answer]')
  let mode='photos',plain=false
  site.value=d.labels.includes(initial)?initial:'Below P10'
  level.value='8';photo.value='J012';tie.value='T03'
  const gold='#ffda59',aqua='#74fff4',white='#ffffff'
  const tabs={photos:'Photos',match:'Landmarks',predict:'Predict',pixels:'Pixels',all:'All nine'}
  viewer.innerHTML=`<div class="field-head rim-bar">
      <div role="group" aria-label="Later photograph">
        ${Object.entries(tabs).map(([k,s])=>`<button data-l-tab="${k}">${s}</button>`).join('')}
      </div><button data-l-toggle>Hide lines</button>
    </div><div class="late-plot"></div><div class="rim-credit"><div data-l-key></div><div data-l-credit></div></div>`
  const plot=$('.late-plot'),key=$('[data-l-key]'),credit=$('[data-l-credit]'),toggle=$('[data-l-toggle]')
  function caption(text,ids){
    key.textContent=text
    const links=ids.map(v=>`<a target="_blank" rel="noopener" href="${esc(d.frames[v].page)}">${v}</a>`).join(' · ')
    credit.innerHTML=`Jeroen Akkermans · ${links||'<a href="#/reproduce/later">9 photographs</a>'} · <a target="_blank" rel="noopener" href="https://creativecommons.org/licenses/by-nc-sa/2.0/">CC BY-NC-SA 2.0</a>`
  }
  function stroke(tag,colour,width=1.6){
    return [['#17181a',width+1.9],[colour,width]].map(([c,w])=>
      '<'+tag+' fill="none" stroke="'+c+'" stroke-width="'+w+'" vector-effect="non-scaling-stroke"/>').join('')
  }
  function ring([x,y],r,colour,w){
    return stroke(`circle cx="${x}" cy="${y}" r="${r}"`,colour,w)
  }
  function cross([x,y],r,colour){
    return stroke(`path d="M${x-r} ${y}h${r*2}M${x} ${y-r}v${r*2}"`,colour,1.8)
  }
  function image(src,[x,y,w,h],alt,lines=''){
    return `<svg role="img" aria-label="${esc(alt)}" viewBox="${x-.5} ${y-.5} ${w} ${h}"><image href="${src}" x="${x-.5}" y="${y-.5}" width="${w}" height="${h}"/>${plain?'':lines}</svg>`
  }
  const card=(svg,title)=>`<div class="rim-image">${svg}<div>${title}</div></div>`
  const at=v=>d.discs.find(r=>r.photo===v&&r.cutoff===level.value&&r.label===site.value)
  const value=r=>r.green_px+' of '+r.total
  const stamp=v=>v+' · '+d.frames[v].time
  function sample(v,small=false){
    const f=d.frames[v],label=site.value
    const circles=v==='J011'?'':d.labels.map(n=>n===label||!small?
      ring(f.marks[n],+at(v).radius_px,n===label?gold:white,n===label?1.7:1):'').join('')
    return image(f.src,f.bounds,v+' · '+(v==='J011'?'blurred part of sheet':label),circles)
  }
  function pair(){
    const v=photo.value,missing=v==='J011'
    plot.innerHTML=[v,'J016'].map(k=>card(sample(k),stamp(k)+(k==='J011'?' · no reading':''))).join('')
    const gap=Math.abs(Date.parse('2014-07-23T'+d.frames[v].time+'Z')-Date.parse('2014-07-23T'+d.frames.J016.time+'Z'))/1000
    const elapsed=[Math.floor(gap/3600)+' h',Math.floor(gap%3600/60)+' min',gap%60+' s'].filter(q=>!q.startsWith('0 ')).join(' ')
    answer.innerHTML=missing?'<p>J011 is 14 seconds later than J016. Part of the sheet is hidden and details are too blurred to score the marks.</p>':
      `<h2>${site.value} · green pixels</h2><p><b>${v}</b> &nbsp; ${value(at(v))}<br><b>J016</b> &nbsp; ${value(at('J016'))}</p><p>Camera time between frames · ${elapsed}. The photos differ in viewpoint, zoom and exposure. Pixel counts depend on scale.</p>`
    caption(plain?'Original pixels · different magnifications':missing?'J011 is too blurred for a match here.':'Gold circle · '+site.value+'   /   White · other marks',[v,'J016'])
  }
  function grid(){
    plot.innerHTML=all.map(v=>`<button data-l-cell="${v}" title="Compare ${v==='J016'?'J012':v} with J016">${sample(v,true)}<span>${v} · ${d.frames[v].time}</span></button>`).join('')
    for(const btn of $$('[data-l-cell]',plot))btn.onclick=()=>{
      photo.value=btn.dataset.lCell==='J016'?'J012':btn.dataset.lCell
      show('photos')
    }
    answer.innerHTML=`<h2>${site.value} · green pixels</h2><table><thead><tr><th>Photo</th><th>Selected</th><th>Largest group</th></tr></thead><tbody>${all.map(v=>`<tr><td>${v}</td><td>${value(at(v))}</td><td>${at(v).largest}</td></tr>`).join('')}</tbody></table>`
    caption('23 July · select an earlier photo to compare it with J016',[])
  }
  // Match the nearest visible mark using native image coordinates. The
  // drop-down controls provide the same choices by keyboard.
  function pick(svg,points,input,radius){
    if(plain||!Object.keys(points).length)return
    svg.style.cursor='crosshair'
    svg.addEventListener('click',event=>{
      const p=new DOMPoint(event.clientX,event.clientY).matrixTransform(svg.getScreenCTM().inverse())
      const [n,distance]=Object.entries(points)
        .map(([n,[x,y]])=>[n,Math.hypot(p.x-x,p.y-y)])
        .sort((a,b)=>a[1]-b[1])[0]
      if(distance<=radius){input.value=n;draw()}
    })
  }
  function landmarks(){
    const n=tie.value,selected=d.match[n], screw=selected.role==='screw'
    plot.innerHTML=['J015','J016'].map((v,i)=>{
      const lines=Object.entries(d.match).map(([name,p])=>{
        const [x,y]=i?p.read:p.early
        const r=name===n?18:8,colour=name===n?gold:aqua
        return p.role==='screw'?stroke(`rect x="${x-r}" y="${y-r}" width="${2*r}" height="${2*r}"`,colour):ring([x,y],r,colour)
      }).join('')
      const focus=i?selected.read:selected.early
      const hit=i?cross(selected.prediction,8,white):''
      const arrow=stroke(`path d="M${focus[0]} ${focus[1]-80}v57"`,gold)
      const box=i?[.5,.5,980,920]:[.5,.5,1024,576]
      const area=i?[24.5,364.5,150,135]:[163,253,100,85]
      const frame=`<rect x="${area[0]}" y="${area[1]}" width="${area[2]}" height="${area[3]}" fill="none" stroke="#fff" stroke-dasharray="6 6" stroke-width="1.6" vector-effect="non-scaling-stroke"/>`
      return card(image(d.wide[i],box,v+' · '+n,frame+lines+hit+arrow),v+' · '+(i?'long lens':'early view'))
    }).join('')
    answer.innerHTML=`<h2>${n} · ${screw?'screw':'panel landmark'}</h2>
      <p>${screw?'With this screw left out of the local shift':'With this landmark left out of the camera fit'}, the prediction misses it by <b>${selected.error.toFixed(1)} px</b>.</p>
      <p>With all 17 panel landmarks, its unadjusted miss is ${Math.hypot(...selected.read.map((a,i)=>a-selected.prediction[i])).toFixed(1)} px. That is the white cross in J016.</p>`
    caption(plain?'Different views of the same panel':'Gold · '+n+'   /   White cross · main prediction',['J015','J016'])
  }
  function predict(){
    const i=+shifted.value,label=site.value,main=d.predictions[label]
    const f=d.frames.J016
    const at=p=>p.slice(i,i+2)
    const miss=(n,j)=>Math.hypot(...d.predictions[n].point.slice(j,j+2).map((x,k)=>x-f.marks[n][k]))
    const trials=cloud.checked?d.labels.map(n=>d.predictions[n].cloud.map(p=>
      `<circle fill="${n===label?gold:white}" fill-opacity=".24" cx="${p[i]}" cy="${p[i+1]}" r=".62"/>`).join('')).join(''):''
    const lines=d.labels.map(n=>{
      const [x,y]=at(d.predictions[n].point)
      const [a,b]=f.marks[n]
      return stroke(`path d="M${a} ${b}L${x} ${y}"`,aqua,1)+ring([a,b],3.2,aqua,1.5)+cross([x,y],5,n===label?gold:white)
    }).join('')
    plot.innerHTML=card(image(f.src,f.bounds,'J016 · predicted centres and measured positions',trials+lines),
      i?'J016 · adjusted using the screws':'J016 · from the camera fit alone')
    answer.innerHTML=`<h2>Distance from hand reading</h2>
      <table><thead><tr><th>Mark</th><th>First</th><th>Shifted</th></tr></thead>
      <tbody>${d.labels.map(n=>`<tr class="${n===label?'late-active':''}"><td>${n}</td><td>${miss(n,0).toFixed(2)} px</td><td>${miss(n,2).toFixed(2)} px</td></tr>`).join('')}</tbody></table>
      <p>The first prediction for ${label} lies ${main.beyond.toFixed(1)} px beyond the region enclosed by the 17 landmarks. Small camera errors can grow outside that region.</p>`
    caption(plain?'J016 · no overlay':'Cross · prediction   /   Cyan circle · hand reading',['J016'])
  }
  function pixels(){
    const s=blur.value,t=level.value
    const green=d.masks[s+'-green-'+t],dark=d.masks[s+'-dark-100']
    const [l,top,r,b]=d.box
    const marks=(groups,col)=>groups.map(group=>{
      const path=colourBoundary(group.lines).map(([p,q])=>'M'+p+'L'+q).join('')
      return stroke('path d="'+path+'"',col,1.35)
    }).join('')
    plot.innerHTML=card(image(d.shots[s],[l,top,r-l,b-top],'J016 · '+green.length+' green groups',
      marks(dark,gold)+marks(green,aqua)),+s?'J016 · added blur, σ '+s+' px':'J016 · original pixels')
    const sizes=groups=>groups.length?groups.map(p=>p.count+' px').join(' and '):'none'
    const bars=d.blur.map(u=>{
      const arr=d.masks[u+'-green-'+t]
      const value=arr.reduce((total,r)=>total+r.count,0)
      const width=value/220*100
      return `<button class="late-row" data-l-sigma="${u}" aria-pressed="${s===String(u)}">
        <span>${u===0?'None':'σ '+u}</span><span class="late-track"><i style="width:${width}%"></i></span>
        <span>${value} px</span></button>`
    }).join('')
    answer.innerHTML=`<h2>Retained groups</h2>
      <p data-l-count><b>Green</b> &nbsp; ${sizes(green)}<br><b>Dark</b> &nbsp; ${sizes(dark)}</p>
      <p>Green pixels remaining as blur increases</p><div class="late-bars" role="group" aria-label="Added blur in pixels">${bars}</div>
      <p>Pixels close together share colour information. The counts measure image area.</p>`
    for(const row of $$('[data-l-sigma]',answer))row.onclick=()=>{
      const u=row.dataset.lSigma
      blur.value=u
      draw()
      $('[data-l-sigma="'+u+'"]',answer).focus({preventScroll:true})
    }
    caption(plain?'No outlines · blur setting still applies':'Cyan · green groups   /   Gold · dark groups',['J016'])
  }
  function draw(){
    plot.className='late-plot late-'+mode
    for(const btn of $$('[data-l-tab]'))btn.setAttribute('aria-pressed',String(btn.dataset.lTab===mode))
    for(const el of $$('[data-l-show]'))el.hidden=!el.dataset.lShow.split(' ').includes(mode)
    toggle.textContent=plain?'Show lines':'Hide lines'
    const draws={photos:pair,all:grid,match:landmarks,predict,pixels}
    draws[mode]()
    for(const [i,svg] of $$('svg',plot).entries()){
      if(mode==='match'){
        const pos=Object.fromEntries(Object.entries(d.match).map(([n,a])=>[n,i?a.read:a.early]))
        pick(svg,pos,tie,38)
      }else if(mode==='photos'||mode==='predict'){
        const f=d.frames[mode==='predict'||i?'J016':photo.value]
        pick(svg,f.marks,site,f.bounds[2]*.17)
      }
    }
  }
  function show(tab){
    mode=tab
    draw()
    $('[data-l-tab="'+tab+'"]').focus({preventScroll:true})
  }
  for(const btn of $$('[data-l-tab]'))btn.onclick=()=>show(btn.dataset.lTab)
  for(const el of [site,photo,tie,level,blur,shifted,cloud])el.onchange=draw
  toggle.onclick=()=>{plain=!plain;draw()}
  draw()
}
