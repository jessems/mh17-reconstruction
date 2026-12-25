function comparisonRows(box,items,selected,choose,limit,format){
 box.replaceChildren()
 items.forEach(([title,a,b],i)=>{
  const row=document.createElement('button')
  row.className='row';row.setAttribute('aria-pressed',String(i===selected))
  row.innerHTML='<b>'+title+'</b><div>'+[a,b].map((v,j)=>'<i style="width:'+v*100/limit+'%;background:var(--'+(j?'b':'a')+')"></i>').join('')+'</div><span>'+format(a)+'</span><span>'+format(b)+'</span>'
  row.onclick=()=>choose(i);box.append(row)
 })
}
function photoTest(){
 const el=k=>document.getElementById(k),chart=el('errors'),pic=el('arc')
 let selected=4,zoom=false,lines=true
 function render(){
  const r=pair.cases[selected],f=pair.photos[r.held],b=f.box,c=r.contrast
  const pts=[...r.raised,...r.flat],mid=[0,1].map(j=>pts.reduce((s,p)=>s+p[j],0)/pts.length)
  const side=Math.max(...pts.map(p=>Math.max(Math.abs(p[0]-mid[0]),Math.abs(p[1]-mid[1]))))*3.2
  pic.setAttribute('viewBox',(zoom?[mid[0]-side/2,mid[1]-side/2,side,side]:b).join(' '))
  pic.setAttribute('class',lines?'':'hide')
  const line=(points,col,dash='')=>'<polyline fill="none" stroke="'+col+'" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="'+dash+'" vector-effect="non-scaling-stroke" points="'+points.join(' ')+'"/>'
  pic.innerHTML='<image x="'+b[0]+'" y="'+b[1]+'" width="'+b[2]+'" height="'+b[3]+'" href="data:image/png;base64,'+f.image+'"/>'+line(r.flat,'#ffa337','5 4')+line(r.raised,'#32f7e3')
  el('overlay').textContent=lines?'Hide lines':'Show lines'
  el('closeup').textContent=zoom?'Full crop':'Zoom in'
  el('caption').textContent='Test photo · '+r.held
  el('result').textContent=r.anchor+' and '+r.other+' predict a rim '+r.height_mm.toFixed(2)+' mm above the local sheet. The solid line misses by '+r.scores.raised.toFixed(2)+' px in '+r.held+'.'
  el('brightness').textContent='The brightness change across the solid line is '+Math.round(c.raised)+' grey levels, compared with '+Math.round(c.flat)+' across the dashed line. The test samples the predicted positions directly.'
  comparisonRows(chart,pair.cases.map(a=>[a.anchor+' → '+a.held,a.scores.flat,a.scores.raised]),selected,i=>{selected=i;render()},15,v=>v.toFixed(2))
 }
 pic.onclick=el('overlay').onclick=()=>{lines=!lines;render()}
 el('closeup').onclick=()=>{zoom=!zoom;render()}
 render()
}
photoTest()
