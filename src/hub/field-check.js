// Compare three unwarped crops. A shift is in the reference photograph's
// pixel grid. We project the test pattern, never resample the displayed photos.
function fieldControls() {
  return `<div class="field-tools corner-tools">
    <div class="field-settings">
      <label>Align using<select data-field-fit>
        <option value="base">13 landmarks</option>
        <option value="drop-t4">Leave out the lower right</option>
        <option value="sill-and-nearby">Sill and nearby marks</option>
        <option value="affine">13 landmarks · affine</option>
      </select></label>
      <label>Dark below<select data-field-level>${D.field.design.darkRange.map(n => `<option${n===D.field.design.dark?' selected':''}>${n}</option>`).join('')}</select></label>
    </div>
    <table aria-label="Fraction of the three patches landing on dark pixels"><thead><tr><th>In the field</th><th>Upper</th><th>Lower</th><th>Slot</th></tr></thead>
      <tbody data-shares></tbody></table>
    <div class="field-move">
      <div><canvas data-heat tabindex="0" role="img" aria-label="Placement scores. Brighter means better. Click or use the arrow keys to move the pattern in one-pixel steps."></canvas></div>
      <div><span data-field-step></span><strong data-minimum></strong>
        <button class="link" data-nudge>Best shift</button> · <button class="link" data-unshift>Reset</button></div>
    </div>
    <p data-field-rank></p>
    <p data-field-limit></p>
    <details><summary>How to read this test</summary>
      <p>Gold outlines follow the three green patches. The same outlines appear in both July photographs at positions predicted by the landmarks. Cyan shows where they land on dark pixels. Hide the colours to check the underlying detail.</p>
      <p>Move the pattern on the small map with a tap or arrow keys. Brighter positions score better. The score is the lowest of the six percentages above. The white cross marks the original prediction. Shifts use pixels in the green-background photo.</p>
      <p>All three images show the same part. Repeating the match gives evidence for its appearance before display. These are dependent observations. The placement count cannot give a probability of a cause.</p>
    </details>
  </div>`
}

// Keep this calculation independent of the Python table of placement scores.
// The samples are the floor of the transferred luma, before applying a cutoff.
function fieldGrid(data, key, threshold) {
  const [x0,y0,x1,y1] = data.design.box, stride = x1-x0
  const pixels = [[],[],[]], ids = ['upper','lower','slot']
  let right=x1, bottom=y1
  for (const {island,x,xEnd,y} of data.rows) {
    right = Math.min(right, x1-1-xEnd)
    bottom = Math.min(bottom, y1-1-y)
    for (let i=x; i<=xEnd; i++) pixels[ids.indexOf(island)].push([i,y,(y-y0)*stride+i-x0])
  }
  const left = x0-Math.min(...data.rows.map(r=>r.x))
  const top = y0-Math.min(...data.rows.map(r=>r.y))
  const cols = right-left+1, rows = bottom-top+1
  const decode = v => Uint8Array.from(atob(data.fits[key].samples[v]), c => c.charCodeAt(0))
  const samples = [decode('C'), decode('J')], table = []
  let best
  for (let y=top;y<=bottom;y++) for (let x=left;x<=right;x++) {
    const shift = y*stride+x, hits=[]
    for (const photo of samples) for (const points of pixels) {
      let n=0
      for (let i=0;i<points.length;i++) if (photo[points[i][2]+shift]<threshold) n++
      hits.push(n)
    }
    const shares=hits.map((h,i)=>h/pixels[i%3].length)
    const row={x,y,hits,shares,score:Math.min(...shares)}
    if (!best || row.score>best.score) best=row
    table.push(row)
  }
  const at = (x,y) => table[(y-top)*cols+x-left]
  return {table, left, right, top, bottom, rows, cols, best, at, pixels, samples, stride}
}

function bindField() {
  page.classList.add('field-page')
  const data=D.field, tools=$('.field-tools',column), ui=s=>$(s,tools)
  const fit=ui('[data-field-fit]'), level=ui('[data-field-level]'), heat=ui('[data-heat]')
  const labels={B:'Green background · DSB, p. 79', C:'Field · Bülent Kılıç / AFP', J:'Field · Jeroen Akkermans'}
  let grid, x=0, y=0, photo='B', bare=false, context=false
  viewer.innerHTML=`<div class="field-head">
    <button type="button" data-context>Show landmarks</button><button type="button" data-bare-field>Hide overlay</button>
    </div><div class="field-pictures">${Object.keys(labels).map(v=>`<button class="field-photo" data-enlarge="${v}" aria-label="Enlarge ${labels[v]}">
    <svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${labels[v]}"><image href="${data.photos[v]}"/><g></g></svg><span>${labels[v]}</span></button>`).join('')}</div>
    <div class="field-foot"></div>`
  const pics=$$('.field-photo',viewer), ctxButton=$('[data-context]',viewer), bareButton=$('[data-bare-field]',viewer)
  const pct=n=>(100*n).toFixed(1)+'%', signed=n=>n>0?'+'+n:String(n).replace('-','−')
  const localProject=v=>{
    if(v==='B')return (x,y)=>[x,y]
    const [a,b,c]=data.fits[fit.value].maps[v]
    return (x,y)=>{
      const n=c[0]*x+c[1]*y+c[2]
      return [(a[0]*x+a[1]*y+a[2])/n,(b[0]*x+b[1]*y+b[2])/n]
    }
  }
  // Make closed edges from the unshifted pixels without rounding the transfer.
  function outline(points,project) {
    const seen = new Set(points.map(([x,y])=>x+10000*y))
    const result=[]
    for (const [i,j] of points) {
      const p=i+x, q=j+y
      for (const [dx,dy] of [[0,-1],[1,0],[0,1],[-1,0]]) {
        if (seen.has((i+dx)+10000*(j+dy))) continue
        result.push('M'+project(p+(dx+dy)/2,q+(dy-dx)/2)+'L'+project(p+(dx-dy)/2,q+(dy+dx)/2))
      }
    }
    return result.join('')
  }
  function overlay(v,project) {
    if(bare)return ''
    const [bx,by,ex,ey]=data.design.box
    if(context){
      const corners=[[bx,by],[ex,by],[ex,ey],[bx,ey]].map(p=>project(...p))
      const anchors = Object.entries(data.anchors).filter(([id])=>data.fits[fit.value].used.includes(id)||id==='t4')
      return `<polygon points="${corners.join(' ')}" fill="none" stroke="#ffcf46" stroke-width="1.1" stroke-dasharray="4 3"/>`+anchors.map(([id,a])=>{
        const [i,j]=a.points[v],gold=id==='t4',r=v==='B'?5:8
        return `<g transform="translate(${i} ${j})"><circle r="${r}" stroke="#0c141c" fill="none" stroke-width="${r*.48}"/><circle r="${r}" stroke="${gold?'#ffcf46':'#4bffff'}" fill="none" stroke-width="${r*.25}" ${gold&&!data.fits[fit.value].used.includes(id)?'stroke-dasharray="2 2"':''}/><text y="${-r*1.3}" font-size="${r*1.9}" fill="#fff" text-anchor="middle" stroke="#111" stroke-width="${r*.45}" paint-order="stroke">${id}</text></g>`
      }).join('')
    }
    const offset=y*grid.stride+x
    const paths=grid.pixels.map(points=>outline(points,project)).join('')
    const mask=v==='B'?'':grid.pixels.flat().filter(p=>grid.samples[v==='C'?0:1][p[2]+offset]<+level.value).map(([i,j])=>{
      const a=i+x-.5,b=j+y-.5
      return 'M'+project(a,b)+'L'+project(a+1,b)+'L'+project(a+1,b+1)+'L'+project(a,b+1)+'Z'
    }).join('')
    return `<path d="${mask}" fill="#4bffff" opacity=".62"/><path d="${paths}" stroke="#17120b" stroke-width="1.18" fill="none" stroke-linecap="round"/><path d="${paths}" stroke="#ffcf46" stroke-width=".69" fill="none" stroke-linecap="round"/>`
  }
  function drawPhotos() {
    const [bx,by,ex,ey]=data.design.box
    for(const button of pics){
      const v=button.dataset.enlarge,svg=$('svg',button),img=$('image',svg),project=localProject(v)
      button.classList.toggle('large',v===photo)
      button.setAttribute('aria-pressed',String(v===photo))
      const [ox,oy,tx,ty]=data.design.viewerBoxes[v]
      for(const [k,n] of Object.entries({x:ox-.5,y:oy-.5,width:tx-ox,height:ty-oy}))img.setAttribute(k,n)
      const corners=[[bx,by],[ex,by],[ex,ey],[bx,ey]].map(p=>project(...p))
      const xs=corners.map(p=>p[0]),ys=corners.map(p=>p[1])
      const w=Math.max(...xs)-Math.min(...xs),h=Math.max(...ys)-Math.min(...ys)
      const box=context?[ox-.5,oy-.5,tx-ox,ty-oy]:[Math.min(...xs)-4,Math.min(...ys)-3,w+8,h+6]
      svg.setAttribute('viewBox',box.join(' '))
      $('g',svg).innerHTML=overlay(v,project)
    }
    bareButton.textContent=bare?'Show overlay':'Hide overlay'
    ctxButton.textContent=context?'Show patches':'Show landmarks'
    $('.field-foot',viewer).innerHTML=bare?'Original crops · select a photo to enlarge':context?
      '<span>Landmarks</span><span>Lower right t4</span>Dashed if omitted':
      '<span>On dark detail</span><span>Patch outline</span>Select a photo to enlarge'
  }
  function drawHeat() {
    const ctx=heat.getContext('2d'), scale=6
    heat.width=grid.cols*scale
    heat.height=grid.rows*scale
    for(const cell of grid.table){
      const t=Math.sqrt(cell.score)
      ctx.fillStyle=`rgb(${20+215*t},${40+213*t},${55+160*t})`
      ctx.fillRect((cell.x-grid.left)*scale,(cell.y-grid.top)*scale,scale,scale)
    }
    const cx=(.5-grid.left)*scale,cy=(.5-grid.top)*scale
    ctx.strokeStyle='white';ctx.lineWidth=3
    ctx.beginPath();ctx.moveTo(cx-15,cy);ctx.lineTo(cx+15,cy);ctx.moveTo(cx,cy-15);ctx.lineTo(cx,cy+15);ctx.stroke()
    ctx.beginPath();ctx.arc(cx+x*scale,cy+y*scale,12,0,Math.PI*2)
    ctx.lineWidth=8;ctx.strokeStyle='#15191d';ctx.stroke()
    ctx.lineWidth=5;ctx.strokeStyle='#ffcf46';ctx.stroke()
  }
  function draw() {
    const cell=grid.at(x,y)
    ui('[data-field-step]').textContent='Shift ('+signed(x)+', '+signed(y)+') px'
    ui('[data-minimum]').textContent=pct(cell.score)+' minimum'
    ui('[data-shares]').innerHTML=['Kılıç','Akkermans'].map((label,j)=>
      `<tr><th scope="row">${label}</th>${cell.shares.slice(j*3,j*3+3).map((share,i)=>
        `<td class="${share===cell.score?'least':''}" title="${cell.hits[j*3+i]} of ${grid.pixels[i].length}">${pct(share)}</td>`).join('')}</tr>`).join('')
    const matching=grid.table.filter(row=>row.score>=cell.score).length
    ui('[data-field-rank]').textContent=`${matching.toLocaleString('en-US')} of ${grid.table.length.toLocaleString('en-US')} placements score at least this well. ${x||y?'Reset to return to the prediction.':'The pattern here follows the landmarks alone.'}`
    ui('[data-field-limit]').textContent={
      base:'Try leaving out the lower-right landmark. Watch what happens at the slot.',
      'drop-t4':'Without t4 the narrow slot is poorly predicted. A small shift improves the score, but it uses the answer to adjust the fit.',
      'sill-and-nearby':'This check uses the seven sill screws and four nearby surface marks. It shares the same photographs.',
      affine:'The simpler fit allows stretching and shear but keeps parallel lines parallel.'
    }[fit.value]
    drawHeat();drawPhotos()
  }
  function rebuild() {
    x=0;y=0
    grid=fieldGrid(data,fit.value,+level.value)
    draw()
  }
  function move(dx,dy) {
    x=Math.max(grid.left,Math.min(grid.right,dx)); y=Math.max(grid.top,Math.min(grid.bottom,dy))
    context=bare=false
    draw()
  }
  function point(e) {
    const rect=heat.getBoundingClientRect()
    move(grid.left+Math.floor(grid.cols*(e.clientX-rect.left)/rect.width),
         grid.top+Math.floor(grid.rows*(e.clientY-rect.top)/rect.height))
  }
  heat.onpointerdown=e=>{heat.setPointerCapture(e.pointerId);point(e)}
  heat.onpointermove=e=>{if(heat.hasPointerCapture(e.pointerId))point(e)}
  heat.onkeydown=e=>{
    const delta={ArrowRight:[1,0],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowUp:[0,-1]}[e.key]
    if(delta){e.preventDefault();move(x+delta[0],y+delta[1])}
    if(e.key==='Home'){e.preventDefault();move(0,0)}
  }
  fit.onchange=level.onchange=rebuild
  ui('[data-nudge]').onclick=()=>move(grid.best.x,grid.best.y)
  ui('[data-unshift]').onclick=()=>move(0,0)
  ctxButton.onclick=()=>{context=!context;bare=false;drawPhotos()}
  bareButton.onclick=()=>{bare=!bare;drawPhotos()}
  for(const pic of pics)pic.onclick=()=>{photo=pic.dataset.enlarge;drawPhotos()}
  rebuild()
}
