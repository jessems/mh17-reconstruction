// The archived positions are in thousandths of a source pixel. A map uses
// a 100-pixel unit around the first included centre. Return display pixels.
function mapFlat(H,origin,point) {
  const x=(point[0]-origin[0])/100000, y=(point[1]-origin[1])/100000
  const value=k=>H[k]*x+H[k+1]*y+H[k+2]
  return [100*value(0)/value(6),100*value(3)/value(6)]
}

// Smallest axis-aligned square centred at p that touches a line segment.
// The supporting normals are horizontal, vertical and normal to the segment.
function squareMiss(p,edge) {
  let miss=Infinity
  for(let i=1;i<edge.length;i++){
    const [x,y]=edge[i-1],[u,v]=edge[i],dx=u-x,dy=v-y
    const plane=Math.abs((p[0]-x)*dy-(p[1]-y)*dx)/(Math.abs(dx)+Math.abs(dy))
    miss=Math.min(miss,Math.max(plane,Math.min(x,u)-p[0],p[0]-Math.max(x,u),
      Math.min(y,v)-p[1],p[1]-Math.max(y,v)))
  }
  return miss
}

// Outer limit for one point across all allowed fits to the centres. Clip the
// photo rectangle by each verified inequality, including its boundary.
function flatEnvelope(lines,limits,width,height){
  let polygon=[[0,0],[width,0],[width,height],[0,height]]
  lines.forEach(([nx,ny],i)=>{
    const side=([x,y])=>nx*x+ny*y-limits[i]/1000
    const next=[]
    polygon.forEach((a,k)=>{
      const b=polygon[(k+1)%polygon.length],p=side(a),q=side(b)
      if(p<=0)next.push(a)
      if((p>0)!==(q>0))next.push(a.map((x,j)=>x+p/(p-q)*(b[j]-x)))
    })
    polygon=next
  })
  return polygon
}

function perspectiveControls(){
  const {pairs,levels,names,groups}=D.perspective
  return `<div class="field-tools rim-tools flat-tools">
    <div class="field-settings">
      <label>Photo pair<select data-flat-pair>${pairs.map(({start,held},i)=>
        `<option value="${i}" ${start==='J012'&&held==='J015'?'selected':''}>${start} → ${held}</option>`).join('')}</select></label>
      <label>Try a change<select data-flat-case>
        <option value="0">Original readings</option>
        <optgroup label="Change the dark cutoff">${levels.slice(1).map((v,i)=>`<option value="${i+1}">Dark below ${v}</option>`).join('')}</optgroup>
        ${['Leave a mark out','Replace one mark with the middle edge point'].map((title,k)=>
          `<optgroup label="${title}">${names.map((s,i)=>`<option value="${levels.length+k*names.length+i}">${k?'Replace':'Omit'} ${s}</option>`).join('')}</optgroup>`).join('')}
        <optgroup label="Omit several marks">${groups.map((group,i)=>`<option value="${levels.length+2*names.length+i}">${group.title}</option>`).join('')}</optgroup>
      </select></label>
    </div>
    <div data-flat-score></div>
    <label for="flat-station">Edge point <output for="flat-station"></output></label>
    <input type="range" min="0" max="8" value="4" id="flat-station">
    <p data-flat-reading></p>
    <details><summary>How to read the test</summary>
      <p>Imagine copying the marks and edge onto a flat card and tilting the card for the second photograph. Every point must follow the same change of perspective.</p>
      <p>The gold square shows how far a prediction can miss in either direction. A point on the edge may reach any part of the cyan line. A round mark must reach its own centre.</p>
      <p>We searched in steps of 0.1 pixel. The two examples use the first passing allowance. The photos are reused when the order or the readings change.</p>
      <p><a href="#/study/perspective">Read the proof and its limits</a> · <a href="#/reproduce/perspective">Check the numbers</a></p>
    </details>
  </div>`
}

function bindPerspective(){
  page.classList.add('rim-page','perspective-page')
  const {pairs,names,curves,controls:marks,directions}=D.perspective
  const pairInput=$('[data-flat-pair]'), trial=$('[data-flat-case]'), station=$('#flat-station')
  viewer.innerHTML=`<div class="field-head layer-bar rim-bar">
    <div role="group" aria-label="Flat sheet comparison">
      <button data-flat-mode="start">Start photo</button>
      <button data-flat-mode="plain">Fit marks</button>
      <button data-flat-mode="joint">Include edge</button>
    </div>
    <div role="group" aria-label="Image and lines">
      <button data-flat-wide>All marks</button>
      <button data-flat-hide>Hide lines</button>
    </div>
    </div>
    <div class="flat-photo"></div>
    <div class="rim-credit"><div data-flat-key></div><div data-flat-source></div></div>`
  const plot=$('.flat-photo',viewer)
  const xy=([x,y])=>[x/1000,y/1000]
  const num=x=>(x/1000).toFixed(1)
  let mode='plain',wide=false,show=true
  const gold='#ffd642',aqua='#52fff1',pink='#ffb2e2'
  function draw(){
    const row=pairs[+pairInput.value], item=row.cases[+trial.value]
    const {start,held}=row,source=mode==='start',view=source?start:held
    const f=D.rim.frames[view],[width,height]=f.size
    const use=mode==='joint'?item.joint:item.plain
    const t=(mode==='joint'?item.full:item.base)/1000
    const drop=(item.omit||'').split(' ').filter(Boolean)
    const origin=marks[start][names.findIndex(k=>!drop.includes(k))]
    const all=curves[item.level]
    const project=point=>source?xy(point):mapFlat(use.H,origin,point)
    const arc=all[view].edge.map(xy)
    const pts=all[start].points.map(project)
    if(item.solo)station.value=4
    station.disabled=item.solo
    const i=+station.value,q=pts[i],subset=item.solo?[q]:pts
    const base=+trial.value===0
    const range=base&&mode==='plain'&&!wide
    const polygon=range?flatEnvelope(directions,row.limits[i],width,height):[]
    // Keep the crop steady between examples, including the point's square.
    const focus=source?pts:[item.joint,item.plain].flatMap(model=>all[start].points.map(p=>mapFlat(model.H,origin,p)))
    const extent=k=>{
      const values=focus.map(p=>p[k]),lo=Math.min(...values),hi=Math.max(...values)
      return [(lo+hi)/2,hi-lo]
    }
    const [cx,dx]=extent(0), [cy,dy]=extent(1)
    const ratio=Math.max(.6,plot.clientWidth/Math.max(1,plot.clientHeight))
    const margin=Math.max(16,item.full/1000+10)
    const span=Math.max((dx+margin*2)/ratio,dy+margin*2,52)
    const box=wide?[-.5,-.5,width,height]:[cx-span*ratio/2,cy-span/2,span*ratio,span]
    const unit=Math.max(box[2]/Math.max(1,plot.clientWidth),box[3]/Math.max(1,plot.clientHeight))
    const list=p=>p.map(v=>v.join(',')).join(' ')
    const lines=[]
    const dot=(p,r,color)=>`<circle cx="${p[0]}" cy="${p[1]}" r="${unit*r}" fill="${color}" stroke="#172026" stroke-width="${unit*1.5}"/>`
    const square=(p,r,color)=>`<rect x="${p[0]-r}" y="${p[1]-r}" width="${2*r}" height="${2*r}" fill="${color}" fill-opacity=".09" stroke="${color}" stroke-width="${1.8*unit}"/>`
    if(wide)for(let j=0;j<names.length;j++){
      const name=names[j],p=xy(marks[view][j]),z=project(marks[start][j]),omit=drop.includes(name)
      const color=omit?pink:'white'
      if(!source&&!omit)lines.push(square(z,t,gold),dot(z,2.8,gold))
      lines.push(dot(p,3,color),`<text x="${p[0]}" y="${p[1]-11*unit}" font-size="${unit*14}" fill="${color}" stroke="#16242a" stroke-width="${unit*3}" text-anchor="middle" font-weight="700" paint-order="stroke">${name}${omit?' ×':''}</text>`)
    }
    if(range)lines.push(`<polygon data-envelope points="${list(polygon)}" fill="${pink}" fill-opacity=".32" stroke="${pink}" stroke-width="${unit*2}"/>`)
    const trace=(points,color,stroke)=>`<polyline points="${list(points)}" stroke-linejoin="round" fill="none" stroke="${color}" stroke-width="${unit*stroke}"/>`
    lines.push(trace(arc,'#14252f',4.6),trace(arc,aqua,2.35))
    if(!source)lines.push(square(q,t,gold))
    if(!source&&!item.solo)lines.push(trace(pts,'#29251c',3.6),trace(pts,gold,1.7))
    for(const p of subset)lines.push(dot(p,p===q?5:wide?1.9:3.3,gold))
    if(!wide){
      const scale=Math.min(box[2]*.25/width,box[3]*.235/height)
      const left=box[0]+box[2]-width*scale-9*unit,top=box[1]+9*unit
      const stroke=unit/scale
      lines.push(`<g transform="translate(${left} ${top}) scale(${scale})" aria-hidden="true">
        <rect width="${width}" height="${height}" stroke="#15212c" stroke-width="${stroke*4}"/>
        <use href="#flat-original"/>
        <rect width="${width}" height="${height}" fill="none" stroke="white" stroke-width="${stroke}"/>
        <rect x="${box[0]}" y="${box[1]}" width="${box[2]}" height="${box[3]}" fill="none" stroke="${gold}" stroke-width="${stroke*2}"/>
      </g>`)
      const len=10/unit>92?5:10
      lines.push(`<g transform="translate(${box[0]+12*unit},${box[1]+box[3]-12*unit})" fill="white">
        <text y="${-6*unit}" font-size="${13*unit}" stroke="#16242a" stroke-width="${2.5*unit}" paint-order="stroke">${len} px</text>
        <path d="M0 0h${len}" stroke="#14252f" stroke-width="${unit*4}"/>
        <path d="M0 0h${len}" stroke="white" stroke-width="${unit*2}"/></g>`)
    }
    plot.innerHTML=`<svg role="img" aria-label="P10 in ${view}, ${source?'chosen starting points':mode==='plain'?'map fitted to round marks':'map fitted to marks and edge'}" viewBox="${box.join(' ')}">
        <image id="flat-original" x="-.5" y="-.5" width="${width}" height="${height}" href="${f.src}"/>${show?lines.join(''):''}
      </svg>`
    $('[data-flat-key]').innerHTML=show?
      `<b style="color:${aqua}">Measured edge</b> · <b style="color:${gold}">${source?'Selected points':'Prediction'}</b>`+
        (range?` · <b style="color:${pink}">Outer limit for this point</b>`:wide?' · White centres':''):'Native crop without overlays'
    $('[data-flat-source]').innerHTML=`<a target="_blank" rel="noopener" href="${f.source}">${view} · Jeroen Akkermans</a> · <a target="_blank" rel="noopener" href="https://creativecommons.org/licenses/by-nc-sa/2.0/">CC BY-NC-SA 2.0</a>`
    for(const b of $$('[data-flat-mode]'))b.setAttribute('aria-pressed',String(mode===b.dataset.flatMode))
    $('[data-flat-wide]').textContent=wide?'Edge detail':'All marks'
    $('[data-flat-hide]').textContent=show?'Hide lines':'Show lines'
    const bars=[[(13-drop.length)+' marks',item.base,'plain'],[item.solo?'Add one point':'Add the edge',item.full,'joint']]
    $('[data-flat-score]').innerHTML=`<b>Smallest allowance per coordinate</b>${bars.map(([name,d,id])=>
      `<button class="flat-result" data-flat-fit="${id}" aria-pressed="${id===mode}"><span>${name}</span><i style="width:${100*d/item.full}%"></i><strong>${num(d)} px</strong></button>`).join('')}
      ${drop.length>1?`<p>Leaving out ${drop.join(', ')} gives a difference of <b>${num(item.full-item.base)} px</b>. Select <b>All marks</b> to see them crossed out.</p>`:''}
      ${item.solo?`<p>With all 13 ordinary marks the allowance is ${num(row.cases[0].base)} px. Here the middle edge point replaces ${item.omit}.</p>`:''}`
    $('[for=flat-station] output').textContent=(i+1)+' of 9'
    const miss=squareMiss(q,arc)
    $('[data-flat-reading]').innerHTML=source?'These points are measured along the upper boundary. Try <b>Fit marks</b> to move them into the other photograph.':
      `The square extends <b>${t.toFixed(1)} px</b> from the prediction. It ${miss<=t?'reaches':'misses'} the edge. It needs ${miss.toFixed(2)} px in this example.`+
      (range?` Every map that fits the marks this closely puts this point inside the pink outline. Even the best needs at least ${(row.bounds[i]/1000).toFixed(3)} px to reach the line.`:'')
  }
  function setMode(next){mode=next;show=true;draw()}
  viewer.onclick=e=>{
    const b=e.target.closest('button')
    if(!b)return
    if(b.dataset.flatMode)setMode(b.dataset.flatMode)
    if(b.hasAttribute('data-flat-wide')){wide=!wide;draw()}
    if(b.hasAttribute('data-flat-hide')){show=!show;draw()}
  }
  $('[data-flat-score]').onclick=e=>{
    const fit=e.target.closest('[data-flat-fit]')?.dataset.flatFit
    if(fit){setMode(fit);$('[data-flat-fit='+fit+']').focus({preventScroll:true})}
  }
  pairInput.onchange=trial.onchange=station.oninput=()=>{show=true;draw()}
  draw()
  const observer=new ResizeObserver(()=>{if(plot.isConnected)draw();else observer.disconnect()})
  observer.observe(plot)
}
