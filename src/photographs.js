// This view uses only the photograph register for measurements. The shell
// gives a visual index. No 3D coordinate feeds back into the image fit.
let photographic=true,checkIndex=10,photoMarks=true,displayB=false,largePanel=false,panelMarks=true
const photoChecks=photoData.checks
const photoNotes=`
<h3>Which marks could share a path?</h3>
<p>Open <b>Path checks</b> to compare two images of a frame, two close-ups of exposed material and a third photograph of this panel. Under <b>Flickr checks</b> compare the two registered edges, compare possible fastener spacings and inspect the marks inside P06. The frame test checks whether a straight line in the image could touch three visible regions. Each projection is tested separately. No new trajectory or 3D position could be verified.</p>
<h3>What the panel photographs show</h3>
<p>A broken strip, irregular edges, fasteners, a paint boundary and multiple openings recur in both views. Green is visible in several features in B where A has dark or brown areas. The views support identification of the same face. They do not show an object moving between the two marks.</p>
<p><b>Image sources.</b> A is the embedded photograph in ${link('nlr',19,'Figure 12')} and B is the embedded photograph in ${link('dsb',79,'Figure 33')}. Only their pixels entered the original A–B alignment. The additional checks use separate photographs, listed in Path checks. The offline edition preserves both original JPEGs. The inline edition uses compressed previews. Select either crop and use Hide marks to check the underlying image.</p>
<h3>How to read the marks</h3>
<p>Amber rings identify 13 features I used for alignment. Cyan rings identify 14 other features I picked by hand and kept out of the fit. The white cross in B is the model prediction for the selected check. All coordinates use pixels from the original upper left corner, with y increasing downward.</p>
<p>I fitted an eight-parameter projective mapping from A to B by minimising squared image distances at the amber rings. This approximates a locally flat panel. Bent metal, the different cameras and imprecise centre readings limit the result. These selections were made while looking at both images. This is a consistency test, without blind validation.</p>
<p>The 14 checks miss their marks by ${photoData.test.median.toFixed(2)} px in the median and ${photoData.test.worst.toFixed(2)} px at most. An affine map gives a median of ${photoData.alt.median.toFixed(2)} px. Dropping one alignment point at a time moves a prediction by as much as ${photoData.drop.toFixed(2)} px. The numbers describe reprojection in B only.</p>
<h3>Why a distance cannot be read here</h3>
<p>Even with a known 3D point X, for any proposed source S there is a line joining S and X. When directions are unknown each new point can have its own line. Another picture of X constrains the cameras and the point. It gives no second point along the incoming path. At least two independently constrained, nonparallel paths in the same coordinate system could test convergence under straight travel.</p>
<p>The cockpit outline is a locator using the silhouette in ${link('dsb',151,'Figure 67')}, circular sections and a rough placement near the sill. The photo calculation never uses that drawing. No measured skin depth, trajectory, timing or origin enters it.</p>
<h3>Correction to earlier work</h3>
<p>The six lines in the prior calculation were already reconstructed by the investigators in Figure 24. I withdraw the apparent distance as an independent result. Prior modes are retained in the archive for inspection. None of their paths, estimates, directional annotations or recorder interpretations enters this test.</p>`
function photoCrop(r,which){
  const ix=which?1:0,{id,size:[w,h]}=photoData.images[ix],pos=which?r.b:r.a
  const [x,y]=pos,sw=which?184:230,sh=sw*.57
  const x0=x-sw/2,y0=y-sh/2
  const radius=which?16:19
  const marker=photoMarks?'<circle cx="'+x+'" cy="'+y+'" r="'+radius+'" fill="none" stroke="#082438" stroke-width="2"/><circle cx="'+x+'" cy="'+y+'" r="'+radius+'" fill="none" stroke="#76f4fd" stroke-width="1.1"/>':''
  return '<svg aria-hidden="true" viewBox="'+[x0,y0,sw,sh].join(' ')+'" preserveAspectRatio="xMidYMid slice"><image x="0" y="0" width="'+w+'" height="'+h+'" preserveAspectRatio="none" href="'+photos[id]+'"/>'+marker+'</svg><span>'+(which?'B · Fig. 33':'A · Fig. 12')+'</span><span>'+x+', '+y+' px</span>'
}
function showPhotoPair(){
  const r=photoChecks[checkIndex]
  $('#feature').value=r.id
  $('#cropTitle').textContent=r.id+' · '+r.name
  $('#cropA').innerHTML=photoCrop(r,false)
  $('#cropB').innerHTML=photoCrop(r,true)
  toggle($('#photoCheck'),photoMarks)
  const observation=({
   P07:'This dark slot is harder to distinguish in B. It has the largest mismatch of the 14 checks.',
   P11:'The narrow slot appears dark in A and green in B. A dark-pixel mask misses it in B.',
   P13:'The lower rim lies next to torn edges. A dark-pixel count can include the surrounding material.',
   P08:'A round feature along the sill may be a fastener hole. Shape alone cannot establish its cause.',
   P10:'The pale green region in B aligns with part of the dark and brown opening in A.'
  })[r.id]||'The rings mark a possible match on the same face. The cause of this feature is undetermined.'
  $('#photoObservation').textContent=observation+' Alignment error in B is '+r.error.toFixed(1)+' px.'
}
function drawPhotoMarks(){
  if(!photoMarks)return
  const order=photoChecks.map((_,i)=>i).sort((a,b)=>(a===checkIndex)-(b===checkIndex))
  for(const i of order){
    const xyz=panelPoint(photoChecks[i].a)
    if(!visible(xyz))continue
    const pos=project(xyz)
    if(i===checkIndex){
      circle(pos,10,'#0e223778','#072339',3)
      circle(pos,10,null,ice,1.7)
      circle(pos,4,ice,'#081d2d',1.5)
      const [x,y]=pos,dy=y+50<ch-40?36:-36,dx=x+78<cw?38:-78
      path([[x+Math.sign(dx)*8,y+Math.sign(dy)*8],[x+dx+18,y+dy]],'#152134',2)
      ctx.fillStyle='#0c1b29';ctx.fillRect(x+dx,y+dy-11,42,22)
      ctx.fillStyle=ice;ctx.font='bold 12px monospace';ctx.fillText(photoChecks[i].id,x+dx+10,y+dy+4)
    }else circle(pos,4,'#ffbd75','#142437',1.45)
    hits.push([pos,'feature',i])
  }
}
function selectFeature(i){
  checkIndex=(i+photoChecks.length)%photoChecks.length
  showPhotoPair()
  refresh(false)
}
function showPanel(){
  const {id,size:[w,h]}=photoData.images[+displayB]
  const list=[...photoData.controls,...photoChecks]
  const r=list.find(it=>it.id===$('#panelChoice').value)
  const where=displayB?'b':'a', isCheck=r.id.startsWith('P')
  const [x,y]=r[where]
  const width=largePanel?Math.min(w,260):w,height=largePanel?Math.min(h,195):h
  const left=clamp(x-width/2,0,w-width),top=clamp(y-height/2,0,h-height)
  let svg='<svg viewBox="'+[left,top,width,height].join(' ')+'" role="img" aria-label="Panel photograph '+(displayB?'B':'A')+'"><image width="'+w+'" height="'+h+'" preserveAspectRatio="none" href="'+photos[id]+'"/>'
  if(panelMarks){
    for(const t of list.filter(p=>p!==r).concat(r)){
      const [u,v]=t[where],col=t.id.startsWith('P')?ice:'#ffbf70'
      const radius=t===r?19:largePanel?7:9
      svg+='<g data-locus="'+t.id+'"><circle cx="'+u+'" cy="'+v+'" r="'+radius+'" stroke="#0d1b27" stroke-width="'+(largePanel?2:5)+'" fill="transparent"/><circle cx="'+u+'" cy="'+v+'" r="'+radius+'" stroke="'+col+'" stroke-width="'+(largePanel?.95:3)+'" fill="none"/><title>'+t.id+' · '+t.name+'</title></g>'
    }
    const tx=clamp(x+24,left+4,left+width-54),ty=y>top+44?y-36:y+30
    svg+='<rect x="'+tx+'" y="'+ty+'" width="'+(largePanel?30:49)+'" height="'+(largePanel?14:27)+'" fill="#071729" rx="3"/><text x="'+(tx+(largePanel?5:7))+'" y="'+(ty+(largePanel?10:20))+'" font-size="'+(largePanel?10:19)+'" font-weight="bold" fill="white">'+r.id+'</text>'
    if(displayB&&isCheck)svg+='<path transform="translate('+r.pred.join(' ')+')" d="M-5 0 H5 M0 -5 V5" stroke="#071729" stroke-width="3"/><path transform="translate('+r.pred.join(' ')+')" d="M-5 0 H5 M0 -5 V5" stroke="white" stroke-width="1.4"/>'
  }
  $('#panelView').innerHTML=svg+'</svg>'
  toggle($('#panelA'),!displayB);toggle($('#panelB'),displayB)
  $('#panelZoom').textContent=largePanel?'Full photo':'Enlarge'
  $('#panelToggle').textContent=panelMarks?'Hide marks':'Show marks'
  $('#panelCaption').innerHTML='<b>'+r.id+' · '+r.name+'</b> &nbsp; A ('+r.a.join(', ')+') · B ('+r.b.join(', ')+') px<p>'+(isCheck?'Held out of the fit. Predicted B ('+r.pred.map(n=>n.toFixed(1)).join(', ')+') px. Offset '+r.error.toFixed(2)+' px.':'Used for alignment. Residual '+r.error.toFixed(2)+' px.')+'</p><p>Amber rings align the images. Cyan rings check other features. A white cross in B marks the prediction for the selected check.</p>'+link('nlr',19,'A · NLR Fig. 12')+' &nbsp; '+link('dsb',79,'B · DSB Fig. 33')
}
function openPanel(b){
  displayB=b;largePanel=false;panelMarks=photoMarks
  $('#panelChoice').value=photoChecks[checkIndex].id
  showPanel()
  $('#photoDialog').showModal()
  $('#photoDialog').scrollTop=0
}
function initPhotographs(){
  const options=rows=>rows.map(r=>'<option value="'+r.id+'">'+r.id+' · '+r.name+'</option>').join('')
  $('#feature').innerHTML=options(photoChecks)
  $('#feature').onchange=e=>selectFeature(e.target.selectedIndex)
  $('#prevCheck').onclick=()=>selectFeature(checkIndex-1)
  $('#nextCheck').onclick=()=>selectFeature(checkIndex+1)
  $('#photoCheck').onclick=()=>{photoMarks=!photoMarks;showPhotoPair();refresh(false)}
  $('#cropA').onclick=$('#photoImage').onclick=()=>openPanel(false)
  $('#cropB').onclick=()=>openPanel(true)
  $('#panelA').onclick=()=>{displayB=false;showPanel()}
  $('#panelB').onclick=()=>{displayB=true;showPanel()}
  $('#panelToggle').onclick=()=>{panelMarks=!panelMarks;showPanel()}
  $('#panelZoom').onclick=()=>{largePanel=!largePanel;showPanel()}
  $('#panelChoice').innerHTML='<optgroup label="Checks">'+options(photoChecks)+'</optgroup><optgroup label="Alignment">'+options(photoData.controls)+'</optgroup>'
  $('#panelChoice').onchange=()=>{
    const i=photoChecks.findIndex(r=>r.id===$('#panelChoice').value)
    if(i>=0)selectFeature(i)
    showPanel()
  }
  $('#panelView').onclick=e=>{
    const g=e.target.closest('[data-locus]')
    if(g){$('#panelChoice').value=g.dataset.locus;$('#panelChoice').onchange()}
  }
}
