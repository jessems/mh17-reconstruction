// Compare measured endpoints with a third image prediction. All coordinates
// are in the original 1024-pixel frame, independent of the schematic locator.
function inspectThird(ids,test,mode,plot){
  const line=mode==='line',d=threeData[test],photo=streakData[test].photo
  const colours=layerColours
  const region={J012:[423,348,26,22],J007:[66,382,35,29],J008:[555,178,44,36]}
  const wide={J012:[370,311,156,184],J007:[0,334,180,242],J008:[471,136,220,336]}
  const sample=mode==='weak'||mode==='extra'?mode:'last'
  const misses=streakData[test].ridge.points.map(([x,y])=>Math.abs(d.line[0]*x+d.line[1]*y+d.line[2]))
  function panel(k){
    const v=streakData[k],t=threeData[k],target=k===test
    const [tx,ty,w,h]=v.tile,[x,y,r,s]=region[k]
    const a=(studyFull?wide[k][2]:r)/35
    const ring=(q,i,size)=>layerRing(q,colours[i],size*a,.19*a)
    let art='',note='Input'
    if(studyFull)art+=t.controls.map(p=>layerRing(p,'#fff',.62*a,.14*a)).join('')
    if(line){
      for(const p of v.ridge.points)art+=ring(p,target?2:0,.42)
      if(target){
        const [u,v,c]=t.line
        const pos=j=>[(-c-j*v)/u,j].join(' ')
        art+='<path d="M'+pos(y+1)+' L'+pos(y+s-1)+'" stroke="'+colours[1]+'" stroke-width="'+.25*a+'" stroke-dasharray="'+.75*a+' '+.42*a+'"/>'
        note='Prediction'
      }
    }else{
      const [px,py,qx,qy,delta]=t[mode]
      if(target){
        art+='<path d="M'+px+' '+py+' L'+qx+' '+qy+'" stroke="white" stroke-width="'+.18*a+'" stroke-dasharray="'+.43*a+' '+.28*a+'"/>'
        art+=ring([qx,qy],1,1.52)
        note=delta.toFixed(2)+' px miss'
      }
      art+=ring([px,py],target?2:0,.91)
    }
    const title=v.photo+(target?' · Test':'')
    if(studyFull)return evidencePane(k,[1024,576],wide[k],title,note,'<g transform="translate(.5 .5)">'+art+'</g>','','',wide[k])
    return evidencePane(k+'Streak',[w,h],[x-tx,y-ty,r,s],title,note,'<g transform="translate('+(.5-tx)+' '+(.5-ty)+')">'+art+'</g>')
  }
  const heading=line?'A line can fit even if its ends differ':mode==='first'?'The upper spots agree within the landmark errors':mode==='extra'?'Photo 114 has a peak beyond the original search window':mode==='weak'?'The brightness cutoff changes the last spot':test==='J012'?'A close prediction hides a poor input match':'The lower spots disagree'
  let body
  if(line){
    const m=Math.max(...misses)
    body='The two input lines predict the dashed line in '+photo+'. The farthest pink point is '+m.toFixed(2)+' pixels from it. This test allows the visible ends to slide along the line.'
    plot(['Mean miss','Largest miss','Landmark max'],[misses.reduce((a,b)=>a+b)/misses.length,m,d.maxCheck],'Line distances are perpendicular. Landmark errors measure point positions.')
  }else{
    const [x,y,u,v,miss,input]=d[mode]
    const inputNote='Largest input error '+input.toFixed(2)+' px · Nine landmarks checked separately'
    plot(['Upper spot',mode==='weak'?'Fainter spot':mode==='extra'?'Extra row':'Lower spot','Landmark max'],[d.first[4],d[sample][4],d.maxCheck],inputNote)
    body='In '+photo+', the prediction misses the selected pixel by '+miss.toFixed(2)+' px. '
    if(mode==='first')body+='That is compatible with a common point. Many nearby combinations also fit.'
    else if(mode==='extra')body+='Another bright spot passes the same test at row 207 in 114. This changes which pixel we compare and shows why a selection boundary can look like an endpoint.'
    else if(mode==='weak')body+='Allowing fainter peaks moves the last selected spot in 111 down three rows. Its identity remains uncertain.'
    else if(test==='J012')body+='But fitting the two input spots takes a shift of up to '+input.toFixed(2)+' px. The close prediction alone is misleading.'
    else body+='The largest error at nine nearby landmarks is '+d.maxCheck.toFixed(2)+' px. The last bright pixels may mark different parts of the same detail.'
  }
  return {panes:ids.map(panel).join(''),legend:['Input',line?'Predicted line':'Predicted point',line?'Measured peaks':'Selected pixel',studyFull?'Landmarks':''],heading,body,
    method:'I matched 71 details outside the tear across the three photos, then used two views to predict the third. The predicted spot assumes both inputs show one fixed point. The line test assumes one straight detail. Context shows nine separate checks. The brightest visible edge can change with the view. No distance, material or direction of travel follows from these fits.'}
}
