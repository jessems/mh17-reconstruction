// The inspection overlays live in the original image coordinates. No world
// coordinate, prior trajectory, direction of travel or assumed origin is used.
let studyTab='frame',studyMarks=true,studyLine=false,studyFull=false
const layerColours=['#82f4ff','#ffca78','#ffa2d0']
function layerRegion(points,col,w){
  const outline=points.map(p=>p.join(',')).join(' ')
  return '<polygon points="'+outline+'" fill="none" stroke="#071420" stroke-width="'+(w*2.1)+'"/><polygon points="'+outline+'" fill="'+col+'" fill-opacity=".065" stroke="'+col+'" stroke-width="'+w+'"/>'
}
function layerRing(pt,col,rad,w){
  return '<circle cx="'+pt[0]+'" cy="'+pt[1]+'" r="'+rad+'" fill="none" stroke="#081621" stroke-width="'+w*2+'"/><circle cx="'+pt[0]+'" cy="'+pt[1]+'" r="'+rad+'" fill="none" stroke="'+col+'" stroke-width="'+w+'"/>'
}
function evidencePane(id,size,crop,title,note,art,transform='',extraImage='',context=null){
  const [w,h]=size
  const viewBox=studyFull?(context||[0,0,w,h]):crop
  return '<figure class="layerFrame"><svg role="img" aria-label="'+title+'" viewBox="'+viewBox.join(' ')+'" preserveAspectRatio="xMidYMid meet"><g transform="'+(studyFull?'':transform)+'"><image width="'+w+'" height="'+h+'" preserveAspectRatio="none" href="'+photos[id]+'"/>'+extraImage+(studyMarks?art:'')+'</g></svg><figcaption><b>'+title+'</b><span>'+note+'</span></figcaption></figure>'
}
function legendEntry(name,i){return '<span><i style="--tag:'+(layerColours[i]||"#fff")+'"></i>'+name+'</span>'}
function wideTest(key){return key==='span'||key.startsWith('swap')}
function framePanel(v,key){
  const F=v==='F',test=layerStudy.views[v][key]
  const middle=key==='centre'
  const size=F?[1836,1192]:[1080,360]
  const crop=wideTest(key)?(F?[824,514,912,256]:[506,171,499,181]):F?(middle?[777,485,341,328]:[1450,449,348,327]):(middle?[472,192,183,165]:[855,145,185,178])
  const stroke=studyFull?(F?4.6:3):wideTest(key)?(F?2.6:1.5):F?1.85:1.1
  const pts=layerStudy.views[v].hulls
  let art=test.ids.map((k,i)=>layerRegion(pts[k],layerColours[i],stroke)).join('')
  if(studyLine){
    const [x,y,b]=test.line
    const points=Math.abs(x)>=Math.abs(y)?
      [crop[1]+crop[3]*.05,crop[1]+crop[3]*.95].map(z=>[(b-y*z)/x,z]):
      [crop[0]+crop[2]*.04,crop[0]+crop[2]*.96].map(z=>[z,(b-x*z)/y])
    const p=' points="'+points.join(' ')+'" stroke-dasharray="'+stroke*3+' '+stroke*2+'"'
    art+='<polyline'+p+' stroke="#041421" stroke-width="'+stroke*2.4+'"/><polyline'+p+' stroke="white" stroke-width="'+stroke*1.2+'"/>'
  }
  return evidencePane('frame'+v,size,crop,v+' · '+(F?'Fig. 15':'Fig. 3.5'),studyMarks?'Padding '+test.pad.toFixed(2)+' px':'Marks hidden',art)
}
function sensitivityChart(){
  const keys=Object.keys(layerStudy.views.F).filter(k=>layerStudy.views.F[k].ids)
  const rows=[['Centres only','point',0],['75% outlines','inner',0],['Traced outlines','pad',0],['Outlines + 2 px','pad',2],['Enclosing boxes','box',0]]
  return '<div id="layerSensitivity"><b>Combinations admitting a line in both images</b>'+rows.map(([label,field,limit])=>{
    const count=keys.filter(k=>Object.values(layerStudy.views).every(v=>v[k][field]<=limit)).length
    return '<span>'+label+'</span><i style="--pct:'+100*count/keys.length+'%"></i><span>'+count+' / '+keys.length+'</span>'
  }).join('')+'</div>'
}
function studyFrame(){
  const key=$('#layerSet').value,mid=key==='centre',round=key==='round'
  $('#layerPanels').innerHTML=framePanel('F',key)+framePanel('G',key)
  const f=layerStudy.views.F[key],g=layerStudy.views.G[key]
  const names=['upper opening','lower mark','brown patch','irregular tear','round mark','notch','brown patch']
  $('#layerLegend').innerHTML=f.ids.map((k,i)=>legendEntry(marksRead.features[k]+' · '+names[k],i)).join('')+(studyLine&&studyMarks?'<span>– – Image fit only</span>':'')
  const heading=mid?'A near miss in both views':key==='span'?'A third alignment across the frame':wideTest(key)?'A gap in '+(g.pad&&f.pad?'both views':f.pad?'view F':'view G'):'Two possible alignments on the right'
  const detail=mid?'No straight line touches all three outlines in either photo. Expanding each outline by '+f.pad.toFixed(2)+' px in F and '+g.pad.toFixed(2)+' px in G closes the gaps. The result depends on where the edges are drawn.':
    round?'The round mark and the neighboring tear each pass this test. The round mark also falls within 3.3 px of the midpoint between two fasteners in each view. It could be a fastener position.':
    key==='span'?'The tear on the right also lines up with two marks in the centre in both views. Three of the twelve combinations pass. Alignment alone cannot tell us which marks belong together.':
    wideTest(key)?'This combination fails the straight-line test on the outlines as drawn. The labels give the smallest expansion needed in each image. The result can change with the outlines or the position of the material.':
    'A line can touch the tear, the notch and the brown patch in each image. Substituting the adjacent round mark also works. The photographs do not select a unique pairing.'
  $('#layerSummary').innerHTML='<b>'+heading+'</b><p>'+detail+'</p><p>The brown patch is a colour change of unknown cause. None of these marks establishes travel through two distinct layers.</p>'
  $('#layerExplain div').innerHTML='<p>I matched 16 control features between the photos. Seven other marks had a median projection error of '+layerStudy.frame.withheldMedian.toFixed(2)+' pixels in G. The images show the same side of the frame. Neither view gives a surveyed depth.</p><p>In an ideal pinhole image a straight path projects to a line, or to a point if viewed end-on. Test line shows the line that best overlaps the three outlined regions in each view. Padding is the smallest expansion needed along both pixel axes. Zero means the line can touch all three. Using only their centres requires '+f.point.toFixed(1)+' and '+g.point.toFixed(1)+' px of padding respectively. Shrinking each outline to 75% of its width and height around its centre gives '+f.inner.toFixed(2)+' px in F and '+g.inner.toFixed(2)+' px in G. These are sensitivity checks. Edge readings, lens effects and movement of material remain uncertain.</p><p>I tested every combination of one of three upper features, one of two ledge marks and one of two brown patches. Three of the twelve combinations pass without expansion in both images. The fits are independent in each view. No calibrated 3D line has been recovered.</p>'+sensitivityChart()+'<p>The 2 px expansion is an illustration. No measurement of edge uncertainty is available. The combinations share marks, so these counts give no probability of a match.</p><p>These tests cannot establish which mark came first, whether a single object made them or whether it deflected. The direction annotations and camera models in earlier work are excluded.</p><p>'+link('nlr',20,'F · NLR Fig. 15')+' &nbsp; '+link('tno',8,'G · TNO Fig. 3.5')+' · detail cropped from the photograph</p>'
}
function studyNested(){
  const r=marksRead
  const overlay=[r.recess,r.inner,r.notch].map((p,i)=>layerRegion(p,layerColours[i],studyFull?2.8:1.8)).join('')
  $('#layerPanels').innerHTML=evidencePane('recess',[557,520],[151,78,389,360],'D · Fig. 47','Frame detail',overlay)+evidencePane('backing',[860,962],[23,76,790,751],'E · Fig. 9','Separate detail',layerRing([388,410],layerColours[0],126,4))
  $('#layerLegend').innerHTML=['D · exposed area','D · dark opening','D · adjacent notch'].map(legendEntry).join('')+'<span>E · ring marks the backing</span>'
  $('#layerSummary').innerHTML='<b>Visible material behind a torn edge</b><p>In D a dark opening and a smaller notch lie inside a larger irregular area. In E a torn edge exposes a surface with a curved line. I cannot identify a second through-hole there.</p><p>These are separate details. Neither supplies an independently matched pair of strikes or the separation between layers.</p>'
  $('#layerExplain div').innerHTML='<p>The apparent opening in D has a centre near (318, 256) px. The other dark notch is near (261, 247) px. The larger torn area has no identifiable impact centre. A gap in the material might also include tears produced after the initial damage. Neither view establishes whether an object changed direction.</p><p>'+link('dsb',122,'D · DSB Fig. 47')+' &nbsp; '+link('nlr',17,'E · NLR Fig. 9')+'</p><p>I also checked the rear engine inlet pictures in '+link('dsb',60,'DSB Fig. 17')+' and '+link('nlr',30,'NLR Fig. 29')+'. The tear and background coincide after scaling and shifting the image. I counted a single effective viewpoint. The front and rear marks remain unpaired.</p>'
}
function studyField(){
  const i=$('#layerField').selectedIndex,r=photoChecks[i],c=marksRead.field[i+photoData.controls.length]
  const loc=[r.a,r.b,c],dims=[[999,836],[1224,842],[2000,1345]]
  $('#layerPanels').innerHTML=['010','dsb33','field'].map((id,j)=>{
    const [x,y]=loc[j],a=[94,77,110][j],rad=[18,15,22][j]
    let art=layerRing(loc[j],layerColours[0],rad,studyFull?(j===2?5:3):1.3)
    if(i===13&&j===2)art+=layerRing(marksRead.fieldAlternative,layerColours[1],18,studyFull?5:1.4)
    return evidencePane(id,dims[j],[x-a,y-a*.74,2*a,1.48*a],['A · Fig. 12','B · Fig. 33','C · Field'][j],x+', '+y+' px',art)
  }).join('')
  $('#layerLegend').innerHTML=legendEntry(r.id+' · '+r.name,0)+(i===13?legendEntry('Alternative on torn edge',1):'')
  const counts=layerStudy.dark[i===6?0:1]
  const obs=i===13?'The round mark in C misses predictions from A and B by about 30 px. The adjacent tear is closer, but I chose it after seeing the residual. The match remains open.':
    (i===6||i===10)?'The same 25 × 25 px test counts '+counts.join(', ')+' dark pixels in A, B and C respectively. The photographs differ in background, angle and lighting.':'The three views show a similar arrangement of nearby features. They do not establish a matched opening in a second layer.'
  $('#layerSummary').innerHTML='<b>Another view of the same face</b><p>'+obs+'</p><p>Camera sightlines cannot establish an object’s direction through the metal.</p>'
  $('#layerExplain div').innerHTML='<p>I aligned A and B separately to C using the same 13 panel landmarks. The 14 checks missed by medians of '+layerStudy.AtoC.withheldMedian.toFixed(2)+' and '+layerStudy.BtoC.withheldMedian.toFixed(2)+' px in C. These are manual readings, with no camera calibration. The contrast cutoff is 55 out of 255. The windows do not represent equal physical areas.</p><p>'+link('nlr',19,'A · NLR Fig. 12')+' &nbsp; '+link('dsb',79,'B · DSB Fig. 33')+' &nbsp; <a href="'+layerStudy.fieldURL+'" target="_blank" rel="noopener">C · Bülent Kılıç / AFP via TIME ↗</a></p>'
}
function outsideStudy(){
  const kind=$('#outsidePair').value
  const frame=kind==='frame',edge=kind==='edge'
  const source=(url,label)=>'<a href="'+url+'" target="_blank" rel="noopener">'+label+' ↗</a>'
  const owner='https://www.flickr.com/photos/jeroenakkermans/'
  const credit=source(owner+'14542021030','J · donetsk 110')+' · '+source(owner+'albums/72157645471359080/','Jeroen Akkermans, 23 July 2014')+' · '+source('https://creativecommons.org/licenses/by-nc-sa/2.0/','CC BY-NC-SA 2.0')
  const circles=(points,w)=>points.map(([x,y,r],i)=>layerRing([x,y],layerColours[i],r,w)).join('')
  let a,b,legend,heading,body,caveat,refs
  if(frame){
    const marks=[[1705,2033,111],[1543,2232,99],[1139,2010,100]]
    a=evidencePane('frameF',[1836,1192],[1448,426,322,295],'F · Frame','Reference',circles([[1596,564,35],[1638,550,25],[1675,617,29]],studyFull?4:1.8))
    b=evidencePane('outsideH',[4608,2592],[683,303,547,479],'H · Close-up',studyFull?'Original orientation':'Rotated for comparison',circles(marks,studyFull?10:5),'translate(640 573) rotate(-145) scale(.3) translate(-2304 -1296)')
    legend=['R1 · tear','R2 · round mark','R3 · notch']
    heading='The same section of frame at a different angle'
    body='The outline of the large break, the row of fasteners and the smaller marks coincide. The round rim sits beside the irregular tear. A single close-up cannot establish what made either feature.'
    caveat='I matched image textures with separate projective fits to F and G. The fits retained 32 and 16 matches. I repeated the fits after excluding keypoint centres within 260 pixels of each marked spot in H. The three spots still project inside their earlier outlines in both views. The supplied Flickr ZIP identifies the matching exposure as Jeroen Akkermans’s photograph from 10 November 2014. The repost and the archived image are separate files.'
    refs=source(owner+'16865084411','H · Akkermans on Flickr')+' · '+source('https://www.metabunk.org/attachments/5ab18dfce74cc9af972b6ccc2af30188-jpg.15904/','H · posted JPEG, 4608 × 2592')+' · '+link('nlr',20,'F · Fig. 15')
  }else{
    a=evidencePane('outsideJ',[1561,1037],edge?[300,661,470,400]:[405,342,905,725],'J · Akkermans','Field view',edge?circles([[546,897,23]],studyFull?4:2.5):circles([[866,539,43]],5))
    b=edge?evidencePane('outsideK',[1158,1053],[428,24,716,757],'K · Akkermans','Oblique view',circles([[824,385,41]],4)):
      evidencePane('outsideS',[768,432],[37,0,510,415],'S · Sky News','Published video still',circles([[263,67,23]],2))
    legend=[edge?'Red detail on exposed metal · possible match':'Dark slot near the sill']
    heading=edge?'A gap is visible between torn surfaces':'Two additional views of the painted panel'
    body=edge?'The red detail and adjacent broken edges help orient the two pictures. The angled view exposes a gap, but it gives no original spacing or verified pair of penetrations.':'The sill, hanging strip, large break and narrow slot recur. The views help identify the panel and check how the background changes through an opening.'
    caveat=edge?'Only four candidate matches survived a projective fit between J and K. Four pairs can define the entire mapping. The Flickr checks add an intermediate view with 28 and 77 matches. Its local error reaches 9.4 px at the red detail.':'J and S each yield 67 texture matches in separate fits to panel A. These counts measure image correspondence. The source camera and recording date of the Sky News still are uncertain.'
    caveat+=' Each reposted crop matches its own 1,024-pixel working copy from the supplied Flickr archives. This identifies the photographs. The relation between the torn surfaces remains unresolved.'
    refs=credit+' · '+(edge?source(owner+'14542045368','K · donetsk 115'):source('https://news.sky.com/story/flight-mh17-downed-by-high-energy-objects-10390422','S · Sky News, 9 September 2014'))
  }
  $('#layerPanels').innerHTML=a+b
  $('#layerLegend').innerHTML=studyMarks?legend.map(legendEntry).join(''):''
  $('#layerSummary').innerHTML='<b>'+heading+'</b><p>'+body+'</p>'
  $('#layerExplain div').innerHTML='<p>'+caveat+'</p><p>'+refs+'</p>'
}
function updateStudy(){
  const frame=studyTab==='frame',field=studyTab==='field'
  all('[data-study]').forEach(b=>toggle(b,b.dataset.study===studyTab))
  const paths=studyTab==='paths'
  const rows=paths&&$('#pathCase').value==='rows'
  const rear=paths&&($('#pathCase').value==='reverse'||(rows&&pathVariant))
  const streak=paths&&$('#pathCase').value==='streak'
  const gap=paths&&$('#pathCase').value==='gap'
  const native=paths&&$('#pathCase').value==='native'
  const spots=native&&$('#nativeMode').value==='spots'
  $('#nativeMode').hidden=!native
  const profile=native&&$('#nativeMode').value==='gap'
  $('#nativeRow').hidden=!profile
  $('#pathPlot').classList.toggle('nativeChart',profile)
  $('#layerPanels').classList.toggle('nativeGap',native&&!spots)
  const relief=paths&&$('#pathCase').value==='relief'
  const triple=paths&&$('#pathCase').value==='three'
  $('#reliefMode').hidden=!relief
  $('#layerPanels').classList.toggle('relief',relief||spots)
  $('#pathPlot').classList.toggle('relief',relief&&$('#reliefMode').value==='edge')
  $('#threePoint').hidden=$('#threeTarget').hidden=!triple
  $('#layerPanels').classList.toggle('triple',triple||relief||spots)
  $('#pathPlot').classList.toggle('triple',triple||relief||spots)
  $('#gapMode').hidden=!gap
  $('#gapRead').hidden=!gap||$('#gapMode').value==='compare'
  $('#pathPlot').classList.toggle('gapChart',gap||profile)
  $('#streakStep').hidden=true
  $('#streakMode').hidden=!streak
  $('#pathPlot').classList.remove('streak')
  $('#layerPanels').classList.toggle('streakPixels',native||((streak||gap||triple||relief)&&!studyFull))
  const locate=native||relief||triple||gap||rear||streak||rows||(paths&&$('#pathCase').value==='grid')
  $('#layerPanels').classList.toggle('backCheck',gap||rear||rows||streak)
  $('#shadowView').hidden=!rear
  const close=$('#layerDialog [data-close]')
  close.textContent=locate?'P06 in 3D ×':'3D view ×'
  close.onclick=()=>{
    $('#layerDialog').close()
    if(locate)selectFeature(photoChecks.findIndex(r=>r.id==='P06'))
  }
  $('#pathCase').hidden=!paths
  $('#pathAlt').hidden=true
  $('#pathPlot').hidden=true
  $('#layerPanels').classList.toggle('paths',paths)
  $('#outsidePair').hidden=studyTab!=='outside'
  $('#layerSet').hidden=!frame;$('#layerField').hidden=!field
  $('#layerLine').hidden=!frame;$('#layerLine').disabled=!studyMarks
  toggle($('#layerLine'),studyLine&&studyMarks)
  $('#layerMarks').textContent=studyMarks?'Hide marks':'Show marks'
  $('#layerFull').textContent=studyFull?'Detail':'Context'
  $('#layerPanels').classList.toggle('span',frame&&wideTest($('#layerSet').value))
  $('#layerPanels').classList.toggle('three',field)
  if(paths)pathStudy();else if(studyTab==='outside')outsideStudy();else if(frame)studyFrame();else if(field)studyField();else studyNested()
}
function initLayerStudy(){
  for(const [k,t] of Object.entries(layerStudy.views.F)){
    if(k.startsWith('swap'))$('#layerMore').append(new Option(t.ids.map(i=>marksRead.features[i]).join(' · '),k))
  }
  $('#layerField').innerHTML=$('#feature').innerHTML
  $('#layerField').value='P07'
  all('#streakStep button').forEach(b=>b.onclick=()=>{streakRow=Number(b.dataset.step);updateStudy()})
  $('#threePoint').onchange=$('#threeTarget').onchange=updateStudy
  $('#gapRow').oninput=updateStudy
  $('#nativeRow').oninput=updateStudy
  $('#nativeMode').onchange=$('#reliefMode').onchange=$('#gapMode').onchange=()=>{pathVariant=false;studyFull=false;studyMarks=true;$('#layerExplain').open=false;updateStudy()}
  $('#streakMode').onchange=()=>{streakRow=0;studyFull=false;studyMarks=true;$('#layerExplain').open=false;updateStudy()}
  $('#pathCase').onchange=()=>{$('#nativeMode').value='gap';$('#nativeRow').value='866';$('#reliefMode').value='edge';$('#gapMode').value='down';$('#gapRow').value='192';$('#streakMode').value='align';streakRow=0;pathVariant=false;studyFull=false;studyMarks=true;$('#layerExplain').open=false;updateStudy()}
  $('#shadowView').onclick=()=>{liftShadows=!liftShadows;updateStudy()}
  $('#pathAlt').onclick=()=>{pathVariant=!pathVariant;updateStudy()}
  $('#outsidePair').onchange=()=>{studyFull=false;$('#layerExplain').open=false;updateStudy()}
  $('#layerSet').onchange=$('#layerField').onchange=updateStudy
  $('#layerMarks').onclick=()=>{studyMarks=!studyMarks;updateStudy()}
  $('#layerLine').onclick=()=>{studyLine=!studyLine;updateStudy()}
  $('#layerFull').onclick=()=>{studyFull=!studyFull;updateStudy()}
  all('[data-study]').forEach(b=>b.onclick=()=>{
    studyTab=b.dataset.study;studyFull=false;studyMarks=true
    $('#layerExplain').open=false;updateStudy()
  })
  $('#layerOpen').onclick=()=>{updateStudy();$('#layerDialog').showModal();$('#layerDialog').scrollTop=0}
  if(location.hash==='#outside')studyTab='outside'
  if(location.hash==='#reverse')$('#pathCase').value='reverse'
  if(!location.hash||location.hash==='#native')$('#pathCase').value='native'
  if(location.hash==='#relief')$('#pathCase').value='relief'
  if(location.hash==='#three')$('#pathCase').value='three'
  if(location.hash==='#gap')$('#pathCase').value='gap'
  if(location.hash==='#streak')$('#pathCase').value='streak'
  if(location.hash==='#rows')$('#pathCase').value='rows'
  if(!location.hash||['#paths','#reverse','#rows','#streak','#gap','#three','#relief','#native'].includes(location.hash))studyTab='paths'
  if((!location.hash&&!document.getElementById('airOpen'))||['#layers','#paths','#outside','#reverse','#rows','#streak','#gap','#three','#relief','#native'].includes(location.hash))$('#layerOpen').click()
}
