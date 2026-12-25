// Inverse-map a common window in 110 into each lossless working tile.
// Pixel centres have integer coordinates. Drawing this small image at 6x
// smooths the display only. The measurements come from scripts/relief.py.
const alignedTiles=new Map()
async function alignTile(k,i,shift){
  const id=k+shift, cache=alignedTiles
  if(!cache.has(id)){
    const tile=new Image()
    tile.src=photos[k+'Streak']
    await tile.decode()
    const [u,v,w,h]=streakData[k].tile
    const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d')
    canvas.width=w;canvas.height=h
    ctx.drawImage(tile,0,0)
    const raw=ctx.getImageData(0,0,w,h).data
    const W=canvas.width=132,L=canvas.height=84
    const output=ctx.createImageData(W,L),m=reliefData.middle[i],H=reliefData.H[i]
    for(let j=0;j<W*L;j++){
      const x=429.5+(j%W+.5)/6+shift*(m[0]-440)
      const y=354.5+(Math.floor(j/W)+.5)/6+shift*(m[1]-365)
      const [a,b,c]=H.map(r=>r[0]*x+r[1]*y+r[2])
      const p=a/c-u,q=b/c-v,dx=p%1,dy=q%1
      if(p<0||p>=w-1||q<0||q>=h-1)throw Error('Outside working tile '+k)
      const n=4*(Math.floor(p)+w*Math.floor(q))
      for(let z=0;z<3;z++){
        const interp=t=>(1-dx)*raw[t]+dx*raw[t+4]
        output.data[4*j+z]=(1-dy)*interp(n+z)+dy*interp(n+z+w*4)
      }
      output.data[4*j+3]=255
    }
    ctx.putImageData(output,0,0)
    cache.set(id,canvas.toDataURL())
  }
  const el=document.getElementById('aligned'+id)
  if(el)el.setAttribute('href',cache.get(id))
}

function inspectRelief(ids,mode,variant,plot){
  const d=reliefData,edge=mode==='edge',dark=mode==='dark',alt=Number(pathVariant)
  const plane=mode==='point'&&alt?d.lower:d.near
  const zoom=[[427,354,30,19],[68,387,44,28],[556,184,56,35]]
  const wide=plane===d.lower?[[394,338,112,154],[32,375,135,201],[534,172,138,293]]:
    [[400,345,94,87],[37,378,118,127],[526,170,138,188]]
  const legend=['','', 'Centre pick',studyFull?'Reference sites':'']
  let heading,body
  function panel(k,i){
    const title=streakData[k].photo, controls=threeData[k].controls
    const ring=(p,j,r,s)=>layerRing(p,layerColours[j]||'#fff',r*s,.17*s)
    if(edge&&!studyFull){
      const pos=alt?d.middle[0]:d.middle[i]
      const line=d.edge[alt][i].map((x,j)=>[x,361+j].join(',')).join(' ')
      const art='<path d="M448 355V368" stroke="white" stroke-dasharray=".45 .45" stroke-width=".1"/>'+
        '<polyline points="'+line+'" stroke="'+layerColours[alt]+'" fill="none" stroke-width=".25"/>'+ring(pos,2,.75,1)
      const pane=evidencePane(k+'Streak',[22,14],[429.5,354.5,22,14],title,alt?'Centres aligned':'Sites aligned',art)
      queueMicrotask(()=>alignTile(k,i,alt))
      return pane.replace(/<image [^>]*\/>/,'<image id="aligned'+k+alt+'" x="429.5" y="354.5" width="22" height="14"/>')
    }
    const [tx,ty,w,h]=streakData[k].tile,[x,y,r,s]=zoom[i]
    const scale=studyFull?wide[i][3]/24:r/32
    let art=ring(controls[0],2,.85,scale),note=edge?'Original view':dark?'Green '+d.green[i][alt].toFixed(1):plane.errors[i].toFixed(2)+' px miss'
    if(!edge)art+=ring(dark?d.example[i][alt]:plane.q[i],0,1.53,scale)
    if(studyFull){
      for(const j of plane.refs){
        const p=j===9?d.left[i]:controls[j]
        if(p)art+=ring(p,3,.68,scale)
      }
      return evidencePane(k,[1024,576],wide[i],title,note,'<g transform="translate(.5 .5)">'+art+'</g>','','',wide[i])
    }
    return evidencePane(k+'Streak',[w,h],[x-tx,y-ty,r,s],title,note,'<g transform="translate('+(.5-tx)+' '+(.5-ty)+')">'+art+'</g>')
  }
  if(edge){
    if(!studyFull){
      variant('Align centres','Align sites')
      legend[alt]='Right edge'
      legend[3]='Same column'
    }
    heading=studyFull?'Five nearby sites define the test plane':alt?'Aligning the centres pulls the edges apart':'The edge lines up better than the centre'
    body='When nearby marks line up, the right edges are typically '+d.spreads[0].toFixed(2)+' pixels apart. Aligning the pink circles widens that gap to '+d.spreads[1].toFixed(2)+' pixels. The circles may mark different parts of the patch. This leaves its depth unresolved.'
    plot(['Align sites','Align centres'],d.spreads,'Median horizontal spread over six rows · Photo 110 pixels')
  }else if(dark){
    variant('Second spot','First spot')
    legend[0]='Point on plane'
    heading=d.count+' points on the plane look dark in all three views'
    body=(alt?'This second spot stays dark under all eight camera fits.':'The cyan spot starts one pixel right of the pink pick in 110. It passes the darkness test in five of eight camera fits.')+' Colour alone cannot identify a single point or prove an opening.'
  }else{
    variant('Use lower rows','Use nearby sites')
    legend[0]='Fit on plane'
    heading=alt?'The lower rows give a less reliable plane':'The centres fit poorly on the nearby plane'
    body=alt?'Using six lower sites reduces the miss to 1.20 pixels. But the lower sites themselves miss by up to 3.58 pixels when checked one at a time.':'If the pink picks show one fixed point, allowing it to move off the plane cuts the largest miss from 4.89 to 0.53 pixels. Choose Dark pixels to test that assumption.'
    plot(['Plane fit','Free point','Site check'],[Math.max(...plane.errors),d.free,plane.check],'Largest errors in the original photos · Each reference site checked in turn')
  }
  const method='I fitted a flat surface to the white sites in Context, excluding the middle. '+(edge?'Detail resamples the photos on that surface. The coloured line follows the last dark-to-light crossing at green 100 in each row. The second alignment shifts each view to match its pink circle. Three of 240 checks reverse the comparison, all at a cutoff of 120. Using the first crossing instead gives eight reversals at 90.':dark?'I tested 169 locations in 110 and projected each into the other photos. All three green values must be at most 40 out of 255.':'I fitted one point to the three picks, first constrained to the surface and then free. Each site check excludes that site from the plane fit.')+' These comparisons cannot measure depth or a direction of travel.'
  return {panes:ids.map(panel).join(''),legend,heading,body,method}
}
