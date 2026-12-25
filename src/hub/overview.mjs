// Same illustrated pages for the project and the script-free printable file.
// Coordinates in the first figure refer to the reduced J012 exposure.
// All field labels are the centres of the groups selected using July pixels.
export function overview(d,home=''){
  const a=(href,text)=>`<a href="${href}"${href.startsWith('https://')?' target="_blank" rel="noopener"':''}>${text}</a>`
  const local=(url,name)=>a(home+'#/'+url,name)
  const url=id=>d.catalogue.albums.find(p=>p.id===id)?.url??d.catalogue.sources[id].page
  const fieldSource=ids=>'Jeroen Akkermans · '+ids.map(id=>a(url(id),id)).join(' · ')+' · '+a('https://creativecommons.org/licenses/by-nc-sa/2.0/','CC BY-NC-SA 2.0')
  const pressSource=a(url('C'),'C · Bülent Kılıç / AFP via TIME')
  const bSource=a('https://www.mot.gov.my/en/Documents/MH17.pdf#page=79','B · Dutch Safety Board, PDF p. 79, figure 33')
  const paths=items=>`<div class="ov-links">${items.map(([route,title])=>local(route,title)).join('')}</div>`
  const section=(num,title,heading,content,links,sources)=>`<section class="ov-sheet">
    <div class="ov-kicker"><b>MH17</b> <span>${title}</span> <span>0${num} / 05</span></div>
    <${num===1?'h1':'h2'}>${heading}</${num===1?'h1':'h2'}>${content}
    ${paths(links)}<div class="ov-credit">${sources}</div></section>`
  const figure=(image,caption)=>`<figure>${image}<figcaption>${caption}</figcaption></figure>`
  const svg=(source,dimensions,box,label,overlay='',offset=.5)=>`<svg viewBox="${box.join(' ')}" role="img" aria-label="${label}" xmlns="http://www.w3.org/2000/svg"><image href="${source}" x="${-offset}" y="${-offset}" width="${dimensions[0]}" height="${dimensions[1]}"/><g class="ov-marks">${overlay}</g></svg>`
  const marker=(point,value,tx,ty,r,col='#ffda58')=>{
    const [x,y]=point
    return `<path d="M${x} ${y}L${tx} ${ty}" stroke="#12202b" stroke-width="${r*.32}"/><path d="M${x} ${y}L${tx} ${ty}" stroke="${col}" stroke-width="${r*.18}"/>
      <circle cx="${x}" cy="${y}" r="${r*.35}" stroke="${col}" stroke-width="${r*.15}" fill="none"/>
      <circle cx="${tx}" cy="${ty}" r="${r}" fill="${col}" stroke="#12202b" stroke-width="${r*.13}"/>
      <text x="${tx}" y="${ty+r*.45}" font-size="${r*1.26}" font-weight="700" fill="#111f27" text-anchor="middle">${value}</text>`
  }
  const tone=['#ffda58','#8affde','#ffffff']
  const points=['P10','Below P10','P11'].map(label=>d.colour.trials.both60.find(q=>q.site===label))
  const projected=(v,p)=>{
    const [left,top]=d.field.design.viewerBoxes[v]
    const x=+p.x,y=+p.y
    if(v==='B')return [x-left,y-top]
    const [a,b,c,f,g,h,i,j,k]=d.colour.maps[v].matrix
    const z=i*x+j*y+k
    return [(a*x+b*y+c)/z-left,(f*x+g*y+h)/z-top]
  }
  const crop=(v,box,labels,caption)=>{
    const [l,t,r,b]=d.field.design.viewerBoxes[v]
    const overlay=points.map((p,i)=>marker(projected(v,p),i+1,...labels[i],box[2]/27,tone[i])).join('')
    return figure(svg(d.field.photos[v],[r-l,b-t],box,caption,overlay),caption)
  }
  const later=d.later.frames.J016
  const lateLines=d.later.labels.map((name,i)=>{
    const p=later.marks[name].map((v,j)=>v-later.bounds[j])
    return marker(p,i+1,...[[26,15],[83,77],[144,18]][i],6.4,tone[i])
  }).join('')
  const longLens=svg(later.src,later.bounds.slice(2),[-.5,-.5,...later.bounds.slice(2)],'J016 · dark hook and two green patches',lateLines)
  const focus=d.rear.src.P10
  const group=`<rect x="${focus[0]-25}" y="${focus[1]-21}" width="94" height="67" stroke="#111e29" stroke-width="5" fill="none"/>
    <rect x="${focus[0]-25}" y="${focus[1]-21}" width="94" height="67" stroke="#ffda58" stroke-width="3" fill="none"/>`
  const [ux,uy]=d.rear.src.T02
  const second=`<path d="M${ux} ${uy}l-65 -65" fill="none" stroke="#111e29" stroke-width="6"/>
    <path d="M${ux} ${uy}l-65 -65" fill="none" stroke="${tone[1]}" stroke-width="3"/>
    <rect x="${ux-103}" y="${uy-90}" width="68" height="36" rx="3" fill="#111e29"/>
    <text x="${ux-69}" y="${uy-63}" fill="${tone[1]}" text-anchor="middle" font-size="25" font-weight="bold">T02</text>`
  const placement=svg(d.rear.photos.J012,d.rear.spec.size,[32,32,968,404],'Window frame and sheet with the three features boxed and T02 marked',group+second,0)
  const s=d.spacing
  const rowData=s.marks.J012.earlier
  const preds=s.forecasts.filter(q=>q.view==='J012'&&q.reading==='earlier'&&q.hidden==='next')
  const lines=preds.map(({row,x,y},j)=>{
    const col=tone[j],given=[1,2,3].map(i=>rowData[row+i])
    return `<path fill="none" stroke="${col}" stroke-width="2" d="M${given.join('L')}"/>
      <path stroke="${col}" stroke-dasharray="4 3" stroke-width="2" d="M${given[0]}L${x} ${y}"/>
      ${[...given,[x,y]].map(([a,b],i)=>`<circle cx="${a}" cy="${b}" r="${i===3?4:3.4}" stroke="#162330" stroke-width="1.1" fill="${col}"/>`).join('')}`
  }).join('')
  const rowsPlot=svg(d.rim.frames.J012.src,d.rim.frames.J012.size,[198,153,355,355],'Two extrapolations at the left side of P10',lines)
  const recap=(id,label)=>{
    const vals=d.colour.fits.filter(r=>r.source===id),n=vals.filter(r=>+r.first_three).length
    return `<div class="ov-score"><b>${label}</b><div><span style="width:${100*n/vals.length}%"></span></div><span>${n} of ${vals.length}</span></div>`
  }
  const depth=(key,rect)=>{
    const part=d.layers.frames[key],{U,G}=part.observed
    const [x,y,w,h]=rect
    const groups=marker(U,'U',x+w*.8,y+h*.17,w*.045)+marker(G,'G',x+w*.28,y+h*.8,w*.045,tone[1])
    return figure(svg(part.src,part.size,rect,'Upper edge and green edge in '+key,groups),key+' · '+(U[0]>G[0]?'U lies to the right of G.':'U lies to the left of G.'))
  }
  const back=d.rear.table.J075.T02
  const post=`<polygon points="${d.rear.spec.post_interiors.J075.join(' ')}" fill="#4cdab9" fill-opacity=".2" stroke="${tone[1]}" stroke-width="1.8" stroke-dasharray="5 3"/>
    ${back.cloud.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="1.5" fill="${tone[0]}" fill-opacity=".56"/>`).join('')}
    <path d="M${back.x} ${back.y}m-10 0h20m-10 -10v20" stroke="#182b34" stroke-width="2.6"/><path d="M${back.x} ${back.y}m-10 0h20m-10 -10v20" stroke="white" stroke-width="1.4"/>`
  const postPhoto=svg(d.rear.photos.J075,d.rear.spec.size,[55,0,426,266],'All tested positions of the T02 centre fall on the post in J075',post,0)
  const control=d.axis.cases.find(r=>r.test==='DB209')
  const contrast=svg(control.src,[768,500],[0,34,768,356],'Both faces of a laboratory panel with an apparent opening', '',0)
  const nav=`<div class="ov-tools"><label><input type="checkbox" class="ov-show" checked> Show markings</label>
    ${local('story/question','Full story')}${local('reproduce','Repeat a test')}${home?'':a('overview.html','Open printable copy')}</div>`
  return `<article class="ov">${nav}${section(1,'Field photographs','What happened at the cockpit?',`
   <p class="ov-lede">In July 2014, two photographers recorded separate dark marks below a cockpit window of MH17. Some look like gaps with bent edges. The images show the state of the wreckage after the crash. What made the marks, and when, remains open.</p>
   ${figure(placement,'J012 · The box sits below the sloping window frame. T02 is a different feature, examined on page 4.')}
   <div class="ov-pair">
     ${crop('J',[124,193,218,123],[[158,212],[181,300],[307,218]],'J · A closer crop of the same exposure.')}
     ${crop('C',[115,150,218,123],[[149,173],[172,257],[307,184]],'C · Another photographer, another angle.')}
   </div>
   <p class="ov-key"><b>1</b> P10, the hook <b>2</b> Below P10 <b>3</b> P11, the narrow slot</p>
   <div class="ov-two"><div><h3>What repeats</h3>
    <p>Find the hook, then the smaller patch below it. Follow the bright strip to the slot on the right. The same arrangement appears in both views, with visible material between the marks.</p></div>
    <div><h3>What this dates</h3>
    <p>The photo records place both views on 23 July, six days after the crash. The pattern predates the display. Damage on the ground or during earlier handling remains possible.</p></div></div>`,
   [['story/cockpit','See the assembly in 3D'],['openings/P10','Locate P10'],['story/field-check','Test the match']],
   fieldSource(['J012'])+'<br>'+pressSource+' · Crops and labels added for comparison.')}
 ${section(2,'A test of the colour','Could we be seeing through the sheet?',`
    <p class="ov-lede">Look at the same three places in a different setting. The sheet now has a pale green background. Parts of the three marks look green too. A local gap could explain the change.</p>
    <div class="ov-pair">
    ${crop('B',[0,0,323,250],[[103,75],[110,194],[243,182]],'B · The exposed background is visible above the sill and through large breaks below it.')}
    <div><h3>Start with the July images</h3>
    <p>Align the photographs on 13 other details. In the window area, keep groups of 12 or more adjacent pixels dark in both July views. Check the colour there in B.</p>
    <p>Of 14 groups, the three closest in colour to the background are the three labelled marks. Even so, only ${points[0].within} of ${points[0].n} pixels at P10 fall within the range covering 95% of the background sample.</p></div></div>
    <div class="ov-emphasis">
     <h3>How often do the same three come closest?</h3>
     <p>Choose the dark groups using different July photographs.</p>
     ${recap('both','Both J and C')}${recap('C','C only')}${recap('J','J only')}
     <p class="ov-small">Each row uses 20 alignments and four brightness cutoffs on the same photographs. The counts describe sensitivity to our choices. They cannot give the probability that a gap exists.</p>
    </div>
    <div class="ov-pair">
    ${figure(longLens,'J016 · Same day, a longer lens.')}
    <div><h3>Another field view</h3>
     <p>In J016, taken about 1 hour 45 minutes after J012 on the camera clock, the hook stays dark. The two smaller marks contain green patches. Seventeen other landmarks help identify the same sites.</p>
     <p>Paint and reflection could also change the colour. Even different marks give intersecting sightlines. No background detail can be tracked.</p></div></div>`,
   [['story/colour','Inspect the pixels'],['story/later','Compare nine views'],['story/shared','Check the sightlines']],
   bSource+' · Photographs cropped and labelled.<br>'+fieldSource(['J012','J016'])+' · '+pressSource)}
 ${section(3,'A structural alternative','Was a fitting already there?',`
   <p class="ov-lede">Two rows of round marks seem to run into P10. If there was already a fitting at this position, a tear might have grown through it. That would complicate any attempt to count strikes.</p>
   <div class="ov-pair">
     ${figure(rowsPlot,'J012 · Follow each solid row back one step along the dashed line. The two predictions are close, but they miss each other.')}
     <div><h3>Make a prediction</h3>
     <p>Take three centre readings. Halve the change from first to last along each axis. Go back two such steps from the average of all three positions.</p>
     <p>Both predictions fall inside each of three tracings of P10 in all three close views. The target is large. In J012 the predictions are 8.0 pixels apart. In J015 they are 18.2 pixels apart.</p>
     <p>Try the same rule on a visible fourth mark on the gold row in J012. The prediction misses by 7.8 pixels.</p></div></div>
   <h3>How much of this is just an ordinary round mark?</h3>
   <p>The dark patch spans more than the diagonal of a square drawn around a nearby round mark. In one view that difference shrinks to about two pixels when we exclude areas that the tracings disagree about. Either row could simply have stopped. A photograph of the same joint intact would help.</p>
   <div class="ov-emphasis"><h3>Does the edge stand out from the sheet?</h3>
   <p>Use nearby marks to predict where the upper edge should appear in another view if the surface is locally flat. A simple triangle test misses the edge more than any comparison mark in six of six directions. Moving the centres to fitted ellipses reduces that to one of six.</p>
   <p>A test allowing perspective still needs extra room for the edge in five of six directions with ellipses. The 3D fit favours a raised lip. All these comparisons reuse just three photographs.</p></div>`,
   [['story/spacing','Extend both rows'],['story/rim-check','Test a flat surface'],['story/centres','Change the centres']],
   fieldSource(['J007','J012','J015'])+' · J012 cropped with extrapolations added. The round marks have no assumed function.')}
 ${section(4,'Depth and visibility','What lies behind a dark edge?',`
   <p class="ov-lede">At T02, marked on page 1, the upper edge and a green detail appear to slide past each other as the camera moves. Two outlines of this feature leave the green part out. A third includes it and measures about twice the width.</p>
   <div class="ov-pair">
     ${depth('J007',[316,139,318,202])}
     ${depth('J009',[581,338,694,441])}
   </div>
   <p class="ov-key"><b>U</b> Upper edge <b>G</b> Green edge</p>
   <h3>What depth explains</h3>
   <p>Use 12 surrounding round marks in five photographs to estimate the camera positions. Leave a detail out of one photograph, use the others to predict it and measure the miss. Repeat for each view. Giving the two edges and a nearby point separate depths improves all 15 predictions over a flat surface.</p>
   <p>The upper edge appears closer to the cameras. One folded sheet or two overlapping pieces could explain the depth difference. A single outline loses that distinction.</p>
   <div class="ov-pair">
    ${figure(postPhoto,'J075 · The white cross predicts where the centre of T02 would appear. Gold dots show other fits. Green marks part of a concrete post.')}
    <div><h3>Why the rear view matters</h3>
    <p>All ${back.n} tested positions fall on the marked part of the post. Other details indicate the post is nearer the camera. It probably blocks the view.</p>
    <p>The prediction extends beyond the landmarks. Another rear camera leaves the answer open. We cannot tell whether the back of this spot shows a second contact.</p></div></div>`,
   [['openings/T02','Find T02'],['story/layer-check','Rotate the depth fit'],['story/rear/T02','Check the post']],
   fieldSource(['J007','J009','J012','J014','J015','J075','J058'])+' · Crops, point readings and sightline predictions added.')}
 ${section(5,'From damage to a cause','How far can we work backwards?',`
   <p class="ov-lede">Several local impacts could leave separate breaks in the sheet. So could tearing around existing fittings or contact with debris during breakup or ground impact. The visible pattern alone cannot distinguish these sequences.</p>
   <div class="ov-pair">
      ${figure(contrast,'DB209 · Both sides of a laboratory panel. The experimenters recorded that the object did not pass all the way through.')}
      <div><h3>A test with a known outcome</h3>
      <p>There is a visible opening in DB209, even though the object stopped. In a different experiment, DB223, an object did pass through. The long axes were 59° and 63° from vertical, our assumed direction for the projected path.</p></div>
   </div>
   <p class="ov-small">These experiments test the inference we make from an image. They cannot identify the material, object or event in the MH17 photographs.</p>
   <div class="ov-conclusion">
    <div><h3>Where did it come from?</h3><p>A long axis has no arrow. The estimated origin moves when we use different openings. Lines to ordinary fittings behind the sheet can pass the same test as proposed paths. A single origin remains unverified.</p></div>
    <div><h3>What came first?</h3><p>The photographs do not show which edge cut the other at the three intersections checked. Without a sequence, the condition in the field cannot establish what initiated the loss in flight.</p></div>
    <div><h3>What would change this?</h3><p>Look for two corresponding contacts on layers whose relative positions can be established. Predict an unused third observation, compare unrelated pairings and look for a dated image or a tear that cuts an earlier mark.</p></div>
   </div>
   <div class="ov-emphasis"><h3>Check the argument</h3>
    <p>Our measurements use public photographs, explicit readings and geometry. No published account of the cause enters these tests. The locations were chosen after inspecting the images. Repeated fits and AI tracings share the same evidence.</p>
    <p>Get the ${a(d.story.repository,'open-source research kit on GitHub')}. Make your own readings in <strong>read-centres.html</strong> and follow <strong>REPRODUCE.md</strong> to check the calculations.</p></div>`,
   [['study/findings','Full findings'],['story/axis-check','Check the laboratory panels'],['reproduce','Public data and code']],
   a(url('NASA'),'Ruggeri et al. · NASA/TM–2015-218484')+' · '+a(d.catalogue.sources.NASA.urls[0]+'#page=8','Table 1')+' · '+a(d.catalogue.sources.NASA.urls[0]+'#page=41','DB209 photographs')+' · Cropped for comparison.')}</article>`
}
