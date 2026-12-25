let tracking=true,selectedAxis=-1,rankIndex=0
const colours=['#65e1ff','#ffae6b','#d3adff','#82efb8','#ff8296','#f4e37f']
const fitNow=()=>combinations[rankIndex]
const axisID=(i,j=fitNow().order[i])=>'T'+(i+1)+' ↔ S'+(j+1)
const axisLabel=i=>i<0?'All six':axisID(i)
const cm=n=>(100*n).toFixed(0)+' cm'
const extent=8.5
const bearing=r=>Math.round(Math.atan2(-r.d[1],-r.d[0])/rad)+'°'
const elevation=r=>Math.round(Math.asin(r.d[2])/rad)+'°'
function drawTracks(){
  const {axes,point}=fitNow(),hub=project(point)
  const allOn=selectedAxis<0
  const distance=trace*extent
  const order=axes.map((a,i)=>i).sort((a,b)=>(a===selectedAxis)-(b===selectedAxis))
  for(const i of order){
    const r=axes[i],start=project(r.at),tip=project(add(r.at,mul(r.d,distance)))
    const active=allOn||selectedAxis===i,col=colours[i],w=allOn?2:active?3:1.35
    ctx.globalAlpha=active?1:.26
    // Draw the axes as an x-ray overlay. The illustrative shell supplies no constraints.
    path([start,tip],'#041220bd',w+2)
    path([start,tip],col,w)
    circle(start,active?4:3,col,'#091526',1.5)
    if(distance>0)circle(tip,active?3:2,col,'#0b1825',1)
    if(distance>=r.t){
      const foot=project(r.foot)
      path([foot,hub],'#f3f3eccc',1,[3,3])
      circle(foot,active?3.4:2,'#0d1927',col,1.5)
    }
    // Sample screen segments for picking even when the reference points overlap.
    const n=clamp(Math.ceil(Math.hypot(start[0]-tip[0],start[1]-tip[1])/9),1,400)
    for(let step=0;step<=n;step++)hits.push([lerp(start,tip,step/n),'axis',i])
  }
  ctx.globalAlpha=1
  const el=$('#trackTag')
  el.hidden=true
  if(distance>=Math.min(...axes.map(r=>r.t))){
    const [x,y]=hub
    circle(hub,9,'#ffbd4921','#ffe4ab',1.4)
    circle(hub,2.7,'#ffdb92','#382818',.8)
    hits.push([hub,'cluster',0])
    if(x>0&&x<cw&&y>0&&y<ch&&$('#view').value!=='cluster'){
      el.textContent=allOn?'Six-line fit':axisID(selectedAxis)
      el.hidden=false
      const dx=clamp(x-el.offsetWidth-26,7,cw-el.offsetWidth-7)
      const dy=clamp(y+25,59,ch-79)
      el.style.transform='translate('+dx+'px,'+dy+'px)'
      path([hub,[dx+el.offsetWidth*.75,dy]],'#ffdc97ae',1)
    }
  }
}
function traceButtons(){
  return [-1,0,1,2,3,4,5].map(i=>'<button data-axis="'+i+'" style="--tint:'+(colours[i]||ice)+'" aria-label="'+axisLabel(i)+'">'+(i<0?'All six':'T'+(i+1))+'</button>').join('')
}
function chooseAxis(i){
  selectedAxis=i
  updateTracks()
  if(current==='scan'&&photoId==='023')setPhoto(photoId)
  if($('#viewer').open)showImage()
  refresh(false)
}
function pairing(n){
  rankIndex=(n+720)%720
  $('#pairs').value=rankIndex
  chooseAxis(selectedAxis)
}
function chart(widths){
  const points=widths.map((v,i)=>[13+43*i,54-v*58])
  return '<svg viewBox="0 0 198 76" role="img" aria-label="Cross-sectional RMS spread in centimetres at offsets of minus four to plus four metres from the fit. '+widths.map(cm).join(', ')+'">'+
    '<text x="0" y="13" font-size="10" fill="#adbdce">Spread (cm) by offset (m)</text>'+
    '<path d="M13 60H185 M99 19V43" stroke="#394d62" stroke-dasharray="3 3"/>'+
    '<polyline points="'+points.join(' ')+'" fill="none" stroke="#77dce6" stroke-width="1.6"/>'+
    points.map(([x,y],i)=>'<circle cx="'+x+'" cy="'+y+'" r="2.8" fill="'+(i===2?'#ffda91':'#77dce6')+'"/><text font-size="10" text-anchor="middle" x="'+x+'" y="'+(y+(i===2?13:14))+'" fill="#e4eef7">'+Math.round(widths[i]*100)+'</text><text font-size="10" text-anchor="middle" x="'+x+'" y="72" fill="#acbfd3">'+['−4','−2','0','+2','+4'][i]+'</text>').join('')+'</svg>'
}
function updateTracks(){
  const f=fitNow(),r=f.axes[selectedAxis]
  const [x,y,z]=f.point
  $('#summary').innerHTML='<b>'+cm(f.rms)+'</b> RMS miss · six axes'
  $('#stats').innerHTML=[-x,-y,z].map((v,i)=>'<div><strong>'+v.toFixed(1)+' m</strong>'+['ahead','left','up'][i]+'</div>').join('')
  $('#activeResult').innerHTML=r?'<b>'+axisLabel(selectedAxis)+'</b> · '+cm(r.miss)+' miss':'Relative to the nose tip'
  $('#spreadChart').innerHTML=chart(f.widths)
  $('#near').textContent=$('#view').value==='cluster'?'Cockpit':'Inspect fit'
  $('#prevPair').disabled=rankIndex===0
  $('#nextPair').disabled=rankIndex===719
  all('[data-axis]').forEach(b=>{
    toggle(b,+b.dataset.axis===selectedAxis)
    b.setAttribute('aria-label',axisLabel(+b.dataset.axis))
    b.title=axisLabel(+b.dataset.axis)
  })
  $('.note').textContent=r?'Back direction · '+bearing(r)+' left of forward, '+elevation(r)+' up. Candidate match only.':'Pairings are uncertain. Lines show through the shell. The slider measures distance.'
  $('.caption span:last-child').textContent='Endpoint error '+f.rowRMS.toFixed(1)+' px · '+(rankIndex>1?'Trial pairing':'Near tie for first')
}
function openPairInfo(){
  const f=fitNow()
  $('#pairBody').innerHTML='<p><b>Pairing '+(rankIndex+1)+' of 720</b> · '+f.rowRMS.toFixed(2)+' px RMS difference between endpoint rows.</p><p style="margin-top:8px">T labels belong to the oblique view, S labels to the side view. I matched the six lines in every possible order. The menu sorts by how closely the visible ends agree across views. No location enters this ranking.</p>'+
    '<table><thead><tr><th>Pair</th><th>Left</th><th>Up</th><th>Row gap</th><th>Miss</th><th>Inspect</th></tr></thead><tbody>'+
    f.axes.map((r,i)=>'<tr><td style="color:'+colours[i]+'">'+axisID(i)+'</td><td>'+bearing(r)+'</td><td>'+elevation(r)+'</td><td>'+r.dy.toFixed(1)+' px</td><td>'+cm(r.miss)+'</td><td><button data-look="'+i+'">View</button></td></tr>').join('')+
    '</tbody></table><p>Back directions are measured left of the forward axis in plan view and up from horizontal. The row gap is the predicted side row minus the approximate visible end row. The miss is the shortest distance from that axis to the fitted point.</p><p style="margin:10px 0">The first two pairings swap S3 and S4. Their endpoint errors differ by less than 0.01 px. Overlap, occlusion and camera calibration easily outweigh this difference. Some trial pairings place the line ends outside the shell.</p><p>Across all 720 trials the RMS miss spans 18–20 cm. The mean direction stays above and to the left of the cockpit. Shared camera errors affect all six axes together.</p><p style="margin-top:12px">'+link('nlr',27,'NLR Figure 24')+'</p>'
  all('[data-look]').forEach(b=>b.onclick=()=>{$('#pairDialog').close();chooseAxis(+b.dataset.look);viewScan()})
  $('#pairDialog').showModal()
}
function scanOverlay(){
  const f=fitNow()
  let drawing=''
  for(const i of [0,1,2,3,4,5].sort((a,b)=>(a===selectedAxis)-(b===selectedAxis))){
    for(const panel of [0,1]){
      const n=panel?f.order[i]:i,[m,b]=twoView.lines[panel][n]
      const y0=panel?Math.max(18,(814-b)/m):0
      const y=panel?tracks.sideRows[n]:tracks.obliqueRows[n],x=b+m*y
      const colour=colours[i],show=selectedAxis<0||i===selectedAxis
      const xLabel=panel?849+[2,1,0,5,3,4][n]*63:82+[0,2,1,4,3,5][n]*64
      const yLabel=panel?495:545
      drawing+='<g opacity="'+(show?1:.16)+'"><line x1="'+(b+m*y0)+'" x2="'+x+'" y1="'+y0+'" y2="'+y+'" stroke="'+colour+'" stroke-width="'+(selectedAxis===i?5:2.8)+'"/><circle cx="'+x+'" cy="'+y+'" r="6" stroke="#122238" stroke-width="2" fill="'+colour+'"/><path d="M'+x+' '+(y+5)+' L'+xLabel+' '+(yLabel-21)+'" stroke="'+colour+'" stroke-width="2" stroke-dasharray="6 4"/><rect x="'+(xLabel-25)+'" y="'+(yLabel-21)+'" width="50" height="40" rx="6" fill="#071523" stroke="'+colour+'"/><text x="'+xLabel+'" y="'+(yLabel+7)+'" fill="'+colour+'" text-anchor="middle" font-size="24" font-weight="bold">'+(panel?'S':'T')+(n+1)+'</text></g>'
    }
  }
  return drawing
}
function shapeOverlay(){
  return tracks.shapes.map(([x,y,a,r])=>{
    const dx=Math.cos(a*rad)*33,dy=Math.sin(a*rad)*33
    return '<line x1="'+(x-dx)+'" y1="'+(y-dy)+'" x2="'+(x+dx)+'" y2="'+(y+dy)+'" stroke="#5df5ff" stroke-width="2.6"/><rect x="'+(x-70)+'" y="'+(y+32)+'" width="140" height="34" rx="6" fill="#0b1724"/><text x="'+x+'" y="'+(y+55)+'" font-size="19" text-anchor="middle" fill="#82f6ff">'+a.toFixed(1)+'° · '+r.toFixed(1)+'×</text>'
  }).join('')
}
function viewScan(){
  setPhoto('023')
  showMarks=true;mag=1;showImage();$('#viewer').showModal()
}
function toggleMode(){
  closeInspector()
  stop();trace=1;$('#trace').value=100
  photographic=$('#mode').value==='photos'
  $('#priorWork').hidden=photographic
  for(const sel of ['#photoCard','#photoFoot','#photoCheck','#photoImage'])$(sel).hidden=!photographic
  recording=$('#mode').value==='cvr'
  tracking=$('#mode').value==='lines'
  for(const sel of ['#micLabels','#cvrFoot','#switchAudio','#openPlots','#cvrBadge'])$(sel).hidden=!recording
  for(const sel of ['.dock','.caption','#hint','#archive'])$(sel).hidden=recording||photographic
  for(const sel of ['#traceTools','#pairInfo','#readout'])$(sel).hidden=!tracking
  for(const sel of ['.layerbar','#estimate','#origin','#pins'])$(sel).hidden=tracking||recording||photographic
  $('#trackTag').hidden=true
  $('main').classList.toggle('map',!tracking&&!recording&&!photographic)
  $('main').classList.toggle('audioMode',recording)
  $('main').classList.toggle('photoMode',photographic)
  $('#view option[value="cluster"]').hidden=!tracking
  $('#hint').textContent=tracking?'Drag to orbit · Select a line to isolate it':'Drag to orbit · Select a label to inspect the evidence'
  $('.track small').textContent=tracking?'0 m':'Damage'
  $('.track small:last-child').textContent=tracking?extent+' m':'Origin'
  if(tracking)$('#trace').setAttribute('aria-valuetext','8.5 metres');else $('#trace').removeAttribute('aria-valuetext')
  $('#trace').setAttribute('aria-label',tracking?'Back-trace distance, zero to 8.5 metres':'Extend possible paths from the damage to the estimate')
  $('.caption span:last-child').textContent='Approximate geometry · Left and right as seen facing forward'
  $('#catalog').parentNode.hidden=tracking
  $('#catalog option[value="scan"]').hidden=!tracking
  setView('home',true)
  update()
}
function initTracks(){
  $('#traces').innerHTML='<small>Highlight</small>'+traceButtons()
  $('#scanSelect').innerHTML=traceButtons()
  all('[data-axis]').forEach(b=>b.onclick=()=>chooseAxis(+b.dataset.axis))
  $('#pairs').innerHTML=combinations.map((f,i)=>'<option value="'+i+'">Pairing '+(i+1)+' / 720</option>').join('')
  $('#prevPair').onclick=()=>pairing(rankIndex-1)
  $('#nextPair').onclick=()=>pairing(rankIndex+1)
  $('#pairs').onchange=e=>pairing(+e.target.value)
  $('#near').onclick=()=>setView($('#view').value==='cluster'?'home':'cluster')
  $('#pairInfo').onclick=openPairInfo
  $('#match').onclick=viewScan
  initRecorder()
  $('#mode').onchange=toggleMode
  toggleMode()
}
