// The overlays use working-image pixels. The registered close-up uses N025
// coordinates with the crop origin removed, only while the detail is showing.
let pathVariant=false,liftShadows=true
function pathStudy(){
  const key=$('#pathCase').value, alt=$('#pathAlt'), c=layerColours
  let ids,legend,panes,heading,body,method
  const variant=(a,b)=>{
    alt.hidden=false;alt.textContent=pathVariant?b:a
    toggle(alt,pathVariant)
  }
  const plot=(labels,values,note)=>{
    const el=$('#pathPlot')
    el.hidden=false
    el.innerHTML=labels.map((label,i)=>'<div><span>'+label+' <strong>'+values[i].toFixed(1)+' px</strong></span><i style="--bar:'+c[i]+';--amount:'+100*values[i]/Math.max(...values)+'%"></i></div>').join('')+'<small>'+note+'</small>'
  }
  const pane=(id,crop,title,note,art)=>{
    const size=id==='A'?[999,836]:id==='N069'?[576,1024]:[1024,576]
    return evidencePane(id==='A'?'010':id,size,crop,title,note,art)
  }
  const ring=(p,i,r,w)=>layerRing(p,c[i],studyFull?15:r,studyFull?3:w)
  const cross=([x,y],r,w)=>{
    if(studyFull){r=18;w=3}
    const d='M'+(x-r)+' '+y+'h'+r*2+'M'+x+' '+(y-r)+'v'+r*2
    return '<path d="'+d+'" stroke="#071623" stroke-width="'+w*2.6+'"/><path d="'+d+'" stroke="'+c[0]+'" stroke-width="'+w+'"/>'
  }
  function rearTone(markup,id){
    const light=$('#shadowView')
    light.textContent=liftShadows?'Raw tones':'Lift shadows'
    toggle(light,liftShadows)
    if(!liftShadows)return markup
    const gamma=['R','G','B'].map(x=>'<feFunc'+x+' type="gamma" amplitude="1" exponent="0.55" offset="0"/>').join('')
    return markup.replace('<image ','<defs><filter id="lift'+id+'" color-interpolation-filters="sRGB"><feComponentTransfer>'+gamma+'</feComponentTransfer></filter></defs><image filter="url(#lift'+id+')" ')
  }
  // The compact edition has smaller, separately encoded crops. All marks
  // stay in the coordinate system of the 1024-pixel working copy.
  function cropPane(id,tile,crop,title,note,art){
    if(!photos[tile])return evidencePane(id,[1024,576],crop,title,note,art,'','',crop)
    const [x,y,w,h]=photos.extents[tile]
    const rect=[crop[0]-x,crop[1]-y,...crop.slice(2)]
    return evidencePane(tile,[w,h],rect,title,note,'<g transform="translate('+(-x)+' '+(-y)+')">'+art+'</g>','','',rect)
  }
  if(key==='native'){
    const spots=$('#nativeMode').value==='spots'
    ids=spots?['J012','J007','J008']:$('#nativeMode').value==='fourth'?['J008','J015']:['J008']
    const result=inspectNative(ids,spots,variant,plot)
    ;({panes,legend,heading,body,method}=result)
  }else if(key==='relief'){
    ids=['J012','J007','J008']
    const result=inspectRelief(ids,$('#reliefMode').value,variant,plot)
    ;({panes,legend,heading,body,method}=result)
  }else if(key==='three'){
    const test=$('#threeTarget').value
    ids=[...Object.keys(threeData).filter(k=>k!==test),test]
    const result=inspectThird(ids,test,$('#threePoint').value,plot)
    panes=result.panes
    legend=result.legend
    heading=result.heading
    body=result.body
    method=result.method
  }else if(key==='gap'){
    const compare=$('#gapMode').value==='compare'
    if(compare)variant('Wider mask','Reset mask')
    ids=compare?['J008','J015','J012','J007']:['J008']
    const result=inspectGap(compare)
    panes=result.panes
    legend=result.legend
    heading=result.heading
    body=result.body
    method=result.method
  }else if(key==='streak'){
    const mode=$('#streakMode').value
    const alternate=mode==='peaks'||mode==='lines'
    if(alternate)variant('View 110','View 111')
    ids=mode==='gaps'?['J008']:[alternate&&pathVariant?'J012':'J007','J008']
    const result=inspectStreak(ids)
    panes=result.panes
    legend=result.legend
    heading=result.heading
    body=result.body
    method=result.method
  }else if(key==='rows'){
    const exterior=rowTest.views.J008,showBack=pathVariant
    variant('Rear views','Outside')
    ids=showBack?['J058','J075']:['J012','J008']
    const detail={J012:[386,324,110,83],J008:[514,155,142,107],J058:[615,240,132,100],J075:[454,276,103,78]}
    const context={J012:[366,310,151,212],J008:[478,119,221,402],J058:[596,249,196,148],J075:[437,268,155,117]}
    const titles={J012:'110 · Outside',J008:'114 · Side angle',J058:'120 · Rear',J075:'121 · Rear'}
    panes=ids.map(id=>{
      const back=rowTest.back[id],first=id==='J012'
      let art=''
      const actual=p=>layerRing(p,'#fff',first?9:10,1)
      if(studyFull){
        const size=back?(id==='J058'?3:2):first?5:7
        const sites=back?back.plain:first?rowTest.source.points:exterior.rows.targets
        art=sites.map(p=>layerRing(p,c[back?0:1],size,size*.26)).join('')
        if(back)art+=back.moved.map(p=>layerRing(p,c[2],size*.75,size*.26)).join('')
        else art+=actual(first?rowTest.source.marks[1]:exterior.pick)
      }else if(back){
        art=layerRing(back.rings,c[1],5,.9)+layerRing(back.shift[1],c[2],3,.9)+cross(back.direct[1],3,.75)
      }else if(first){
        art=actual(rowTest.source.marks[1])
      }else{
        art=actual(exterior.pick)+layerRing(exterior.rows.xy[1],c[1],3,1)+layerRing(exterior.shift.xy[1],c[2],3,1)+cross(exterior.base.xy[1],3,1)
      }
      const tile=id+(studyFull&&!back?'Rows':'Tile')
      const note=back?(liftShadows?'Shadows lifted':'Raw tones'):studyFull?'9 sites':first?'Middle mark':'3 predictions'
      const panel=cropPane(id,tile,studyFull?context[id]:detail[id],titles[id],note,art)
      return back?rearTone(panel,id):panel
    }).join('')
    if(showBack){
      legend=studyFull?['Original grid','','Shifted grid']:['Original estimate','Ring contrast','Local contrast']
      plot(['Original','Ring contrast','Local contrast'],[rowTest.baseMiss,rowTest.ringMiss,rowTest.shiftMiss],'Disagreement in photo 121 after transferring the estimate from 120 · smaller means closer agreement')
      heading='The two rear estimates can agree and still miss the mark'
      body='One way of looking for a pattern cuts the mismatch to 3.5 pixels. That same rule misses the visible mark in photo 114 by 34.8 pixels. The back of the mark remains unidentified.'
      method='I compared 121 possible grid positions in each view. Ring contrast compares average brightness at different radii. Local contrast measures changes along 16 short spokes. Both select the same position in 120. Context shows the original grid and the shift selected by local contrast. The rear points are predictions. The original P06 estimate is unchanged.'
    }else{
      legend=studyFull?['','Nine selected sites','','Middle mark']:['Panel texture','Row centres','Local contrast','Middle mark']
      plot(['Panel texture','Row centres','Local contrast'],[exterior.base,exterior.rows,exterior.shift].map(v=>v.errors[1]),'Distance from each prediction to the middle mark picked in photo 114 · smaller is closer')
      heading='Can the fastener rows locate the middle mark?'
      body='In photo 114 we can check the answer. Matching the wider panel comes closest. Following the strongest light and dark pattern leads well below the mark. The rows alone cannot tell us where to look on the back.'
      method='The white ring surrounds my reading of the dark patch. I checked the earlier panel match against a fit using nine lower sites, then tested 121 shifts of the grid for local contrast. I kept the middle mark out of the row fits. Context shows the nine sites. The picks are approximate. A row fit did better in photo 111, so the result depends on the view. Choose Rear views to see the cross-check. None of these marks establishes a through-hole.'
    }
  }else if(key==='reverse'){
    const id=pathVariant?'J075':'J058',r=reverseData[id],v=pathVariant?2:1
    ids=['J012',id]
    variant('View 121','View 120')
    const crops={J012:[343,291,216,163],J058:[571,199,249,188],J075:[435,249,165,125]}
    const context={J012:[91,116,450,340],J058:[539,50,485,367],J075:[417,159,287,217]}
    const controls=i=>reversePicks.landmarks.map((a,j)=>{
      const x=a[2+2*i],y=a[3+2*i]
      const scale=i===2?.68:1, side=i?1:-1
      const [dx,dy]=[[16*side,-9],[0,-14],[-17*side,10],[17*side,-8],[16*side,16],[0,-12],[0,24],[0,24],[19*side,4],[0,-12]][j]
      return layerRing([x,y],c[2],6*scale,1.9*scale)+'<text x="'+(x+dx*scale)+'" y="'+(y+dy*scale)+'" text-anchor="middle" fill="white" font-size="'+(17*scale)+'" font-weight="700" stroke="#071522" stroke-width="'+3*scale+'" paint-order="stroke">'+(j+1)+'</text>'
    }).join('')
    const marks=pathPicks.grids.J012.marks
    const reference=studyFull?controls(0)+cross(marks[1],14,2):
      ring(marks[0],1,5,1)+ring(marks[2],1,5,1)+ring(marks[1],0,9,1.1)
    const radius=Math.max(...r.checkErrors)
    const nearest=Math.min(...[0,2].map(i=>Math.hypot(r.xy[i][0]-r.xy[1][0],r.xy[i][1]-r.xy[1][1])))
    const check=studyFull?controls(v)+cross(r.xy[1],14,2):
      '<g stroke-dasharray="3 2">'+layerRing(r.xy[1],c[2],radius,pathVariant?.65:1)+'</g>'+
      [0,2].map(i=>ring(r.xy[i],1,pathVariant?2.4:3.3,pathVariant?.65:.85)).join('')+
      cross(r.xy[1],pathVariant?4.5:6,pathVariant?.7:1)
    function detail(k,label,note,art){
      if(studyFull&&!studyMarks)return pane(k,crops[k],label,note,art)
      return cropPane(k,k+(studyFull?'Context':'Tile'),studyFull?context[k]:crops[k],label,note,art)
    }
    const left=detail('J012','110 · Outside','P06',reference)
    const right=detail(id,(pathVariant?'121':'120')+' · Reverse',liftShadows?'Shadows lifted':'Original tones',check)
    panes=left+rearTone(right,id)
    legend=studyFull?['P06 · observed / projected','','Ten proposed landmarks']:['Middle mark · observed / projected','Round marks','Largest check error']
    plot(['Omit one · shift','Nearest mark','Max. check error'],[r.maxShift,nearest,radius],'Distances in rear image pixels · nearest mark is the gap from the centre to the closer round mark')
    heading='Neither rear view confirms a through-hole at P06'
    body='The centre projects onto the plate below the curved strip. Errors at nearby checks exceed the gap to the closest round mark. No visible rim can be matched to the centre with confidence.'
    method='I treated the bent panel as approximately flat and fitted ten proposed landmarks from 110 to each rear view. Context shows them in pink. Hide marks to see the full frames in Context. The cyan bar gives the largest shift when dropping one landmark. The dashed circle uses the largest miss at four separate checks. It gives a scale for comparison only. The camera times differ by four seconds. Transferring the estimate from 120 into 121 misses the direct estimate by '+reverseData.repeat.errors[1].toFixed(1)+' px. A shadow or overlapping part could hide an opening. Shadow lifting affects only the display. The 3D view locates P06 on the schematic exterior.'
  }else if(key==='fold'){
    ids=['N025','N026']
    const fit=pathData.fits['N026-N025-masked'],u=pathPicks.fold.N025
    const crop=[542,147,406,325],indices=[0,1,2,4,5]
    const marks=pts=>indices.map(i=>ring(pts[i],i<3?0:i-3,i<3?20:15,1.8)).join('')
    const left=pane('N025',crop,'025 · Wide view','Reference',marks(u))
    let right
    if(studyFull){
      right=pane('N026',crop,'026 · Close-up','Original orientation',marks(pathPicks.fold.N026))
    }else{
      variant('Compare in place','Show both')
      const art='<g transform="translate(-542 -147)">'+marks(fit.pred)+'</g>'
      const fixed=evidencePane('registered',[406,325],[0,0,406,325],'026 · Aligned','66 texture matches',art)
      const overlay='<image x="542" y="147" width="406" height="325" href="'+photos.registered+'" opacity=".5"/>'
      right=pathVariant?evidencePane('N025',[1024,576],crop,'025 + 026 · Overlay','50% opacity',marks(u)+marks(fit.pred),'',overlay):fixed
    }
    panes=left+right
    legend=['Fastener heads','Nut opening','Lower tip']
    plot(['Heads · max','Nut opening','Lower tip'],[Math.max(...fit.error.slice(0,3)),fit.error[4],fit.error[5]],'Mismatch after alignment, measured in photo 025 pixels')
    heading='The fasteners line up. The lower edge shifts.'
    body='The fit to the upper surface misses the lower tip by 22.7 pixels. The images give no original spacing or separate pair of strikes from which to draw a fragment path.'
    method='I fitted one plane to texture matches outside a rectangle around the tear in 026. The three heads are comparison points. The lower tip lies beyond most of the fitted texture. Fitting again without the exclusion moves its error from 22.7 to 21.0 px. Perspective, bending, lens distortion and where I placed the marks all affect the offset. Context shows both unwarped images.'
  }else if(key==='pitch'||key==='stud'){
    const stud=key==='stud'
    ids=stud?['N069','N068']:['N025','N026']
    const ref=stud?'N069':pathVariant?'N026':'N025'
    if(!stud)variant('Plot 026','Plot 025')
    panes=ids.map(id=>{
      if(id==='N068')return pane(id,[122,284,482,285],'068 · Separate view','No verified join',ring([343,496],1,26,2.4)+ring([376,451],2,40,2.4))
      const r=pathPicks.pitch[id],v=pathData.rows[id]
      const base=id==='N025'?1:id==='N026'?1.55:.65
      const art=r.row.map(([,x,y])=>ring([x,y],2,22*base,3*base)).join('')+layerRegion(r.rim,c[1],studyFull?3:2*base)+cross(v.xy,17*base,3*base)
      const crop=id==='N025'?[295,92,672,390]:id==='N026'?[160,90,824,485]:[95,258,440,401]
      return pane(id,crop,id.slice(1)+' · '+r.row.length+' controls',v.offset.toFixed(1)+' px from lobe centre',art)
    }).join('')
    legend=stud?['Predicted position','Rounded edge','Stud bases in 069 · tear in 068']:['Predicted position','Upper lobe','Reference heads']
    plot(['No gap','One position','Two positions'],pathData.rows[ref].rms,ref.slice(1)+' · RMS error at reference points for three possible row spacings')
    heading=stud?'A possible fastener seat in 069. The join to 068 is unverified.':'One intervening fastener position best fits both views'
    body=stud?'The predicted position falls inside the rounded edge, but omitting one stud moves the prediction by up to 11.9 px. Similar-looking tears and close camera times cannot fix these pieces together.':'The predicted position falls inside the upper lobe in each photo. Some of the opening could follow an existing fastener position. The irregular extension remains unexplained.'
    method='I fitted perspective along a straight row with equal physical intervals, using centres away from the opening. The row and its indexing are hypotheses. RMS describes the fit to the reference points. It cannot identify the cause of a missing head. Context shows all reference points.'+(stud?' The 068 rings identify two separate shapes from the earlier frame study.':' The two photos show the same feature. Leaving one control out shifts the prediction by at most 1.8 px.')
  }else if(key==='seam'){
    ids=['J012','J008','J006']
    $('#layerPanels').classList.add('three')
    const crops=[[380,417,136,121],[529,366,207,209],[358,26,296,289]]
    variant('Check openings','Check landmarks')
    panes=ids.map((id,i)=>{
      const p=pathPicks.seam[id],s=[.65,1,1.35][i]
      const art=(pathVariant?[3,4]:[0,1,2]).map((k,j)=>ring(p[k],j,(pathVariant?17:12)*s,1.45*s)).join('')
      return pane(id,crops[i],id+' · '+['110','114','115'][i],['Wide','Intermediate','Oblique'][i],art)
    }).join('')
    legend=pathVariant?['Jagged area','C09 · round recess']:['Red detail','Pale detail','Right edge']
    heading='Photo 114 links two views of the torn panel'
    body='The intermediate view shares 77 texture matches with 110 and 28 with 115. The gap is visible, but the views cannot tell us which edges were together before deformation.'
    method='The direct 115 to 110 fit retains only four pairs. Excluding the red detail in 115 still predicts it in 114 within 0.5 px. The 114 to 110 fit misses by 9.4 px at that detail. Its matches concentrate elsewhere. These readings locate the region and do not yield calibrated depth. The alternative marks are provisional.'
  }else if(key==='grid'){
    variant('Use J007','Use J012')
    ids=['A',pathVariant?'J007':'J012']
    panes=ids.map(id=>{
      const r=pathPicks.grids[id],fit=pathData.grids[id]
      const s=id==='J012'?.76:1.08
      const art=r.rows.flat().filter(Boolean).map(p=>ring(p,2,6*s,1*s)).join('')+
        r.marks.map(p=>ring(p,1,6.3*s,1*s)).join('')+fit.xy.map(p=>cross(p,6*s,1.25*s)).join('')
      const crop=id==='A'?[259,226,260,272]:id==='J012'?[355,316,185,197]:[0,353,219,222]
      return pane(id,crop,id+' · '+fit.error.map(n=>n.toFixed(1)).join(' / ')+' px','Left / right offset',art)
    }).join('')
    legend=['Predicted positions','Three marks','Row controls']
    heading='The two round marks lie closest to the predicted positions'
    body='The irregular middle mark lies farther from both predicted positions. That makes it worth inspecting. Its dark centre does not establish a passage through the green metal.'
    method='I projected two columns of regularly spaced positions from lower rows, leaving all three upper marks out. The damaged areas may span different depths. Omitting a single control moves a prediction by up to 6.5 px in A, 5.4 px in J012 and 20.2 px in J007. The photos share one physical pattern.'
  }else if(key==='strip'){
    ids=['N049']
    variant('Use raised tab','Use small fleck')
    const r=pathPicks.strip
    panes=[pathVariant?'tab':'fleck','head'].map((name,i)=>{
      const fit=pathData.strip[name], [x,y,b]=fit.line
      const width=studyFull?3:2
      const art=['lip','opening',name].map((k,j)=>layerRegion(r[k],c[j],width)).join('')+
        '<path d="M'+(b-86*y)/x+' 86L'+(b-552*y)/x+' 552" fill="none" stroke="white" stroke-width="'+width+'" stroke-dasharray="6 6"/>'
      return pane('N049',[235,55,563,520],i?'Round comparison':pathVariant?'Raised tab':'Small fleck','Padding '+fit.pad.toFixed(2)+' px',art)
    }).join('')
    legend=['Near edge','Dark opening','Third region']
    heading='The round comparison mark passes the line test'
    body='Both panels show the same photograph. Only the round comparison mark admits a line across all three traced regions without expanding them. This test cannot identify three strikes.'
    method='The dashed guide minimises the equal horizontal and vertical padding needed for a straight line to touch all three convex regions. Lines are image tests only. With outlines enlarged to 125%, the fleck also fits. The original geometry and the nature of the upper details are unknown.'
  }else{
    ids=['N072','N091']
    panes=pane('N072',[274,68,556,425],'072 · Split edge','Overlapping metal',ring([450,287],0,53,2.3)+ring([666,310],1,69,2.3))+
      pane('N091',[147,50,617,435],'091 · Folded strip','Separate photograph',ring([339,220],0,74,2.3)+ring([475,342],1,64,2.3))
    legend=['Opening or shadow','Adjacent edge']
    heading='The two pictures show different details'
    body='Overlapping metal in 072 and a bent strip in 091 expose more than one surface. Neither photograph identifies two contacts made by one object. I did not pair marks between these pictures.'
    method='The rings are inspection areas only. I compared 068, 069, 072 and 091 against every other working photo. No fit retained more than five distinct pairs for these references. A failed texture match can miss genuine overlap.'
  }
  $('#layerPanels').innerHTML=panes
  $('#layerLegend').innerHTML=studyMarks?legend.map((x,i)=>x?legendEntry(x,i):'').join(''):''
  $('#layerSummary').innerHTML='<b>'+heading+'</b><p>'+body+'</p>'
  const links=ids.map(id=>id==='A'?link('nlr',19,'A · unmarked photo'):'<a href="https://www.flickr.com/photos/jeroenakkermans/'+pathData.ids[id]+'" target="_blank" rel="noopener">'+id+'</a>')
  const edition=key==='native'?'4,608 px originals · Context from 1,024 px copies':'1,024 px working copies'
  $('#layerExplain div').innerHTML='<p>'+method+'</p><p>Jeroen Akkermans · Flickr · '+edition+' · '+links.join(' · ')+'</p>'
}
