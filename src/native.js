// Native JPEG pixel coordinates. Only the context uses the 1,024 px tiles.
function inspectNative(ids,spots,variant,plot){
  const d=nativeData,c=layerColours
  const frame=(key,k,art,title,note,view)=>{
    const [x,y,w,h]=key==='J015'?fourthData.tile:d.tiles[key]
    if(studyFull){
      const [u,v,r,s]=k==='J015'?gapData.tile:streakData[k].tile,rect=[0,0,r,s]
      const a='<rect x="'+(x/4.5-u)+'" y="'+(y/4.5-v)+'" width="'+w/4.5+'" height="'+h/4.5+'" fill="none" stroke="white" stroke-width=".33"/>'
      return evidencePane(k==='J015'?k+'Gap':k+'Streak',[r,s],rect,k==='J015'?'112':streakData[k].photo,'Detail box',a,'','',rect)
    }
    return evidencePane(key+'Native',[w,h],view||[0,0,w,h],title,note,art)
  }
  if(spots){
    if(!studyFull)variant('Other spot in 114','First match')
    const n=pathVariant?2:1
    const panels=ids.map((k,i)=>{
      const [x,y]=d.tiles[k]
      const art=[0,n].map((j,t)=>{
        const [u,v]=d.choices[j][i]
        return layerRing([u+.5-x,v+.5-y],c[t],1.9,.3)
      }).join('')
      return frame(k,k,art,streakData[k].photo,'Original pixels')
    })
    plot(['Upper spot','Lower spot','Site check'],[d.errors[0],d.errors[n],d.limit],'Largest miss in 1,024 px coordinates · Smaller is closer')
    return {panes:panels.join(''),legend:studyFull?['','','','Original crop']:['Upper spot','Lower spot'],
      heading:'More than one pair fits the nearby surface',
      body:'I found '+d.passed+' of '+d.total+' spot combinations within the reference error. They make '+d.pairs+' possible upper and lower pairs. '+(pathVariant?'Moving only the lower point in 114 still gives a close fit.':'Try changing the lower spot in 114. A close fit alone cannot identify the same surface detail.'),
      method:'I searched three boxes near the right edge for local peaks in the original green channel. I fitted each triple to the plane from five nearby marks. The displayed pairs were chosen after comparing all combinations. The check is the largest error at a reference mark omitted from its own plane fit. The upper and lower peaks in 110 merge with stronger smoothing.'}
  }
  if(ids.length===2){
    if(!studyFull)variant('Surrounding fits','All fits')
    const subset=fourthData.points.filter(p=>!pathVariant||p[3]>=0)
    const span=Math.max(...subset.map(p=>p[2]))
    const width=Math.max(...subset.flatMap(p=>subset.map(q=>Math.hypot(q[0]-p[0],q[1]-p[1]))))
    const rings=subset.map(([x,y,s,t])=>layerRing([x-189.5,y-1229.5],t>=0?c[0]:c[2],1.54,.39)).join('')
    const panels=frame('gap','J008',layerRing([20.25,23.25],c[1],1.32,.22),'114','Original reference')+
      frame('J015','J015',rings,'112',subset.length+' estimates')
    plot(['Farthest apart','Largest span'],[width,span],'Distance between estimates vs projected height of three rows · Photo 112 pixels')
    $('#pathPlot').classList.add('relief')
    return {panes:panels,legend:studyFull?['','','','Original crop']:['Surrounded','Reference',pathVariant?'':'Extrapolated'],
      heading:'Photo 112 cannot pin down the same point',
      body:subset.length+' estimates of the same point differ by up to '+width.toFixed(2)+' pixels. '+(pathVariant?'Even with matches surrounding the point, that spread exceeds the projected height of all three rows.':'One fit places the point far to the left. It relies on five distant matches.'),
      method:'I matched texture in the two original photos under ten settings. One had too few pairs. Four of the remaining nine surround the test position in 114. The nearest retained match is 286 original pixels away. This plane approximation may fail across the torn edges. Overlapping rings indicate similar estimates.'}
  }
  const row=+$('#nativeRow').value
  const [j,a,b,v]=d.profiles[row-859],values=gapData.down.values[j-184]
  const [u,z,w,h]=streakData.J008.tile
  const region=[570-u,843/4.5-z,10,10]
  const box='<rect x="'+(574-u)+'" y="'+(j-z)+'" width="1" height="1" fill="none" stroke="'+c[1]+'" stroke-width=".085"/>'
  const art='<rect x="18" y="'+(j*4.5-843)+'" width="4.5" height="4.5" fill="none" stroke="'+c[1]+'" stroke-width=".38"/>'+
    '<path d="M10 '+(row-843+.5)+'h21" stroke="white" stroke-width=".18"/>'+
    [a,b].map((k,i)=>layerRing([10.5+k,row-843+.5],c[2*i],1.15,.28)).join('')
  const right=frame('gap','J008',art,'4,608 px','Row '+row)
  const left=evidencePane('J008Streak',[w,h],region,'1,024 px','Row '+j,box,'','',region)
  const bars=v.map((val,i)=>'<rect x="'+(i*10+1)+'" y="'+(42-val*.3)+'" width="8" height="'+val*.3+'" rx=".8" fill="'+(i===a?c[0]:i===b?c[2]:i===10?c[1]:'#59728a')+'"/>').join('')
  const el=$('#pathPlot')
  el.hidden=false
  el.innerHTML='<span><strong>Green · Row '+row+'</strong>Columns 2575–2595</span><svg viewBox="0 0 210 43" preserveAspectRatio="none" aria-label="Original green values across the selected row">'+bars+'</svg><span><b style="color:'+c[0]+'">Left '+v[a]+'</b><b style="color:'+c[1]+'">Column 2585 · '+v[10]+'</b><b style="color:'+c[2]+'">Right '+v[b]+'</b></span>'
  return {panes:left+right,legend:studyFull?['','Reduced pixel','','Original crop']:['Left peak','Reduced pixel','Right peak'],
    heading:'Two bright traces flank the apparent gap',
    body:'In the reduced photo, green values are '+values.slice(1).join(' · ')+' across row '+j+'. Photo 114 at full size shows two peaks with a dark strip between them on all 14 rows. The gap in the bright pixels cannot establish a physical break.',
    method:'Drag the slider across the rows covered by reduced rows 191–193. The gold box spans one reduced pixel. The gold bar samples its nearest original column. The brightness profile uses the original green channel. The two peaks stay at least 37 levels above the trough. Four different resizing filters preserve the darker middle. The traces could come from different edges of one object.'}
}
