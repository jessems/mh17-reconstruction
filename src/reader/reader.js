// The only inputs on this page are anonymous image tiles and their hashes.
const byId = id => document.getElementById(id)
const target=byId('target'), cross=byId('cross'), uncertain=byId('uncertain')
const notice=byId('notice'),progress=byId('progress')
const blank=state=>({state,x:null,y:null})
let index=0,records=tiles.map(()=>blank('empty')),hidden=false,drag=null,dirty=false
const hasPoint=r=>r.x!==null
const count=()=>records.filter(r=>r.state!=='empty').length
const names={read:'Read',uncertain:'Unsure',empty:'Unread',skip:'Skipped'}
const fmt=x=>x.toFixed(2)
const caption=()=>String(index+1).padStart(2,'0')
const move={Left:[-1,0],Right:[1,0],Up:[0,-1],Down:[0,1]}

function drawPoint(){
  const r=records[index]
  const have=hasPoint(r)
  byId('where').textContent=have?'x '+fmt(r.x)+'   y '+fmt(r.y):r.state==='skip'?'Skipped':'No point yet'
  cross.setAttribute('visibility',!have||hidden?'hidden':'visible')
  if(have)cross.setAttribute('transform','translate('+r.x+' '+r.y+')')
  byId('hide').disabled=!have
  byId('hide').textContent=hidden?'Show point':'Hide point'
  byId('hide').setAttribute('aria-pressed',String(hidden))
  uncertain.disabled=!have
  uncertain.checked=r.state==='uncertain'
  byId('next').disabled=r.state==='empty'
  byId('next').textContent=index===tiles.length-1?'Finish':'Next →'
  byId('skip').textContent=have?'Clear':'Skip'
  byId('previous').disabled=index===0
  byId('count').textContent=count()+' of '+tiles.length
  const marker=progress.children[index]
  marker.dataset.state=r.state
  marker.setAttribute('aria-label','Image '+(index+1)+', '+names[r.state])
  document.title='Image '+caption()+' · Mark the centre'
}

function render(){
  const t=tiles[index],side=t.side
  hidden=false
  byId('ordinal').textContent='Image '+caption()
  byId('dimensions').textContent=side+' × '+side+' px'
  const svg=target.querySelector('svg'),photo=byId('photo')
  svg.setAttribute('viewBox','-.5 -.5 '+side+' '+side)
  for(const key of ['x','y'])photo.setAttribute(key,'-.5')
  for(const d of ['width','height'])photo.setAttribute(d,side)
  photo.setAttribute('href','data:image/png;base64,'+t.png)
  for(const [i,b] of [...progress.children].entries()){
    b.dataset.state=records[i].state
    b.setAttribute('aria-current',String(i===index))
    b.setAttribute('aria-label','Image '+(i+1)+', '+names[records[i].state])
  }
  drawPoint()
}

function go(n){
  index=Math.min(tiles.length-1,Math.max(n,0))
  notice.textContent=''
  render()
  target.focus({preventScroll:true})
}
function advance(){
  if(records[index].state==='empty')return
  if(index+1<tiles.length){go(index+1);return}
  const next=records.findIndex(r=>r.state==='empty')
  if(next>=0){go(next);return}
  notice.textContent='All images visited. '+records.filter(hasPoint).length+' readings and '+records.filter(r=>r.state==='skip').length+' skips. Save your CSV to keep them.'
  notice.scrollIntoView({block:'nearest'})
  document.querySelector('[data-save]').focus({preventScroll:true})
}
function change(record){
  records[index]=record
  hidden=false
  notice.textContent=''
  dirty=true
  drawPoint()
}
function mark(x,y){
  const round=n=>Math.max(0,Math.min(tiles[index].side-1,Math.round(4*n)/4))
  change({state:uncertain.checked?'uncertain':'read',x:round(x),y:round(y)})
}
function place(e){
  const box=target.getBoundingClientRect()
  mark((e.clientX-box.left)*tiles[index].side/box.width-.5,(e.clientY-box.top)*tiles[index].side/box.height-.5)
}
function nudge(dir,step){
  const r=records[index],mid=(tiles[index].side-1)/2
  const [dx,dy]=move[dir]
  mark((r.x??mid)+dx*step,(r.y??mid)+dy*step)
}

for(let i=0;i<tiles.length;i++){
  const b=document.createElement('button')
  b.textContent=String(i+1)
  b.onclick=()=>{go(i);target.scrollIntoView({block:'nearest'})}
  progress.append(b)
}
target.onpointerdown=e=>{
  if(!e.isPrimary||e.button!==0)return
  target.focus({preventScroll:true})
  drag=e.pointerId
  target.setPointerCapture(drag)
  place(e)
}
target.onpointermove=e=>{if(drag===e.pointerId)place(e)}
target.onpointerup=target.onpointercancel=target.onlostpointercapture=()=>{drag=null}
target.onkeydown=e=>{
  if(e.altKey||e.metaKey||e.ctrlKey)return
  if(e.key==='Enter'){e.preventDefault();advance();return}
  if(!e.key.startsWith('Arrow'))return
  e.preventDefault()
  nudge(e.key.slice(5),e.shiftKey?1:.25)
}
for(const b of document.querySelectorAll('[data-dir]'))b.onclick=()=>nudge(b.dataset.dir,.25)
byId('hide').onclick=()=>{hidden=!hidden;drawPoint()}
byId('previous').onclick=()=>go(index-1)
uncertain.onchange=()=>change({...records[index],state:uncertain.checked?'uncertain':'read'})
byId('next').onclick=advance
byId('skip').onclick=()=>{
  if(hasPoint(records[index])){change(blank('empty'));return}
  change(blank('skip'))
  advance()
}

function exportText(){
  return [readingHeader,...records.map(({state,x,y},i)=>[tiles[i].tile,tiles[i].rgb_sha256,state,x??'',y??''].join(','))].join('\n')+'\n'
}
document.querySelector('[data-save]').onclick=()=>{
  const a=document.createElement('a'),url=URL.createObjectURL(new Blob([exportText()],{type:'text/csv;charset=utf-8'}))
  a.href=url
  a.download='centre-readings.csv'
  document.body.append(a)
  a.click()
  a.remove()
  setTimeout(()=>URL.revokeObjectURL(url),3000)
  dirty=false
  notice.textContent='Requested a CSV download. Check your downloads before closing the page.'
}
document.querySelector('[data-load]').onclick=()=>byId('load').click()
byId('load').onchange=async()=>{
  const file=byId('load').files[0]
  byId('load').value=''
  if(!file)return
  try{
    if(file.size>65536)throw Error('Use a small CSV from this exercise.')
    const incoming=parseCentreCSV(await file.text(),tiles)
    if(dirty&&!confirm('Replace your current unsaved readings with this file?'))return
    records=incoming
    dirty=false
    go(Math.max(0,records.findIndex(r=>r.state==='empty')))
    notice.textContent='Readings loaded locally.'
  }catch(e){notice.textContent=e.message;notice.scrollIntoView({block:'nearest'})}
}
render()
