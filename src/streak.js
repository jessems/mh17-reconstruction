// The small PNGs preserve each decoded JPEG pixel. SVG pixel centres are at
// half-integers. The raw coordinates in the ledger index the pixel from zero.
let streakRow=0
function inspectStreak(ids){
  const colours=layerColours
  const plot=$('#pathPlot')
  plot.hidden=false
  plot.classList.add('streak')
  const mode=$('#streakMode').value
  const line=mode==='lines', aligned=mode==='align'
  const rings=(p,i,r,w)=>layerRing(p,colours[i]||'#fff',r,w)
  const label=d=>String(d.photo)
  const seg=(p,q,col,w,dash=false)=>'<path d="M'+p.join(' ')+' L'+q.join(' ')+'" fill="none" stroke="'+col+'" stroke-width="'+w+'" '+(dash?'stroke-dasharray="'+(3*w)+' '+(2*w)+'"':'')+'/>'
  const traces=d=>[d.ridge,d.warm]
  function slice(d){
    const y=d.row+streakRow
    const peak=t=>t.points.find(p=>p[1]===y)
    return {y,peaks:[d.pair?peak(d.ridge):null,peak(d.warm)]}
  }
  function alignedPanel(id,d){
    const a=d.alignment
    if(studyFull){
      const art=a.anchors.map((p,i)=>rings(p,i?3:2,6,1)).join('')
      return evidencePane(id,[1024,576],d.context,d.photo+' · Original','4 references','<g transform="translate(.5 .5)">'+art+'</g>','','',d.context)
    }
    const [x,y,w,h]=d.tile, [u,v]=a.h
    const matrix=[u[0],v[0],u[1],v[1],...[u,v].map(row=>row[0]*(x-.5)+row[1]*(y-.5)+row[2])]
    const bounds=[-14,-16,26,19.5]
    const art='<g opacity=".7">'+seg([-14,a.y],[12,a.y],'white',.085,true)+'</g>'+
      rings([a.x[0],a.y],1,.71,.14)+rings([a.x[1],a.y],0,.71,.14)+rings([0,0],2,1.1,.15)
    const title=d.photo+' · Aligned'
    const note=a.x[0]>a.x[1]?'Warm on right':'Warm on left'
    // Transform only the image. The overlay is already in the reference frame.
    return evidencePane(id+'Streak',[w,h],bounds,title,note,art).replace('<image ','<image transform="matrix('+matrix.join(' ')+')" ')
  }
  function guides(d){
    const [x,y,w,h]=d.tile, scale=w/56, width=scale*(studyFull?.85:.29)
    const [mx,my]=d.middle
    let art=''
    if(line){
      traces(d).forEach((t,i)=>{
        const at=y=>[mx+t.dx+t.slope*(y-my),y]
        const last=t.points.at(-1)[1]
        for(let j=1;j<t.points.length;j++){
          const a=t.points[j-1][1],b=t.points[j][1]
          art+=seg(at(a),at(b),colours[i],width,b-a>1)
        }
        if(last<my)art+=seg(at(last),at(my),colours[i],width,true)
        for(const p of t.points)art+=rings(p,i,width*1.2,width*.6)
        art+=rings(at(my),i,width*2.5,width)
      })
    }else{
      const row=slice(d)
      art+='<g opacity=".65">'+seg([x,row.y],[x+w-1,row.y],'white',width*.55,true)+'</g>'
      row.peaks.forEach((p,i)=>{if(p)art+=rings(p,i,width*5,width)})
    }
    art+=rings(d.middle,2,studyFull?width*5:2,width)
    return '<g transform="translate(.5 .5)">'+art+'</g>'
  }
  function panel(id){
    const d=streakData[id], [x,y,w,h]=d.tile
    if(aligned)return alignedPanel(id,d)
    const title=label(d)+' · '+(id==='J008'?'Side view':'Outside')
    if(studyFull)return evidencePane(id,[1024,576],d.context,title,'P06',guides(d),'','',d.context)
    const note=line?'Straight fits':'Row '+(d.row+streakRow)
    const art='<g transform="translate('+(-x)+' '+(-y)+')">'+guides(d)+'</g>'
    return evidencePane(id+'Streak',[w,h],[0,0,w,h],title,note,art)
  }
  function profile(d){
    const g=d.profile[1+streakRow],{peaks}=slice(d)
    const point=i=>[6+288*i/(g.length-1),49-g[i]*.18]
    const pts=g.map((v,i)=>point(i).join(',')).join(' ')
    const dots=(studyMarks?peaks:[]).map((p,i)=>{
      if(!p)return ''
      const ix=p[0]-d.tile[0],[x,y]=point(ix)
      const labelX=x+(peaks[0]?(p[0]<peaks[1-i][0]?-9:9):0)
      return '<circle cx="'+x+'" cy="'+y+'" r="4" stroke="#091525" fill="'+colours[i]+'"/><text font-size="13" text-anchor="middle" fill="'+colours[i]+'" x="'+labelX+'" y="'+Math.max(10,y-7)+'">'+g[ix]+'</text>'
    }).join('')
    const distance=peaks[0]?peaks[1][0]-peaks[0][0]:0
    const caption=distance?Math.abs(distance)+' px '+(distance<0?'left':'right'):'No stable pair'
    return '<div><span>Warm peak <strong>'+caption+'</strong></span><svg viewBox="0 0 300 53" role="img" aria-label="Green channel across photo '+label(d)+', row '+(d.row+streakRow)+'"><polygon points="6,49 '+pts+' 294,49" fill="#7899ad" opacity=".18"/><polyline points="'+pts+'" fill="none" stroke="#b7c9d6" stroke-width="1.5"/>'+dots+'</svg></div>'
  }
  function misses(d){
    return '<div>'+traces(d).map((t,i)=>{
      const dist=Math.abs(t.dx)
      return '<span>'+(i?'Warm':'Nearby')+' <strong>'+dist.toFixed(1)+' px '+(t.dx<0?'left':'right')+'</strong></span><i style="--bar:'+colours[i]+';--amount:'+5*dist+'%"></i>'
    }).join('')+'</div>'
  }
  if(mode==='gaps'){
    const d=streakData.J008, [x,y,w,h]=d.tile, [mx,my]=d.middle
    const tests=d.gaps.slice().reverse()
    function gapPanel({count,normal:[nx,ny],offset},i){
      const selected=d.ridge.points.slice(0,count)
      const at=v=>[mx+(offset-ny*(v-my))/nx,v]
      const width=studyFull?.85:.19
      let art=seg(at(selected[0][1]-1),at(my+2),colours[1],width,true)
      for(const p of selected)art+=rings(p,0,width*1.9,width*.84)
      art+=rings(d.middle,2,2,width)
      const title=i?'114 · All rows':'114 · Upper run', note=count+' points'
      if(studyFull)return evidencePane('J008',[1024,576],d.context,title,note,'<g transform="translate(.5 .5)">'+art+'</g>','','',d.context)
      return evidencePane('J008Streak',[w,h],[558-x,180-y,40,30],title,note,'<g transform="translate('+(.5-x)+' '+(.5-y)+')">'+art+'</g>')
    }
    plot.innerHTML=tests.map(t=>'<div><span>Miss <strong>'+t.error.toFixed(2)+' px</strong></span><i style="--bar:'+colours[0]+';--amount:'+t.error*24+'%"></i></div>').join('')+'<small>Smallest possible worst miss for a line touching the pink circle · limit tested 1 px</small>'
    return {panes:tests.map(gapPanel).join(''),legend:['Selected pixels','Best line to target','2 px radius'],
      heading:'The gap changes the answer',
      body:'Follow the blue dots down to the first gap. A line through the upper group can reach the pink circle within our tolerance. Include the lower dots and it misses some by almost four pixels. We cannot tell whether the dots belong to one object.',
      method:'Both panels show photo 114. I allowed any line touching the pink disk and minimised its largest perpendicular distance from a selected pixel centre. The upper seven points end at row 190. Four rows fall below the original threshold before the next group. See Across the gap for their values. A short run allows many directions. A possible fit does not establish contact.'}
  }
  if(aligned){
    const delta=streakData.J008.alignment.delta
    const caption=studyFull?'Shifts measured in the aligned detail · in pixels of photo 110':'Apparent sideways shift at the dotted line · measured on the scale of photo 110'
    plot.innerHTML=[1,0].map(i=>'<div><span>'+(i?'Nearby peak':'Warm streak')+'<strong>'+Math.abs(delta[i]).toFixed(1)+' px shift</strong></span><i style="--bar:'+colours[1-i]+';--amount:'+Math.abs(delta[i])*9+'%"></i></div>').join('')+'<small>'+caption+'</small>'
    return {panes:ids.map(panel).join(''),legend:studyFull?['','','Middle mark','Reference points']:['Nearby peak','Warm streak','Middle mark'],
      heading:studyFull?'How the photos line up':'The warm streak appears to change sides',
      body:studyFull?'I held the dark mark fixed and used the three white points to match the views. Choose Detail to see the result.':'Keep your eye on the pink circle. The amber detail shifts from left of the blue peak to its right. Different depths could explain this, but a moving highlight could too. The photos cannot tell us whether the streak touches the dark mark.',
      method:'I held the middle mark fixed, used three nearby points to match scale and angle, then compared both traces at a shared height. The overlap is only 1.35 pixels high at the scale of photo 110. Across five alignments the warm streak moved 7.8 to 10.8 pixels. The other peak moved at most 1.6 pixels. Context shows the references. Choose Pixel rows to inspect the original samples or Extend lines to test a straight connection. Neither the material nor its distance from the panel is known.'}
  }
  const desc=line?'Horizontal miss at the height of the middle mark. Dashes span gaps and extensions.':'Green channel, 0–255. Compare the same row as the dotted guide.'
  plot.innerHTML=ids.map(id=>(line?misses:profile)(streakData[id])).join('')+
    '<small>'+desc+'</small>'
  const step=$('#streakStep')
  step.hidden=line||!studyMarks||studyFull
  step.querySelectorAll('button').forEach(b=>toggle(b,Number(b.dataset.step)===streakRow))
  const heading=line?'Both full sets miss the centre in 114':pathVariant?'Photo 110 cannot separate the two peaks reliably':'The warm streak changes sides'
  const body=line?'One fit passes left and the other right. No line reaches within two pixels of the centre while staying within one pixel of every point in either set in 114. Choose Test gaps to see why the upper blue points alone allow a connection.':pathVariant?'In photo 110 the two selections fall in one pixel column on different rows. This view alone could make them look continuous. Photos 111 and 114 resolve two peaks.':'In 111 the warm streak is left of a nearby bright peak. In 114 it is on the right. The change could reflect depth or shifting highlights. We cannot tell which detail, if any, touches the dark patch.'
  const method='I searched three consecutive pixel rows for a second peak on either side of the warm streak. I used unadjusted working pixels. In 110 both traces fall at the same horizontal position on different rows. The lines show separate fits of horizontal position against height. I also tested all line angles in 0.01° steps. In 114 a line reaching within two pixels of the centre needs at least '+streakData.J008.warm.slack.toFixed(2)+' pixels of leeway along the warm streak or '+streakData.J008.ridge.slack.toFixed(2)+' along the adjacent trace. Those tolerances are test choices. The dashed extensions are image guides only. A bend, shadow or reflection could change the result. The 3D locator remains schematic.'
  return {panes:ids.map(panel).join(''),legend:['Nearby peak','Warm streak','Middle mark'],heading,body,method}
}
