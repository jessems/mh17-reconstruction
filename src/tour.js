// Stop numbers in the interface follow the investigation. Scene IDs retain the
// original renderer's order so that the source studies can share its geometry.
const route=[0,1,2,7,3,9,4,5,6,8,10]
const slugs=['aircraft','cockpit','panel','openings','axes','contacts','sheet','edge','junction','inside','findings']
const stages=[
 ['Aircraft','Reference model','Where on MH17 did we look?',
 'Start at the gold ring on the left of the nose. Below the cockpit windows, three openings in a recovered panel let us test what the photographs can tell us about the damage.',
 'We built the aircraft as a reference for location and scale. Each piece of wreckage needs its own match to it.',
 ['Three-quarter','Side','Top'],[0,2,1],'whole','Drag to rotate · Select the gold ring to visit the cockpit'],
 ['Cockpit','Photo alignment','How do we place a broken cockpit?',
 'The window rims give us landmarks. We used them to align 2,101 points from photographs with the model. The turquoise lines follow the windows.',
 'The front and side views disagree. The first placement put the openings 26 cm off the model’s skin. We kept that discrepancy in the record.',
 ['With shell','Points only'],[2,0,3],'state','Blue points come from photographs · Drag to see the depth'],
 ['Panel','Roadside photographs','What survived on the ground?',
 'Nine photographs of the roadside panel gave us 5,181 depth samples. The ring marks a group of openings below the window sill. Their relative positions survive in the photographs.',
 'The mesh connects measured points across gaps. Use the close-up photograph to check the actual edges.',
 ['Photo texture','Mesh'],[1,3,2],'wreckage','Select the ring to move from the recovered panel to the openings'],
 ['Axes','Testing a shared origin','Do the openings point back to one place?',
 'We drew lines along each opening. Where they come closest depends on which part of the outline we measure.',
 'All 18 readings come from the original three openings. Shape alone gives us no direction of travel or distance to a source.',
 ['3 tips','9 July outlines','All 18'],[3,4,5],'sightlines','Gold P10 · teal lower opening · violet P11 · all lines lie in one plane'],
 ['Sheet','Measuring the surface','How high is an edge on a bent sheet?',
 'We matched texture in four photographs to measure the sheet around the holes.',
 'One unit is the spacing between adjacent round marks in the upper row. These heights describe the panel when photographed.',
 ['Reference plane','Local surface'],[3,7,6],'skinmap','Blue is lower, pale green is higher · Blank areas lack reliable matches'],
 ['P10 rim','Checking the outline','Can we follow the same rim across views?',
 'We traced the upper edge of P10 in J007. Four other photos support a brightness change at 15 selected positions. Moving the trace eight pixels either way loses that agreement.',
 'Along this short arc the edge drops toward the sheet. A shadow or overlapping material can also form a visible boundary.',
 ['3× height','True scale'],[5,6,7,3],'arc','Gold dots track the upper rim · Heights use the spacing between round marks'],
 ['Join','Testing attachment','Does that rim join the sheet?',
 'The gold points descend toward the metal. We tried two ways of extending the surrounding slopes across the gap in the measurements.',
 'Only 6 of 25 settings fit the entire rounded tip. Whether the rim is attached remains open.',
 ['Meets rim','Free slope','Edge only'],[6,5,7,3],'continuity','Teal strips follow the sheet · Dashes extend across unmeasured gaps'],
 ['Openings','Estimated placement','Where are the nine openings?',
 'P10 is the wide opening above a smaller one. P11 is the narrow slot farther aft. Six more outlines come from the same panel.',
 'We placed the outlines on the model’s skin by assumption. H1 and H2 overlap a window guide, even though the photo shows sheet metal.',
 ['Sill trio','All nine','Cockpit','Aircraft'],[3,2,5],'p10','Gold marks P10 · Select a shape to inspect its location and photo'],
 ['Inside','The latest question','Is something lodged inside P10?',
 'Look at the mottled patch on the upper left and the bright strip below it. Comparing angles helps separate what lies behind the sheet from what projects toward us.',
 'We cannot follow a complete boundary around a separate object. Folded skin, material behind the opening and a lodged fragment remain possible.',
 ['Unmarked','Speck','Two edges'],[5,8,9,6],'p10','Jeroen Akkermans · July 2014 · Crops enlarged for comparison'],
 ['Rear test','Checking a possible path','Could a second mark give us a path?',
 'We joined a speck seen through P10 to a dark spot on a strip behind it. The line crosses inside all three photo outlines of P10.',
 'Three of nine fasteners and 23 of 82 texture points also pass this test. We found no verified second impact.',
 ['Dark spot','Fastener 4','Both'],[10,5,8],'rearpath','White outlines show P10 in three photos · Drag to view the lines from the side'],
 ['Findings','What the photos establish','What can we say about the damage?',
 'We traced nine openings on one panel. Part of the upper P10 edge stands above the nearby sheet. Its attachment and the identity of the material inside remain unresolved.',
 'Several impacts could explain the pattern. We cannot establish what made the openings, when they formed, or whether they share an origin.',
 ['Aircraft','Cockpit','Openings'],[3,2,5,0],'state','The model shows our approximate placement · Select a marker to revisit the evidence']
]
const guidance=[
 ['Switch to Side to see the cockpit in relation to the full fuselage.','The nose is on the left. Open the photograph to compare the outline before we move closer.','From above, the cockpit occupies a small part of the nose. Choose Side to recover the window line.'],
 ['Hide the shell with Points only. Look for parts of the window outline that survive.','The gaps show where this set of points gives us little information. Next we examine one recovered panel.'],
 ['Switch to Mesh to see which shapes come from depth samples.','The triangles connect samples. Switch back to Photo texture to see the small marks on the sheet.'],
 ['Select Show fit, then switch from 3 tips to 9 July outlines. Watch which side the white ring lands on.','The ring gives the best compromise in the panel plane. Compare the three readings of the tips with the full outlines.'],
 ['Switch to Local surface to measure P10 against the metal immediately around it.','Part of the apparent rise belongs to the sheet itself. Now we can look more closely at P10.'],
 ['Choose True scale to remove the vertical exaggeration.','Drag to look along the sheet. The change in height is subtle at its measured scale.'],
 ['The dashed sections assume a join. Choose Free slope to remove that requirement.','These fits can end below the rim and still explain the photographs.','Follow the gold points toward the lower end. The connection across the gap remains unseen.'],
 ['Choose All nine to compare these three with the other groups on the same panel.','H1 and H2 are above V1 and V2. R1 and R2 reach the red paint. Select a new outline to compare three photos.','The gold marker shows the estimated centre of P10. Choose Aircraft to see the wider position.','Choose Openings to return to the photo outlines.'],
 ['Select Speck to compare a possible match between the two views.','The gold rings pick out one possible match. Two other marks also fit the second photo within three pixels.','The pale corner in teal and lower edge in pink swap order. If matched correctly, the corner sits behind the reference plane and the lower edge in front.'],
 ['In one photo the line clears the traced rim by just 0.06 pixel. Try Fastener 4 as a control.','This ordinary fastener gives a much cleaner crossing. The smallest clearance is about 19 pixels.','Both lines pass through P10. A geometric match alone cannot tell us what struck the sheet.'],
 ['Our next question is whether the mottled patch can be traced continuously to the torn sheet.','A calibrated oblique photo could help resolve the disagreement about placement.','A clear view of the reverse side could help distinguish an attached flap from a separate object.']
]
const initial=[0,0,0,0,0,0,0,1,0,0,0]
const presets=[[-35,24],[-146,10],[-8,8],[-42,24],[-19,47],[-28,50],[-22,57],[-23,12],[0,0],[-22,58],[-30,17]]
function rearView(c,w,h){
 const {marks,F,rings,tests}=DATA.rear
 const [a,b]=orbit.map(x=>x*rad)
 const project=([x,y,z=0])=>{
  x+=1.55;y+=.88;z+=1
  const v=x*sin(a)+y*cos(a),s=zoom*min(w/4.7,(h-66)/3.65)
  return [w/2+s*(x*cos(a)-y*sin(a)),h/2+s*(v*cos(b)-z*sin(b))]
 }
 for(const ring of Object.values(rings)){
  path(c,[...ring,ring[0]].map(project),'#f0faffbd',1.5)
  c.fillStyle='#caf5ff15';c.fill()
 }
 const ids=variant===2?[0,1]:[variant]
 for(const i of ids){
  const end=marks[i],q=tests[i].x,col=i?aqua:gold
  path(c,[end,q].map(project),col,2)
  disk(c,project(end),5,col);disk(c,project(q),4,col)
  tag(c,w,h,project(end),i?'Fastener 4':'Rear spot',col,i?44:-39,24)
 }
 disk(c,project(F),4,'#fbb3ec');tag(c,w,h,project(F),'Speck','#fbb3ec',60,8)
 tag(c,w,h,project(rings.J007[1]),'P10',white,-42,-30)
 label(c,'LINE TEST    /    LOCAL 3D',12,21,subtle,11)
}
function comparePhotos(){
 const items=variant===2?[0,2]:[0,1]
 get('compare').innerHTML=items.map(i=>{
  const [index,w,h]=[[5,260,192],[8,190,130],[9,160,152]][i]
  const ring=([x,y],r,col)=>'<circle cx="'+(x+.5)+'" cy="'+(y+.5)+'" r="'+r+'" stroke="#061523" stroke-width="3"/><circle cx="'+(x+.5)+'" cy="'+(y+.5)+'" r="'+r+'" stroke="'+col+'" stroke-width="1.6"/>'
  const marks=variant===1?ring(i?[52,42]:[83,56],i?10:15,gold):variant===2?ring(DATA.edges.A[i],i?5:7,aqua)+ring(DATA.edges.C[i],i?5:7,'#ffa6de'):''
  return '<button data-pic="'+index+'"><span>'+names[index].split(' · ')[0]+' ↗</span><svg viewBox="0 0 '+w+' '+h+'" fill="none"><image width="'+w+'" height="'+h+'" href="'+pics[index]+'"/>'+marks+'</svg></button>'
 }).join('')
 for(const b of get('compare').children)b.onclick=()=>{source(+b.dataset.pic);get('lightbox').showModal()}
}
