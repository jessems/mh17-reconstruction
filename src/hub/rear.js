// Local camera geometry for the panel only. The units are arbitrary, with
// equal scale on all three axes. The polygons are observed parts of one
// face of the post. They do not stand for the full surface of the post.
function rearSection(rear,view){
  const {cameras,spec,surface}=rear
  const {R:[rotation],centre:[u,v],f,k}=cameras[view]
  if(k!==0)throw Error('The main viewing model needs an undistorted camera')
  const camera=surface.eyes[spec.rear.indexOf(view)]
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
  const d=dot(surface.normal,surface.centre.map((x,i)=>x-camera[i]))
  return spec.post_interiors[view].map(([x,y])=>{
    const ray=camera.map((_,j)=>(x-u)/f*rotation[0][j]+(y-v)/f*rotation[1][j]+rotation[2][j])
    return camera.map((c,i)=>c+d/dot(surface.normal,ray)*ray[i])
  })
}

function rearHull(list){
  const turn=([x,y],[u,v],[a,b])=>(u-x)*(b-y)-(v-y)*(a-x)
  const sorted=[...list].sort((a,b)=>a[0]-b[0]||a[1]-b[1])
  const part=rows=>{
    const stack=[]
    for(const p of rows){
      while(stack.length>=2&&turn(stack.at(-2),stack.at(-1),p)<=0)stack.pop()
      stack.push(p)
    }
    return stack.slice(0,-1)
  }
  return [...part(sorted),...part(sorted.reverse())]
}

function rearControls(){
  const {names}=D.rear
  return `<div class="field-tools rim-tools rear-tools">
    <div class="field-settings" data-rear-choice>
      <label>Site or detail<select data-rear-site>
        <optgroup label="17 outlined sites">${names.map(n=>`<option>${esc(n)}</option>`).join('')}</optgroup>
        <optgroup label="Details in the same photos">
          <option value="U">T02 · upper corner</option><option value="G">T02 · green corner</option>
          <option value="D">T02 · round detail</option><option value="T">T01 · green tip</option>
        </optgroup>
      </select></label>
      <label>Rear camera<select data-rear-view><option>J075</option><option>J058</option></select></label>
    </div>
    <div data-rear-rotation hidden>
      <label for="rear-turn">Turn <output for="rear-turn"></output></label>
      <input id="rear-turn" type="range" min="-180" max="180" value="-48">
      <label for="rear-angle">Tilt <output for="rear-angle"></output></label>
      <input id="rear-angle" type="range" min="-90" max="90" value="20">
      <button class="link" data-rear-reset>Reset view</button>
    </div>
    <div data-rear-texture hidden>
      <label>Matching rule<select data-post-trial>
        <option value="native-80">Main · 0.80</option>
        <option value="native-70">Stricter · 0.70</option>
        <option value="half-80">Half size · 0.80</option>
        <option value="native-90">Looser · 0.90 · failed</option>
        <option value="reuse-90">Try the main map on 0.90</option>
      </select></label>
      <label for="post-point">Position <output for="post-point"></output></label>
      <input type="range" min="1" max="46" value="12" id="post-point">
    </div>
    <div data-rear-reading></div>
    <details><summary>What do these checks establish?</summary>
      <p>We fitted five front views, then placed the two rear cameras with 15 candidate matches. The 17 sites had no say in the rear fits. The grey dots in 3D locate those sites on the photographed part.</p>
      <p>Each site has four ways of choosing a centre and 51 choices of camera fit. The four small details use just one reading each. Repetitions of a fit share photographs and may give identical positions.</p>
      <p>We also tried leaving out each reference and predicting where it should be. The biggest miss is a comparison for scale. It cannot bound errors farther away.</p>
      <p>Outside the cyan area, other obstructions are possible. No mark on the back of the sheet is identified by a prediction.</p>
      <p><a href="#/study/rear">Procedure and alternatives</a> · <a href="#/reproduce/rear">Repeat the analysis</a></p>
    </details>
    <p data-rear-locate></p>
  </div>`
}

function bindRear(first){
  page.classList.add('rim-page','rear-page')
  const r=D.rear, spec=r.spec, site=$('[data-rear-site]'), camera=$('[data-rear-view]')
  const yaw=$('#rear-turn'),angle=$('#rear-angle'),point=$('#post-point'),rule=$('[data-post-trial]')
  const gold='#ffdc59',aqua='#59f6e8',pink='#ffb0de',grey='#c6d3d9',dark='#11191f'
  const num=(x,n=1)=>Number(x).toFixed(n)
  const credit=ids=>ids.map(id=>{
    const rec=D.catalogue.albums.find(p=>p.id===id)
    return `<a href="${esc(rec.url)}" target="_blank" rel="noopener">${id}</a>`
  }).join(' / ')+' · Jeroen Akkermans · <a href="https://creativecommons.org/licenses/by-nc-sa/2.0/" target="_blank" rel="noopener">CC BY-NC-SA 2.0</a> · crops and overlays'
  const originalTitle=column.querySelector('.story > h1').textContent
  const originalText=column.querySelector('.story > .text').innerHTML
  site.value=Object.hasOwn(r.src,first)?first:'T02'
  let mode='rear',wide=false,links=false,hide=false,previousSite='T02'
  viewer.innerHTML=`<div class="field-head layer-bar rim-bar">
    <div role="group" aria-label="What to inspect">
      <button data-rear-mode="front">Front</button><button data-rear-mode="rear">From behind</button>
      <button data-rear-mode="space">In 3D</button><button data-rear-mode="post">Check post</button>
    </div>
    <div role="group" aria-label="Overlays" data-rear-toggles>
      <button data-rear-wide>Whole photo</button><button data-rear-links>Landmarks</button>
      <button data-rear-hide>Hide lines</button>
    </div></div>
    <div class="rear-plot"></div>
    <div class="rim-credit"><div data-rear-key></div><div data-rim-source></div></div>`
  const plot=$('.rear-plot'),info=$('[data-rear-reading]'),key=$('[data-rear-key]'),source=$('[data-rim-source]',viewer)
  function picture(name,v,p){
    const isBack=mode==='rear',view=isBack?v:'J012'
    const target=isBack?[+p.x,+p.y]:r.src[name]
    const [x,y]=target
    // Leave enough of the surroundings visible to recognise the post.
    const width=wide?1024:isBack?490:230
    const height=wide?576:isBack?330:165
    const left=Math.max(0,Math.min(1024-width,x-width*(isBack?.37:.5)))
    const top=Math.max(0,Math.min(576-height,y-height/2))
    const box=[left,top,width,height]
    const u=Math.max(width/Math.max(1,plot.clientWidth),height/Math.max(1,plot.clientHeight))
    const list=pts=>pts.map(q=>q.join(',')).join(' ')
    const line=(pt,p2,c,w=1.6)=>`<line x1="${pt[0]}" y1="${pt[1]}" x2="${p2[0]}" y2="${p2[1]}" stroke="${c}" stroke-width="${u*w}"/>`
    const spot=([a,b],c,d=3)=>`<circle cx="${a}" cy="${b}" r="${d*u}" fill="${c}" stroke="${dark}" stroke-width="${u}"/>`
    const title=(a,b,label,c,anchor='start')=>`<text x="${a}" y="${b}" fill="${c}" font-size="${u*15}" font-weight="bold" stroke="${dark}" stroke-width="${3*u}" text-anchor="${anchor}" paint-order="stroke">${esc(label)}</text>`
    const marks=[]
    if(isBack){
      marks.push(`<polygon data-post-area points="${list(spec.post_interiors[v])}" fill="${aqua}" fill-opacity=".1" stroke="${aqua}" stroke-width="${u*1.65}"/>`)
      if(!links){
        // Do not use opacity to suggest probabilities. Identical trials overlap.
        marks.push(`<g data-rear-cloud fill="#fff8db" stroke="#423714" stroke-width="${.4*u}">${p.cloud.map(([a,b])=>`<circle cx="${a}" cy="${b}" r="${u*1.65}"/>`).join('')}</g>`)
        if(wide)for(const n of r.names.filter(k=>k!==name)){
          const t=r.table[v][n]
          marks.push(spot([+t.x,+t.y],grey))
        }
      }
    }else if(r.outlines[name]&&!links){
      for(const [i,line] of r.outlines[name].entries())marks.push(`<polygon data-rear-edge points="${list(line)}" fill="none" stroke="${i?pink:aqua}" stroke-width="${u*1.8}"/>`)
    }
    if(links){
      const choices=(isBack?r.links.filter(t=>t.view===v):r.frontLinks)
      const at=t=>isBack?[+t.observed_x,+t.observed_y]:[+t.x,+t.y]
      const anchors=choices.filter(t=>(t.point||t.name)!==spec.holdout).map(at)
      const fold=choices.find(t=>(t.point||t.name)===spec.holdout)
      const q=at(fold)
      marks.push(`<polygon data-rear-hull points="${list(rearHull(anchors))}" fill="#e9eeff" fill-opacity=".13" stroke="white" stroke-width="${u*1.3}" stroke-dasharray="${5*u} ${4*u}"/>`,...anchors.map(t=>spot(t,'white',3.5)))
      if(isBack)marks.push(line(q,[+fold.x,+fold.y],pink,2.5),spot([+fold.x,+fold.y],dark,4))
      marks.push(spot(q,pink,4.5),title(q[0],q[1]-10*u,'Fold',pink,'middle'))
    }
    for(const [c,w] of [[dark,5],[gold,2.5]])marks.push(
      line([x-u*10,y],[x+u*10,y],c,w),line([x,y-u*10],[x,y+u*10],c,w))
    const right=x<left+.8*width
    marks.push(title(x+(right?14:-14)*u,y+5*u,name,gold,right?'start':'end'))
    plot.innerHTML=`<svg role="img" aria-label="${view} · ${esc(name)} ${isBack?'predicted location':'front reading'}" viewBox="${box.join(' ')}">
      <image width="1024" height="576" href="${r.photos[view]}"/>
      <defs><clipPath id="rear-photo-frame"><rect width="1024" height="576"/></clipPath></defs>
      <g clip-path="url(#rear-photo-frame)">${hide?'':marks.join('')}</g></svg>`
    key.textContent=hide?'Original photo without overlays':links?
      'White · landmarks used   /   Pink · withheld fold':isBack?
      'Gold · prediction   /   Small dots · alternatives   /   Cyan · post':
      r.outlines[name]?'Gold · centre A   /   Cyan and pink · two readings':'Gold · measured detail'
    source.innerHTML=credit([view])
    const tip=isBack&&links?r.checks.find(q=>q.view===v&&q.point==='fold'):null
    if(tip)info.innerHTML=`<p>The withheld fold misses by <strong>${num(tip.error_px)} px</strong> in ${v}. This prediction for ${esc(name)} is ${num(Math.abs(p.outside_hull_px))} px ${p.outside_hull_px>0?'outside':'inside'} the boundary of the 15 landmarks.</p><p>Extrapolating beyond them can magnify errors.</p>`
    else if(!isBack)info.innerHTML=`<p>In J012 the selected ${r.names.includes(name)?'centre':'detail'} is at (${num(x)}, ${num(y)}). Each working image is 1,024 pixels wide.</p><p>Choose <b>From behind</b> to see where the fitted cameras put it.</p>`
    else {
      const what=p.main==='post'?'inside the marked post area':p.main==='off frame'?'outside the photograph':'outside the marked area'
      const caution=p.main!=='post'?'The area beyond this outline may contain other obstructions.':
        +p.stress_clearance_px>0?'The smallest margin exceeds the largest miss by '+num(p.stress_clearance_px)+' px. The prediction is '+num(p.outside_hull_px,0)+' px beyond the landmarks, so the actual error could be larger.':
        'Some placements fall closer to the boundary than our largest landmark miss. The obstruction is uncertain here.'
      info.innerHTML=`<p>The main prediction for <b>${esc(name)}</b> falls ${what}.</p>
        <table aria-label="Photograph checks"><tbody>
          <tr><th>Inside the marked area</th><td>${p.post} of ${p.n}</td></tr>
          <tr><th>Outside the frame</th><td>${p.off} of ${p.n}</td></tr>
          ${+p.smallest_margin>=0?`<tr><th>Smallest margin</th><td>${num(p.smallest_margin)} px</td></tr>`:''}
          <tr><th>Largest landmark miss</th><td>${num(p.max_stress_px)} px</td></tr>
        </tbody></table>
        <p>${caution}</p>`
    }
  }

  function texture(){
    const {matches,result}=r.detail[rule.value]
    const j=+point.value-1
    $('[for=post-point] output').textContent=(j+1)+' of '+matches.length
    const panels=spec.rear.map((view,i)=>{
      const [left,top,end,bottom]=spec.texture[view].ltrb
      const [x,y]=[matches[j][2*i]*4.5,matches[j][2*i+1]*4.5]
      // Keep the two selected positions level even at the edge of a crop.
      // Only magnify the native pixels. Neither photograph is warped.
      const side=i?88:130
      const box=wide?[left,top,end-left,bottom-top]:[x-side/2,y-side/2,side,side]
      const u=(wide?end-left:side)/260
      const dots=wide?matches.map(pt=>`<circle cx="${pt[2*i]*4.5}" cy="${pt[2*i+1]*4.5}" r="${u*2.5}" fill="${aqua}"/>`).join(''):''
      return `<div class="rim-image"><svg role="img" aria-label="${view} · post match ${j+1}" viewBox="${box.join(' ')}" ${wide?'':'style="aspect-ratio:1;max-height:100%;max-width:100%;margin:auto"'}>
        <image x="${left}" y="${top}" width="${end-left}" height="${bottom-top}" href="${r.post[view]}"/>
        ${hide?'':dots+`<circle cx="${x}" cy="${y}" r="${14*u}" fill="none" stroke="#071317" stroke-width="${4*u}"/><circle cx="${x}" cy="${y}" r="${14*u}" fill="none" stroke="${gold}" stroke-width="${2*u}"/>`}
        </svg><div>${view} · largest miss ${num(result[i].max_px,2)} px</div></div>`
    })
    plot.innerHTML=panels.join('')
    const a=result[0]
    const why=rule.value==='native-90'?'The loose search fails. A few unrelated positions can fit a single map but still disagree badly with the camera geometry.':
      rule.value==='reuse-90'?'The main map, unchanged, finds more matches in the same loose set. We tried this after spotting the failed fit.':
      'Several descriptors can refer to the same position. We use each position once to estimate the plane of this face of the post.'
    info.innerHTML=`<p>${a.matches} of ${a.candidates} candidates fit at <strong>${a.positions} distinct positions</strong>.</p>
      <p>${why}</p><p>The misses below the photos use images 1,024 pixels wide. ${wide?'The dots mark the selected pairs.':'The two details span 130 and 88 original pixels. Look for the same pattern of pits. Grass in front can shift between views.'}</p>`
    source.innerHTML=credit(spec.rear)
    key.textContent=hide?'Greyscale without overlays':'Gold rings · a proposed match on the post'
  }

  function diagram(name,v,p){
    const w=Math.max(260,plot.clientWidth),h=Math.max(120,plot.clientHeight)
    const a=Number(yaw.value)*Math.PI/180,t=Number(angle.value)*Math.PI/180
    $('[for=rear-turn] output').textContent=yaw.value+'°'
    $('[for=rear-angle] output').textContent=angle.value+'°'
    const project=([x,y,z])=>{
      const u=x*Math.cos(a)+z*Math.sin(a),d=z*Math.cos(a)-x*Math.sin(a)
      return [u,y*Math.cos(t)-d*Math.sin(t)]
    }
    const cameras=r.surface.eyes,edges=spec.rear.map(id=>rearSection(r,id))
    const extent=[...cameras,...edges.flat(),...Object.values(r.xyz)].map(project)
    const limits=[0,1].map(i=>{
      const x=extent.map(p=>p[i])
      return [Math.min(...x),Math.max(...x)]
    })
    const centre=limits.map(([x,y])=>(x+y)/2)
    const scale=Math.min((w-(w<450?86:132))/(limits[0][1]-limits[0][0]),
        (h-62)/(limits[1][1]-limits[1][0]))
    const at=point=>project(point).map((q,i)=>(q-centre[i])*scale+(i?h:w)/2)
    const poly=points=>points.map(p=>at(p).join(',')).join(' ')
    const section=(a,b,s)=>a.map((x,i)=>x+(b[i]-x)*s)
    const line=(p,q,color,width=1,dash='')=>{
      const [x,y]=at(p),[u,z]=at(q)
      return `<line x1="${x}" y1="${y}" x2="${u}" y2="${z}" stroke="${color}" stroke-width="${width}" stroke-dasharray="${dash}"/>`
    }
    const dot=(p,color,d=4)=>{
      const [x,y]=at(p)
      return `<circle cx="${x}" cy="${y}" r="${d}" fill="${color}" stroke="#0e1317" stroke-width="1.6"/>`
    }
    const tag=(p,label,color,dy=-13)=>{
      const [x,y]=at(p)
      return `<text x="${x}" y="${y+dy}" font-size="${w<450?13:16}" text-anchor="middle" font-weight="bold" fill="${color}" stroke="${dark}" stroke-width="4" paint-order="stroke">${esc(label)}</text>`
    }
    const target=r.xyz[name],active=spec.rear.indexOf(v),eye=cameras[active]
    const hit=section(eye,target,p.fraction)
    const covered=p.main==='post'&&p.fraction>0&&p.fraction<1
    const out=[]
    // Only draw the observed patches, never an invented extent for the post.
    for(const i of [1-active,active]){
      const patch=edges[i],color=i===active?aqua:'#73a4a7'
      out.push(`<polygon data-rear-patch points="${poly(patch)}" fill="${color}" fill-opacity="${i===active?.25:.07}" stroke="${color}" stroke-width="1.5"/>`)
      for(let j=1;j<=4;j++)out.push(line(section(patch[0],patch[1],j/5),section(patch[3],patch[2],j/5),color,.55))
    }
    for(const n of r.names)if(n!==name)out.push(dot(r.xyz[n],grey,3.5))
    out.push(line(cameras[1-active],target,'#7e919b',1.25,'4 5'))
    if(covered){
      out.push(line(eye,hit,gold,2.7),line(hit,target,gold,2,'5 6'),dot(hit,aqua,6))
    }else out.push(line(eye,target,gold,2.3,'7 4'))
    for(const [i,c] of cameras.entries()){
      const col=i===active?gold:grey
      out.push(dot(c,col,5.5),tag(c,spec.rear[i],col,at(c)[1]<h/2?-13:23))
    }
    const upper=edges.flat().sort((p,q)=>at(p)[1]-at(q)[1])[0]
    out.push(tag(upper,'Post',aqua,-11),dot(target,gold,6),tag(target,name,gold,at(target)[1]<h/2?-15:24))
    plot.innerHTML=`<svg role="img" aria-label="The two rear cameras, the measured areas of the post and the predicted position of ${esc(name)}" viewBox="0 0 ${w} ${h}">${out.join('')}</svg>`
    key.textContent=covered?'Gold · sightline to the post   /   Dashed · continuation to the site':'Dashed · predicted sightline   /   Cyan · measured area of the post'
    source.textContent='Drag to rotate · local 3D fit · equal scale on all axes'
    info.innerHTML=covered?
       `<p>The fitted post face meets the line from ${v} to ${esc(name)} at <b>${num(p.fraction*100)}%</b> of the distance. This uses the main fit.</p>
       <div class="rear-distance"><div style="width:${100*p.fraction}%"></div></div>
       <div class="rear-scale"><span>${v}</span><span>${esc(name)}</span></div>
       <p>We can test which comes first along the line without knowing the distance in metres.</p>`:
       `<p>The main projection falls outside the marked area in ${v}. Extending the plane beyond the visible patch cannot establish that the post blocks this site. Other obstructions may still lie in the way.</p>`
  }

  function draw(){
    const v=camera.value,name=site.value,p=r.table[v][name]
    const context=column.querySelector('.story > .text')
    const title=column.querySelector('.story > h1')
    if(name!==previousSite&&name!=='T02'){
      title.textContent='Where would '+name+' appear from behind?'
      context.innerHTML=`<p>Choose <strong>Front</strong> to inspect the image reading. <strong>From behind</strong> shows the predicted location in each rear photograph.</p>
       <p>The cyan outline lies on the concrete post. Other parts of the scene may also block the view. A gold cross cannot identify a corresponding mark on the back.</p>
       <p><a href="#/study/rear">How to test the sightline</a> · <a href="#/story/rear">Return to T02</a></p>`
    }else if(name!==previousSite){title.textContent=originalTitle;context.innerHTML=originalText}
    previousSite=name
    const close=mode==='post', space=mode==='space', photo=!close&&!space
    for(const b of $$('[data-rear-mode]'))b.setAttribute('aria-pressed',String(mode===b.dataset.rearMode))
    $('[data-rear-choice]').hidden=close
    $('[data-rear-texture]').hidden=!close
    $('[data-rear-rotation]').hidden=!space
    $('[data-rear-toggles]').hidden=space
    $('[data-rear-wide]').textContent=wide?'Detail':close?'Full crops':'Whole photo'
    $('[data-rear-links]').hidden=!photo
    $('[data-rear-links]').setAttribute('aria-pressed',String(links))
    $('[data-rear-hide]').textContent=hide?'Show marks':'Hide marks'
    camera.disabled=mode==='front'
    plot.classList.toggle('texture',close)
    plot.classList.toggle('space',space)
    if(space)diagram(name,v,p)
    else if(close)texture()
    else picture(name,v,p)
    const id={U:'T02',G:'T02',D:'T02',T:'T01'}[name]||name
    $('[data-rear-locate]').innerHTML=close?'':`<a href="#/openings/${encodeURIComponent(id)}">Find ${esc(id)} on the aircraft</a>`
  }
  function switchMode(next){
    mode=next;hide=false;wide=false;links=false
    draw()
  }
  for(const b of $$('[data-rear-mode]'))b.onclick=()=>switchMode(b.dataset.rearMode)
  $('[data-rear-wide]').onclick=()=>{wide=!wide;if(!wide)links=false;draw()}
  $('[data-rear-links]').onclick=()=>{links=!links;wide=links;hide=false;draw()}
  $('[data-rear-hide]').onclick=()=>{hide=!hide;draw()}
  $('[data-rear-reset]').onclick=()=>{yaw.value=-48;angle.value=20;draw()}
  rule.onchange=()=>{point.max=r.detail[rule.value].matches.length;point.value=Math.ceil(+point.max/2);draw()}
  yaw.oninput=angle.oninput=point.oninput=draw
  camera.onchange=draw
  site.onchange=()=>{
    history.replaceState(null,'','#/story/rear/'+encodeURIComponent(site.value))
    draw()
  }
  let drag=null
  plot.onpointerdown=e=>{
    if(mode!=='space'||e.button!==0)return
    drag={u:e.clientX,v:e.clientY,x:+yaw.value,y:+angle.value}
    plot.setPointerCapture(e.pointerId)
  }
  plot.onpointermove=e=>{
    if(!drag||mode!=='space')return
    const dx=(e.clientX-drag.u)*200/plot.clientWidth
    yaw.value=((drag.x+dx+540)%360+360)%360-180
    angle.value=drag.y+(e.clientY-drag.v)*150/plot.clientHeight
    draw()
  }
  plot.onlostpointercapture=()=>{drag=null}
  draw()
  const resize=new ResizeObserver(()=>{if(plot.isConnected)draw();else resize.disconnect()})
  resize.observe(plot)
}
