// Compare brightness to the two adjacent columns at native working resolution.
function inspectGap(compare){
  const mode=$('#gapMode').value,slider=$('#gapRow'),plot=$('#pathPlot')
  const y=compare?192:+slider.value
  const d=gapData[compare?'down':mode],a=d.line[0],b=d.line[1]
  const c=layerColours,[x,l,m,r]=d.values[y-184]
  function contrast([,left,v,right]){
    if(v>Math.max(left,right))return v-Math.max(left,right)
    if(v<Math.min(left,right))return v-Math.min(left,right)
    return 0
  }
  const tint=v=>v>0?c[0]:v<0?c[2]:'#adc0ce'
  const change=contrast(d.values[y-184])
  const box=(x,y,w,h,colour,stroke)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="none" stroke="'+colour+'" stroke-width="'+stroke+'"/>'
  const circle=(u,v,size,col)=>layerRing([u+.5,v+.5],col,size,size*.18)
  const [ox,oy,w,h]=streakData.J008.tile
  const crop=(id,tile,view,title,note,art,context)=>{
    if(studyFull&&context)return evidencePane(id,[1024,576],context,title,note,art,'','',context)
    const [xx,yy,ww,hh]=tile,rect=[view[0]-xx,view[1]-yy,...view.slice(2)]
    return evidencePane(id+(id==='J008'?'Streak':'Gap'),[ww,hh],rect,title,note,
      '<g transform="translate('+(-xx)+' '+(-yy)+')">'+art+'</g>','','',rect)
  }
  const at=j=>(a*j+b+.5)+' '+(j+.5)
  const width=studyFull?1.25:.17
  let art=''
  if(!compare){
    art='<path d="M'+at(184)+'L'+at(206)+'" fill="none" stroke="#ffce86" stroke-width="'+width+'" stroke-dasharray="'+(width*3)+' '+(width*2)+'"/>'
    for(const [u,v] of d.points){
      art+=circle(u,v,width*2.35,c[1])
    }
  }
  art+=box(x-1,y,3,1,'white',width)
  art+=circle(x,y,studyFull?6:2.6,compare?c[2]:tint(change))
  const left=crop('J008',[ox,oy,w,h],[554,177,44,34],'114 · Side view','Row '+y,art,streakData.J008.context)
  if(compare){
    const points=gapData.locations[pathVariant?30:0]
    const dist=Math.max(...points.flatMap(p=>points.map(q=>Math.hypot(p[0]-q[0],p[1]-q[1]))))
    const dots=points.map(([u,v],i)=>circle(u,v,studyFull?2.1:.54,c[i%2])).join('')
    const right=crop('J015',gapData.tile,pathVariant?gapData.tile:[45,271,23,18],'112 · Wider view','4 estimates',dots,[0,205,196,150])
    plot.hidden=false
    plot.innerHTML='<span><strong>Farthest estimates · '+dist.toFixed(2)+' px apart</strong>Extra mask · '+(pathVariant?30:0)+' px</span>'
    return {panes:left+right,legend:['Local fit','Panel fit','Reference pixel'],
      heading:'Photo 112 cannot settle the gap',
      body:'The four rows in 114 span only about one pixel here. The estimates disagree by more than that. The circles show where the same pixel might appear. No point in 112 was picked as its match.',
      method:'The direct fit retained only four matches. I used photos 110 and 111 as intermediate views. Each route starts with a local or wider panel fit and ends with a texture match to 112. I excluded feature centres around the tear for texture matching. Wider mask expands those exclusions by 30 pixels. Each result assumes the map also applies at the gap. The spread is a sensitivity check.'}
  }
  const labels=[l,m,r].map((value,i)=>'<text x="'+(x+i-.5)+'" y="'+(y+.62)+'" text-anchor="middle" font-size=".34" font-weight="bold" stroke="#000" stroke-width=".064" paint-order="stroke" fill="white">'+value+'</text>').join('')
  const cells=box(x-1,y,3,1,'white',.036)+box(x,y,1,1,tint(change),.062)+labels
  const note=change>0?'Brighter':change<0?'Darker':'Mixed or tied'
  const right=crop('J008',streakData.J008.tile,[x-2,y-1.5,5,4],'Column '+x,note,cells)
  plot.hidden=false
  const bars=d.values.map((v,i)=>{
    const z=contrast(v),n=i+184
    return '<button data-gap="'+n+'" aria-label="Row '+n+', contrast '+z+'" aria-pressed="'+(y===n)+'" title="Row '+n+' · '+z+'"><i style="background:'+tint(z)+';height:'+Math.max(3,Math.abs(z)*.55)+'%;'+(z<0?'top':'bottom')+':50%"></i></button>'
  }).join('')
  plot.innerHTML='<span>184 <strong>Row '+y+' &nbsp; · &nbsp; Green &nbsp; '+l+' &nbsp; '+m+' &nbsp; '+r+'</strong>206</span><div id="gapBars">'+bars+'</div>'
  slider.setAttribute('aria-valuetext','Row '+y+', '+note+', green values '+[l,m,r].join(', '))
  all('#gapBars button').forEach(el=>el.onclick=()=>{slider.value=el.dataset.gap;updateStudy();slider.focus({preventScroll:true})})
  const up=mode==='up',skip=mode==='without_190',fine=mode==='quadratic_down'
  const heading=fine?'Estimating between pixels changes the slope':up?'Looking back up finds six of seven peaks':skip?'One pixel changes the prediction':'The bright spots line up across three dark rows'
  const body=fine?'I used the two neighbouring values to estimate each peak between pixels. This line lands on three of twelve lower peaks. The fit is sensitive to how we read a bright spot only a pixel or two wide.':up?'The ten lower points predict six upper peaks exactly. The seventh is one column away. All seven remain within one pixel when I remove any one lower point.':skip?'The first six points all fall in column 573. Without the seventh point, the prediction goes straight down and finds just two of twelve lower peaks.':'In rows 191–193 the centre pixel is darker than both neighbours. Farther down, the line predicts a bright peak in all 12 rows. Choose Skip row 190 to see how much the fit depends on one point.'
  return {panes:left+right,legend:['Brighter','Fit points','Darker'],heading,body,
    method:'Drag the slider or select a bar to inspect a row. The right view enlarges the white box and its surroundings. Numbers are green values from 0 to 255. Bars show the difference from the closer neighbour in brightness when the centre is above or below both, and zero otherwise. I fitted column against row and rounded to the nearest column. The dashed line can miss an input point when rounded, as in row 190 in Top down. Of 1,021 horizontal placements on rows 195–206, only the original Top down pattern peaks on all 12. There are 15 more such placements elsewhere in this frame. Peak centres fits a parabola to three values per row. The photos leave physical continuity open.'}
}
