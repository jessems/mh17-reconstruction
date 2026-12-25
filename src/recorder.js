// The report specifies ordinal groups. This file never converts plotted pixels into sound samples.
let recording=false,testingSound=false,zoomedPlots=false,plotMarks=true,focusMic=-1
const audioNames=['Area','Captain','First officer','Observer']
const audioGroups=[1,1,2,3]
const micColors=['#80f5ec','#80f5ec','#ffce82','#ceb5ff']
const cvrLinks=link('dsb',46,'Figure 9')+' · '+link('app',50,'Appendix H')+' · '+link('dsb',111,'Analysis, pp. 111–112')
const recorderNotes=`
<h3>What can the recorder establish?</h3>
<p>The Dutch Safety Board (DSB) found two transients in the final 20 ms. The first lasted 2.1 ms and appeared only on the area microphone. Its spectrum suggested an electrical spike. It supplies no direction. The second lasted 2.3 ms and appears on all four channels. The separate 2.3 ms interval between peaks is also reported. Neither duration measures a delay between microphones. The DSB interpreted the second signal as arriving from outside, above the left cockpit, travelling aft. The report warns that channel latency matters. ${cvrLinks}</p>
<p><b>Our check.</b> The figures let us inspect the signals as printed. The original synchronised channels, calibrated delays and surveyed microphone positions were unavailable for this analysis. I tested the reported ordering of peak 2. CAM and P1 both precede P2, then OBS follows P2. I left the relative timing within the first group unspecified.</p>
<p><b>Printed plots.</b> The first large dark excursions in the four main-report panels occur 18.5, 18, 16.5 and 14.5 pixels before the midpoint of the two outer ticks. A different alignment on the white cursor gives a tie for CAM and P1. Testing two printings, two alignments, three contrast cutoffs, three centre rows and five amplitude thresholds reproduced the order in 118 of 180 settings. Twelve had a missing marker. These are changes to one illustration, without statistical independence. Correlation of the plotted pilot traces gave inconsistent lags. Only the reported groups enter the model.</p>
<h3>Test sources · assumptions</h3>
<p>The microphone diagram in ${link('dsb',112,'Figure 43')} is expressly schematic. Its red dot and wavefronts play no role in this test. The display places a trial midpoint 3 m aft and 1.2 m above the nose tip. The pilots are 0.6 m on either side, CAM is 0.6 m above the midpoint, and OBS is initially 1 m aft at pilot height. The drawing shows through the aircraft for clarity. Select a microphone to inspect its plot.</p>
<p>For a trial source S and microphone M, the model uses straight paths with time |S − M| / v plus a possible channel delay. The common speed of 340 m/s is an illustration. No allowance is made for the pressure front crossing the aircraft skin, different transmission paths or reflections. Channel bias bounds each unknown time offset independently. Two channels can move apart by twice that bound. A robust result retains each required inequality for every offset in the chosen range.</p>
<p><b>Why direction is better constrained than range.</b> For symmetric pilots at lateral coordinates −a and +a, the squared distance to P2 minus the squared distance to P1 equals −4aY. With direct propagation and equal channel delays, P1 first means the source is to the left. The difference contains no height or fore-aft distance. With equal CAM height and half-spacing, exact simultaneity between CAM and P1 would imply a height above the midpoint equal to the leftward displacement. The DSB gives a first group without a numerical tolerance.</p>
<p>Both the six-axis estimate and the ${link('dsb',142,'NLR estimate')} pass the default order test. A right reflection reverses the pilots. A lower reflection about pilot height and an inside example also pass the three inequalities. These controls test what the order alone can rule out. They do not explain the other physical evidence. The lower reflection also separates the first group more than the upper example does.</p>`
function audioCamera(){
  if(!testingSound)return [-34,42,[3.22,0,.98],7.4,5.65]
  const key=$('#soundSource').value
  if(key==='inside')return [-28,32,[3.28,0,1.28],4.8,4]
  return [-7,7,[1.65,0,key==='below'?-.45:3.04],10.2,8.65]
}
function arrivalTest(source,aft,bias=0){
  const microphones=[[3,0,1.8],[3,-.6,1.2],[3,.6,1.2],[3+aft,0,1.2]]
  const dist=microphones.map(pos=>mag3(sub(pos,source)))
  const times=dist.map(v=>(v-Math.min(...dist))/.340)
  const margin=Math.min(times[2]-Math.max(times[0],times[1]),times[3]-times[2])
  // Check all implied pairs including the transitive pairs for existence of an order.
  const gaps=[[0,2],[1,2],[2,3],[0,3],[1,3]].map(([i,j])=>times[j]-times[i])
  const possible=Math.min(...gaps)+2*bias>1e-9
  const robust=margin-2*bias>1e-9
  return {source,microphones,dist,times,margin,possible,robust}
}
function audioState(){
  return arrivalTest(recorder.sources[$('#soundSource').value],testingSound?+$('#obsAft').value:1,+$('#micBias').value)
}
function drawRecorder(){
  const {source,microphones}=audioState()
  // A transparent schematic through the shell, with labelled ordinal groups.
  ctx.fillStyle='#07172966';ctx.fillRect(0,0,cw,ch)
  const locs=microphones.map(project),s=project(source)
  const center=project([3,0,1.2])
  for(const point of locs)path([center,point],'#dbecffb5',1.15,[3,4])
  if(testingSound){
    locs.forEach((q,i)=>{
      path([s,q],'#021124aa',3)
      path([s,q],micColors[i],1.4,[6,3])
    })
    circle(s,11,'#e99c323a','#ffdb9e',1.5)
    circle(s,4,'#ffe2aa')
  }
  const small=cw<540, off=small?36:66
  const taken=[]
  const anchor=[[1,-1],[-1,1],[-1,-1],[1,1]]
  for(const [i,pos] of locs.entries()){
    const [x,y]=pos,el=$('#mic'+i),col=micColors[i]
    el.hidden=x<0||y<0||x>cw||y>ch
    if(el.hidden)continue
    const w=el.offsetWidth,h=el.offsetHeight
    const [ax,ay]=anchor[i]
    let rect
    for(const [dx,dy] of [[ax,ay],[ax,1.7*ay],[-ax,ay],[ax,-ay],[-ax,-ay]]){
      const u=clamp(x+dx*off-(dx<0?w:0),7,cw-w-7)
      const v=clamp(y+dy*off*.86-h/2,58,ch-h-64)
      rect=[u,v,u+w,v+h]
      if(!taken.some(([l,t,r,b])=>u<r+4&&u+w>l-4&&v<b+4&&v+h>t-4)&&
         ![...locs,...(testingSound?[s]:[])].some(([px,py])=>px>u-9&&px<u+w+9&&py>v-9&&py<v+h+9))break
    }
    taken.push(rect)
    const [u,v]=rect,end=[clamp(x,u,u+w),v+h*.5],joint=[mix(end[0],x,.32),end[1]]
    path([pos,joint,end],'#072235',3.6)
    path([pos,joint,end],col,1.3)
    el.style.transform='translate('+Math.round(u)+'px,'+Math.round(v)+'px)'
  }
  locs.forEach((q,i)=>{
    circle(q,12,micColors[i]+'25',micColors[i]+'99')
    circle(q,6,micColors[i],'#061526',2)
    hits.push([q,'mic',i])
  })
}
function updateRecorder(){
  $('#cvrOrder').hidden=testingSound
  $('#cvrTest').hidden=!testingSound
  $('#switchAudio').textContent=testingSound?'Show order':'Test sources'
  $('#cvrBadge').textContent=testingSound?'Model only · trial layout':'Schematic mic positions'
  const {times,possible,robust}=audioState()
  const bias=+$('#micBias').value
  const label=$('#orderMatch')
  label.textContent=robust?(bias?'Order holds throughout':'Matches reported order'):possible?'Order depends on bias':'Order fails'
  label.style.color=robust?ice:possible?gold:coral
  $('#aftValue').textContent=(+$('#obsAft').value).toFixed(2)+' m'
  $('#biasValue').textContent='±'+bias.toFixed(2)+' ms'
  $('#modelTimes').textContent='Model delays from first arrival · '+recorder.images.map((r,i)=>r.channel+' '+times[i].toFixed(2)).join(' · ')+' ms'
  recorder.images.forEach((m,i)=>{
    $('#mic'+i).innerHTML='<span>'+(testingSound?m.channel:audioGroups[i]+' · '+m.channel)+'</span>'+(testingSound?times[i].toFixed(2)+' ms':audioNames[i])
  })
}
function waveGraphic(r,mode,marks=false){
  const thumb=mode==='card',zoom=mode==='detail',w=r.width,h=r.height
  const rect=thumb?[r.ref-69,48,138,90]:zoom?[r.ref-38,40,56,106]:[0,0,w,h]
  const rule=marks?'<line x1="'+(r.mark+.5)+'" x2="'+(r.mark+.5)+'" y1="39" y2="146" stroke="#9d1742" stroke-width="1.2"/><line x1="'+(r.ref+.5)+'" x2="'+(r.ref+.5)+'" y1="39" y2="146" stroke="#14437a" stroke-dasharray="5 3"/>':''
  return '<svg role="img" aria-label="Published '+r.channel+' waveform" viewBox="'+rect.join(' ')+'" preserveAspectRatio="'+(thumb||zoom?'none':'xMidYMid meet')+'"><image width="'+w+'" height="'+h+'" href="'+photos['dsb'+r.channel]+'"/>'+rule+'</svg>'
}
function showPlots(){
  $('#cvrZoom').textContent=zoomedPlots?'Full plots':'Align & zoom'
  $('#cvrMarks').textContent=plotMarks?'Hide marks':'Mark peaks'
  $('#cvrPlots').classList.toggle('enlarge',zoomedPlots)
  $('#cvrPlots').innerHTML=recorder.images.map((r,i)=>'<figure style="--mic:'+micColors[i]+'"><figcaption>'+r.channel+' · '+audioNames[i]+'<span>'+(plotMarks?(r.mark-r.ref).toFixed(1)+' px':'Group '+audioGroups[i])+'</span></figcaption>'+waveGraphic(r,zoomedPlots?'detail':'full',plotMarks)+'</figure>').join('')
  $('#cvrExplain').textContent=(focusMic>=0?audioNames[focusMic]+' microphone · '+recorder.images[focusMic].channel+'. ':'')+(plotMarks?'Red marks the first large plotted excursion in the search window. Blue is the midpoint between the outer time labels. Offsets are in image pixels. ':'Yellow arrows were added by the investigators. ')+(zoomedPlots?'The same 56-column window is stretched horizontally in each row. ':'')+'These are published plots, with no playable audio.'
}
function openRecord(i=-1){
  focusMic=i
  zoomedPlots=false;plotMarks=true
  showPlots()
  $('#cvrDialog').showModal()
  $('#cvrDialog').scrollTop=0
  if(i>=0){
    const fig=all('#cvrPlots figure')[i]
    fig.style.outline='2px solid '+micColors[i]
    fig.style.outlineOffset='3px'
    if(mobile.matches)fig.scrollIntoView({block:'nearest'})
  }
}
function initRecorder(){
  $('#mode').value=({'#cvr':'cvr','#lines':'lines','#map':'map'})[location.hash]||'photos'
  $('#micLabels').innerHTML=recorder.images.map((r,i)=>'<button class="micLabel" id="mic'+i+'" data-mic="'+i+'" style="--mic:'+micColors[i]+'"></button>').join('')
  $('#micCards').innerHTML=recorder.images.map((r,i)=>'<button data-mic="'+i+'" style="--mic:'+micColors[i]+'"><b>'+audioGroups[i]+' · '+r.channel+'<span>'+audioNames[i]+'</span></b>'+waveGraphic(r,'card')+'</button>').join('')
  all('[data-mic]').forEach(b=>b.onclick=()=>openRecord(+b.dataset.mic))
  $('#plotSources').innerHTML=cvrLinks
  $('#openPlots').onclick=$('#plotLink').onclick=()=>openRecord()
  $('#cvrZoom').onclick=()=>{zoomedPlots=!zoomedPlots;showPlots()}
  $('#cvrMarks').onclick=()=>{plotMarks=!plotMarks;showPlots()}
  $('#switchAudio').onclick=()=>{testingSound=!testingSound;updateRecorder();setView()}
  $('#testHelp').onclick=()=>{$('#reader').innerHTML=pastNotes;$('#method').showModal();$('#method').scrollTop=$('#reader h3:nth-of-type(2)').offsetTop-60}
  $('#soundSource').onchange=()=>{updateRecorder();setView()}
  $('#obsAft').oninput=$('#micBias').oninput=()=>{updateRecorder();refresh(false)}
}
