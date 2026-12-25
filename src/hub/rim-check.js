// Compute a point inside a triangle using its signed areas. No camera needed.
function rimTransfer(first,second,row) {
  const tri=row.triangle.split(' '), [a,b,c]=tri.map(name=>first[name]), q=[row.x,row.y]
  const area=([x,y],[u,v],[g,h])=>(u-x)*(h-y)-(v-y)*(g-x)
  const w=[area(q,b,c),area(a,q,c),area(a,b,q)].map(z=>z/area(a,b,c))
  const target=[0,1].map(k=>tri.reduce((sum,name,i)=>sum+w[i]*second[name][k],0))
  return {w,tri,target}
}

function rimControls() {
  return `<div class="field-tools rim-tools">
    <div class="field-settings">
      <label>Start in<select data-rim-from></select></label>
      <label>Test in<select data-rim-to></select></label>
    </div>
    <div data-rim-flat>
      <label for="station">Point along the edge <output for="station"></output></label>
      <input type="range" id="station" min="0" max="8" step="1" value="4">
      <div data-rim-station></div>
      <details><summary>Repeat this point by hand</summary><div data-rim-weights></div></details>
    </div>
    <div data-rim-height hidden></div>
    <details><summary>What could change this result?</summary>
      <p>A triangle ignores perspective and bending between its corners. The 3D test estimates three camera positions from the 13 centres and assumes a focal length. Its trial heights are measured from a plane through the group.</p>
      <p>The short stretch of edge was chosen in earlier work. All six close-up tests reuse three photographs. A different photographer’s view, C, is less decisive.</p>
      <p><a href="#/study/rim-check">Read the procedure, limits and all trials</a></p>
    </details>
  </div>`
}

function bindRim() {
  page.classList.add('rim-page')
  const {frames,main,pairs,other,highest}=D.rim, first=$('[data-rim-from]'), last=$('[data-rim-to]'), slider=$('#station')
  const gold='#ffce48', aqua='#49fff1', white='#ffffff', rose='#ff9acb'
  const n=x=>(+x).toFixed(2), xy=p=>'('+p.map(n).join(', ')+')'
  const opts=v=>v.map(k=>`<option value="${k}">${k==='C'?'C · AFP':k}</option>`).join('')
  let mode='flat', show=true, zoom='near', line='all', row
  first.innerHTML=opts(main)
  first.value='J012'
  function targets(desired=last.value){
    const ids=(mode==='flat'?main:Object.keys(frames)).filter(v=>v!==first.value)
    last.innerHTML=opts(ids)
    last.value=ids.includes(desired)?desired:ids[0]
  }
  targets('J015')
  viewer.innerHTML=`<div class="field-head layer-bar rim-bar">
    <div role="group" aria-label="P10 test">
      <button data-rim-mode="flat">Two photos</button>
      <button data-rim-mode="height">Fit height</button>
    </div>
    <div role="group" aria-label="Photograph detail">
      <button data-rim-zoom="wide">All marks</button>
      <button data-rim-zoom="near">Detail</button>
      <button data-rim-zoom="close">Closer</button>
      <button data-rim-plain>Hide lines</button>
    </div>
    <div role="group" aria-label="Model predictions" data-rim-models hidden>
      <button data-rim-line="plane">Plane</button><button data-rim-line="highest">Highest mark</button>
      <button data-rim-line="raised">Fitted</button><button data-rim-line="all">All three</button>
    </div>
  </div>
  <div data-rim-plot></div>
  <div class="rim-credit"><div data-rim-key></div><div data-rim-source></div></div>`
  const plot=$('[data-rim-plot]',viewer)
  function drawing(view,side,station){
    const f=frames[view],[width,height]=f.size, lines=[], flat=mode==='flat'
    const tri=flat?station.tri.map(n=>f.marks[n]):[]
    const sample=flat?side==='start'?row.samples:row.transfer.map(a=>rimTransfer(frames[first.value].marks,f.marks,a).target):[]
    const focus=flat?[...sample,...(zoom==='near'?tri:[])]:Object.values(row.pred).flat()
    const [l,t,r,b]=f.bounds
    const dim=axis=>{
      const p=focus.map(q=>q[axis]),lo=Math.min(...p),hi=Math.max(...p)
      const extra=(zoom==='near'&&!flat)?(axis===0?(r-l)*.42:(b-t)*.42):0
      const pad=Math.max((hi-lo)*.21,extra,view==='C'?4:10)
      return [lo-pad,hi+pad]
    }
    const [x,x2]=dim(0), [y,y2]=dim(1), d=Math.max(x2-x,y2-y)
    const ratio=flat?.86:1.24
    const box=zoom==='wide'?[-.5,-.5,width,height]:[(x+x2-d*ratio)/2,(y+y2-d)/2,d*ratio,d]
    // Ensure the long dimension of a shallow triangle also fits in portrait.
    if (zoom!=='wide' && box[2]<x2-x) { box[0]=x; box[2]=x2-x }
    const unit=Math.max(box[2]/Math.max(1,plot.clientWidth/(flat?2:1)-8),box[3]/Math.max(1,plot.clientHeight-32))
    const point=(p,fill,size=4)=>`<circle cx="${p[0]}" cy="${p[1]}" r="${size*unit}" fill="${fill}" stroke="#0a1724" stroke-width="${1.4*unit}"/>`
    const label=(p,k)=>`<text x="${p[0]}" y="${p[1]-8*unit}" font-size="${unit*13}" font-weight="700" paint-order="stroke" text-anchor="middle" fill="white" stroke="#101921" stroke-width="${unit*3}">${k}</text>`
    const path=(p,color,weight,dash='')=>{
      const a=p.map(q=>q.join(',')).join(' ')
      const paint=s=>`<polyline points="${a}" stroke="${s}" stroke-width="${unit*(s===color?weight:weight+1.9)}" ${dash} fill="none" stroke-linejoin="round"/>`
      return paint('#12212db0')+paint(color)
    }
    if (zoom==='wide') {
      for(const [name,p] of Object.entries(f.marks)) if(!flat||!station.tri.includes(name))
        lines.push(point(p,white,2.8)+label(p,name))
    }
    if(flat&&zoom!=='close'){
      lines.push(path([...tri,tri[0]],white,1.25))
      tri.forEach((p,i)=>lines.push(point(p,white)+label(p,station.tri[i])))
    }
    if (main.includes(view)) lines.push(path(f.edge,aqua,1.9))
    else lines.push(f.edge.map(p=>`<circle cx="${p[0]}" cy="${p[1]}" fill="${aqua}" r="${1.4*unit}"/>`).join(''))
    if(flat){
      if(side==='test') lines.push(path(sample,gold,2))
      for(const p of sample) lines.push(point(p,gold,2.8))
      const q=sample[+slider.value]
      lines.push(`<circle cx="${q[0]}" cy="${q[1]}" r="${unit*7}" fill="none" stroke="#101921" stroke-width="${4*unit}"/>
        <circle cx="${q[0]}" cy="${q[1]}" r="${unit*7}" fill="none" stroke="${gold}" stroke-width="${2*unit}"/>`)
    } else {
      for (const [key,col] of [['plane',white],['highest',rose],['raised',gold]]) if(line==='all'||line===key){
        const p=row.pred[key]
        lines.push(path(p,col,2.5,key==='raised'?'':`stroke-dasharray="${unit*5} ${unit*3}"`))
        lines.push(point(p[0],col,3),point(p[p.length-1],col,3))
      }
    }
    const role=side==='test'?'Test':'Start'
    return `<div class="rim-image">
      <svg role="img" aria-label="${view}, ${role.toLowerCase()} photograph for the ${flat?'two-image comparison':'height prediction'}" viewBox="${box.join(' ')}">
        <image x="-.5" y="-.5" width="${width}" height="${height}" href="${f.src}"/>${show?lines.join(''):''}
      </svg><span>${role} · ${view}</span></div>`
  }
  function render(){
    const a=first.value,b=last.value,flat=mode==='flat'
    row=[...pairs,...other].find(r=>r.start===a&&r.held===b)
    const s=flat?row.transfer[+slider.value]:null
    const station=flat?rimTransfer(frames[a].marks,frames[b].marks,s):null
    plot.classList.toggle('paired',flat)
    plot.innerHTML=(flat?drawing(a,'start',station):'')+drawing(b,'test',station)
    $('[data-rim-flat]').hidden=!flat
    $('[data-rim-height]').hidden=flat
    $('[data-rim-models]').hidden=flat
    for(const [attr,value] of [['mode',mode],['line',line],['zoom',zoom]]) for(const button of $$('[data-rim-'+attr+']'))
      button.setAttribute('aria-pressed',String(button.getAttribute('data-rim-'+attr)===value))
    $('[data-rim-plain]').textContent=show?'Hide lines':'Show lines'
    const caption=(t,col)=>`<span style="color:${col}">${t}</span>`
    $('[data-rim-key]').innerHTML=!show?'Original crops without annotations':flat?
      [caption('Measured edge',aqua),caption('Triangle',white),caption('Selected point and prediction',gold)].join(' · '):
      [caption('Measured edge',aqua),...['plane','highest','raised'].flatMap((k,i)=>line==='all'||line===k?
        [caption(['Plane','Highest','Fitted'][i],[white,rose,gold][i])]:[])].join(' · ')
    $('[data-rim-source]').innerHTML=(flat?[a,b]:[b]).map(v=>
      `<a href="${esc(frames[v].source)}" target="_blank" rel="noopener">${v}</a>`).join(' / ')+
      (b==='C'?' · Bülent Kılıç / AFP via TIME':' · Jeroen Akkermans · <a href="https://creativecommons.org/licenses/by-nc-sa/2.0/" target="_blank" rel="noopener">CC BY-NC-SA 2.0</a>')
    if(flat){
      const u=row.direct
      const seq=(+slider.value+1)+' of 9'
      $('.rim-tools output').textContent=seq
      slider.setAttribute('aria-valuetext',seq)
      $('[data-rim-station]').innerHTML=`<table><tbody>
        <tr><th scope="row">Miss at this point</th><td>${n(s.miss)} px</td></tr>
        <tr><th scope="row">Median of nine points</th><td><b>${n(u.arc_px)} px</b></td></tr>
        <tr><th scope="row">Largest miss of ${u.n_controls} ordinary marks</th><td>${n(u.max_control_px)} px</td></tr>
        </tbody></table><p>The edge moves farther than the surrounding marks predict. This comparison uses only these two photographs.</p>`
      $('[data-rim-weights]').innerHTML=`<p>The selected point at ${xy([s.x,s.y])} in ${a} lies between three round marks. Keep its three weights and multiply them by the corresponding positions in ${b}.</p>
        <table><thead><tr><th>Mark</th><th>Weight</th><th>${b} x</th><th>${b} y</th></tr></thead>
          <tbody>${station.tri.map((k,i)=>`<tr><th scope="row">${k}</th><td>${station.w[i].toFixed(5)}</td>${frames[b].marks[k].map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table>
          <p>Sum each column of products to get ${xy(station.target)} in ${b}. The distance to the nearest edge on the cyan line is ${n(s.miss)} pixels.</p>`
    } else {
      const percent=v=>(v*100).toFixed(1)+'%'
      $('[data-rim-height]').innerHTML=`<p>Start with the edge in ${a}. ${row.match?'Use '+row.match:'Use the other two close views'} to choose a height. Test it on ${b}.</p>
        <table><thead><tr><th>Reference</th><th>Offset</th><th>Miss</th></tr></thead><tbody>
        ${[['plane','Plane',0],['highest','Highest mark',highest],['raised','Fitted edge',row.height]].map(([id,label,h])=>
        `<tr><th scope="row">${label}</th><td>${percent(h)}</td><td>${n(row[id])} px</td></tr>`).join('')}</tbody></table>
        <p>Offset is measured towards the cameras as a share of one gap between round marks. ${b==='C'?
          'Two of the three starting views favour the highest mark in this photograph.':!row.match?
          'This extra view still misses by several pixels.': 'Only the edge in the test photo stayed out of the fit. The surrounding marks helped locate its camera.'}</p>`
    }
  }
  for(const b of $$('[data-rim-mode]')) b.onclick=()=>{mode=b.dataset.rimMode;targets();show=true;render()}
  for(const b of $$('[data-rim-line]')) b.onclick=()=>{line=b.dataset.rimLine;show=true;render()}
  for(const b of $$('[data-rim-zoom]')) b.onclick=()=>{zoom=b.dataset.rimZoom;render()}
  first.onchange=()=>{targets();render()}
  last.onchange=slider.oninput=render
  $('[data-rim-plain]').onclick=()=>{show=!show;render()}
  render()
}
