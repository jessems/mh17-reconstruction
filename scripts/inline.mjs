// Compact, offline edition for the 512,000 character inline viewer.
// Source JPEGs are left intact. Only this preview uses lower-resolution thumbnails.
import fs from 'node:fs'
import vm from 'node:vm'
import {transformSync} from 'esbuild'
import {gzipSync} from 'node:zlib'
import {execFileSync} from 'node:child_process'
// The site view has its own compact export in sites.html.
let html=fs.readFileSync('photo-archive.html','utf8')
  .replace(/<!--AIRCRAFT_START-->[\s\S]*?<!--AIRCRAFT_END-->/,'')
  .replace('<button id="airOpen">Photo 3D</button>','')
  .replace(/<!--GROUND_START-->[\s\S]*?<!--GROUND_END-->/,'')
  .replace('<button id="siteOpen">Wreckage sites</button>','')
// Rescale only the display version. All measurements use the stored JPEGs.
for(const file of fs.readdirSync('evidence').filter(x=>x.endsWith('.jpg'))){
  const original=fs.readFileSync('evidence/'+file).toString('base64')
  const pair=['010.jpg','dsb33.jpg'].includes(file)
  const size=pair?'336x308>':file==='023.jpg'?'325x217>':'86x78>'
  const thumb=execFileSync('convert',['evidence/'+file,'-thumbnail',size,'-quality',pair?'51':'43',...(file==='010.jpg'?['-define','webp:target-size=10500']:[]),'webp:-']).toString('base64')
  html=html.replace('data:image/jpeg;base64,'+original,'data:image/webp;base64,'+thumb)
}
// Preserve the actual frame and panel pixels in photo-archive.html. The small
// attachment is for navigation and uses compressed photo previews only.
const newImages=Object.keys(JSON.parse(fs.readFileSync('src/paths.json','utf8')).ids)
const previewFiles=[
  ...newImages.map(id=>['../paths/'+id+'.jpg',({N025:532,N026:345,N069:166,N049:410,J012:386,J008:353,J006:328,J015:145,J007:311,J058:248,J075:248})[id]||236,32]),
  ['../paths/registered.jpg',258,42],
  ['../outside/frame-15904.jpg',393,37],['../outside/donetsk-110-copy.jpg',305,35],
  ['../outside/donetsk-115-copy.jpg',242,35],['../outside/sky-3569611.jpg',274,36],
  ['nlr-020-70.jpg',702,46],['frame-g.png',690,55],['field.jpg',346,40],
  ['dsb-122-602.jpg',281,43],['nlr-017-50.jpg',225,39],
  ...['CAM','OBS','P1','P2'].map(k=>['../cvr/dsb'+k+'.jpg',193,52])
]
for(const [file,width,quality] of previewFiles){
  const path='evidence/layers/'+file
  const size=Math.round(width*(file.includes('/registered')||file.endsWith('N025.jpg')?1:.68))
  const original=fs.readFileSync(path).toString('base64')
  const budget={'../outside/frame-15904.jpg':6000,'../outside/donetsk-110-copy.jpg':5250,
    '../outside/donetsk-115-copy.jpg':4350,'../outside/sky-3569611.jpg':3600,'field.jpg':7800,
    'frame-g.png':5900,'../paths/N069.jpg':4600,'nlr-020-70.jpg':15100,'../paths/J008.jpg':5000,'../paths/J012.jpg':4900,'../paths/J058.jpg':3000,'../paths/J075.jpg':3000}[file]
  const opts=budget?['-define','webp:target-size='+budget]:[]
  const thumb=execFileSync('convert',[path,'-thumbnail',size+'x>','-strip','-quality',String(quality),...opts,'webp:-']).toString('base64')
  const old='data:image/'+(file.endsWith('png')?'png':'jpeg')+';base64,'+original
  if(!html.includes(old))throw new Error('Missing image '+file)
  html=html.replace(old,'data:image/webp;base64,'+thumb)
}
// The high-magnification tiles must keep every decoded working pixel.
const detail=Object.keys(JSON.parse(fs.readFileSync('src/native.json','utf8')).tiles).map(k=>'native/'+k+'-detail')
for(const name of ['paths/J007-streak','paths/J008-streak','paths/J012-streak','paths/J015-gap','native/J015-detail',...detail]){
  const path='evidence/'+name+'.png'
  const bytes=execFileSync('convert',[path,'-strip','-define','webp:lossless=true','webp:-'])
  const raw=execFileSync('convert',[path,'-depth','8','rgb:-'])
  const decoded=execFileSync('convert',['webp:-','-depth','8','rgb:-'],{input:bytes})
  if(!raw.equals(decoded))throw Error('Tile mismatch '+name)
  html=html.replace('data:image/png;base64,'+fs.readFileSync(path).toString('base64'),'data:image/webp;base64,'+bytes.toString('base64'))
}
// Only the legacy fracture polylines are simplified for preview.
const profile=fs.readFileSync('src/profile.json','utf8'),smaller=JSON.parse(profile)
for(const side of ['left','right'])for(const path of Object.values(smaller[side])){
 const pts=path.filter((p,i)=>i%3===0||i===path.length-1).map(p=>p.map(v=>+v.toFixed(2)))
 path.splice(0,path.length,...pts)
}
html=html.replace(profile,JSON.stringify(smaller))
const css=`body{background:transparent;font-family:var(--font-sans,system-ui)}header{padding:7px 1px 13px;background:transparent;color:var(--foreground);border:none}header .meta{color:var(--muted-foreground)}header button{color:#eef5fc}.stage{height:490px;border-radius:var(--radius,10px) var(--radius,10px) 0 0}footer{border-radius:0 0 var(--radius,10px) var(--radius,10px)}dialog{max-height:650px}#zoomPhoto{height:400px}@media(max-width:630px){.stage{height:385px}dialog{max-height:580px}#zoomPhoto{height:278px}}`
html=html.replace('</style>',css+'</style>').replace(/58dvh/g,'384px').replace(/45dvh/g,'298px').replace(/94dvh/g,'700px').replace(/92dvh/g,'650px').replace(/63dvh/g,'400px').replace(/calc\(100dvh - \d+px\)/g,'600px')
// Keep the detailed study areas readable without a full-size background.
const tiles={J008:[514,155,142,107],J012:[343,291,216,163],J058:[571,199,249,199],J075:[435,249,165,137]}
const context={J012:[91,116,450,340],J058:[539,50,485,367],J075:[417,159,287,217]}
for(const [id,[x,y,w,h]] of Object.entries(context)){
  const bytes=execFileSync('convert',['evidence/paths/'+id+'.jpg','-crop',w+'x'+h+'+'+x+'+'+y,'+repage','-thumbnail','274x>','-strip','-define','webp:target-size=5150','webp:-'])
  html=html.replace('const photos={','const photos={'+id+'Context:"data:image/webp;base64,'+bytes.toString('base64')+'",')
}
for(const [id,[x,y,w,h]] of Object.entries(tiles)){
  const bytes=execFileSync('convert',['evidence/paths/'+id+'.jpg','-crop',w+'x'+h+'+'+x+'+'+y,'+repage','-strip','-quality','68','webp:-'])
  html=html.replace('const photos={','const photos={'+id+'Tile:"data:image/webp;base64,'+bytes.toString('base64')+'",')
}
const rows={J012:[366,310,151,212],J008:[478,119,221,402]}
const extents={}
for(const [suffix,group] of Object.entries({Rows:rows,Context:context,Tile:tiles})){
  for(const [id,box] of Object.entries(group))extents[id+suffix]=box
}
html=html.replace('const photos={','const photos={extents:'+JSON.stringify(extents)+',')
for(const [id,[x,y,w,h]] of Object.entries(rows)){
  const bytes=execFileSync('convert',['evidence/paths/'+id+'.jpg','-crop',w+'x'+h+'+'+x+'+'+y,'+repage','-strip','-define','webp:target-size='+(id==='J012'?3900:5400),'webp:-'])
  html=html.replace('const photos={','const photos={'+id+'Rows:"data:image/webp;base64,'+bytes.toString('base64')+'",')
}
// Compress data together, preserving all readings. Scripts remain plain JS.
const packed={}
// Pack complete literal descriptions only. Expressions and strings with
// escapes stay in the scripts and the photograph budget is unchanged.
packed.descriptions=[]
for(const file of ['app','paths','streak','gap','native','three','layers']){
  const script=fs.readFileSync('src/'+file+'.js','utf8')
  if(!html.includes(script))throw Error('Missing script '+file)
  const compact=script.replace(/^( +(?:text:|method:|method=|body=|caveat=|round\?|key==='span'\?|wideTest\(key\)\?))'([^'\\\n]+)'(\},?|:)?$/gm,(_,start,text,end)=>{
    const i=packed.descriptions.push(text)-1
    return start+'decoded.descriptions['+i+']'+(end||'')
  })
  html=html.replace(script,()=>compact)
}
// Store the static page markup alongside the stylesheet, keeping JS executable as-is.
html=html.replace(/<body>([\s\S]*?)<script>/,(_,markup)=>{
  packed.markup=markup
  return '<body><script>'
})
html=html.replace(/<style>([\s\S]*?)<\/style>/,(_,sheet)=>{
  packed.sheet=transformSync(sheet,{loader:'css',minifyWhitespace:true,charset:'utf8'}).code
  return '<style id="compactStyle">body{visibility:hidden}</style>'
})
for(const [id,file] of Object.entries({twoView:'estimate',profile:null,tracks:'tracks',photoData:'photo',layerStudy:'layers',marksRead:'layer-readings',pathData:'paths',pathPicks:'path-readings',reversePicks:'reverse-readings',reverseData:'reverse',rowTest:'row-test',threeData:'three',reliefData:'relief',nativeData:'native',fourthData:'fourth',gapData:'gap',streakData:'streak',recorder:'recorder',issueLog:null})){
  let raw
  if(id==='profile')raw=JSON.stringify(smaller)
  else if(id==='issueLog')raw=html.split('const issueLog=')[1].split(';\n')[0]
  else raw=fs.readFileSync('src/'+file+'.json','utf8').trim()
  if(['recorder','pathData'].includes(id))raw=JSON.stringify(JSON.parse(raw))
  if(!html.includes(id+'='+raw))throw Error('Missing compact data '+id)
  packed[id]=JSON.parse(raw)
  html=html.replace(id+'='+raw,id+'=decoded.'+id)
}
// Render the static archive notes once, with the same model as the compact viewer.
const content=fs.readFileSync('src/content.js','utf8')
const model=fs.readFileSync('src/model.js','utf8')
const twoView=JSON.parse(fs.readFileSync('src/estimate.json','utf8'))
packed.archive=vm.runInNewContext(model+'\n'+content+'\n;({notes,pics})',{twoView,profile:smaller})
const compactContent=content.slice(0,content.indexOf('const pics='))+
  'const {notes,pics}=decoded.archive\n'+content.slice(content.indexOf('function traceCaption'),content.indexOf('const modelRows='))
if(!html.includes(content))throw Error('Missing archive content')
html=html.replace(content,()=>compactContent)
// The notes are constant in the full viewer. Preserve their rendered HTML
// in the same compressed archive without changing the image budget.
for(const [name,file,stop] of [['photoNotes','photographs','photoCrop'],['recorderNotes','recorder','audioCamera']]){
  const source=fs.readFileSync('src/'+file+'.js','utf8').split('function '+stop+'(')[0]
  const prefix=source.slice(source.indexOf('const '+name+'='))
  if(!html.includes(prefix))throw Error('Missing notes '+name)
  packed[name]=vm.runInNewContext(content.slice(0,content.indexOf('const pics='))+source+'\n;'+name,{photoData:packed.photoData})
  html=html.replace(prefix,'const '+name+'=decoded.'+name+'\n')
}
// Keep the full image table and all readings together in the compressed archive.
html=html.replace(/const photos=(\{[^\n]+\})\n/,(_,table)=>{
  packed.photos=vm.runInNewContext('('+table+')')
  return 'const photos=decoded.photos\n'
})
if(!packed.photos?.gapNative)throw Error('Missing inline photo table')
// basE91, excluding the JS string delimiter, escape and HTML tag opener.
// Two digits hold 8192 values plus 89 extra, so consume a 14th bit for 0..88.
// Pad the last pair and stop decoding at the exact byte count.
const alphabet=Array.from({length:94},(_,i)=>String.fromCharCode(33+i))
  .filter(c=>!['"','\\','<'].includes(c)).join('')
// WebP thumbnails are already compressed. Store their bytes after the gzip
// stream and restore the original data URLs when loading the compact viewer.
const binary=[]
for(const [key,url] of Object.entries(packed.photos)){
  if(typeof url!=='string'||!url.startsWith('data:image/webp;base64,'))continue
  const bytes=Buffer.from(url.split(',')[1],'base64')
  if('data:image/webp;base64,'+bytes.toString('base64')!==url)throw Error('Malformed thumbnail '+key)
  binary.push(bytes)
  packed.photos[key]=bytes.length
}
// Small register changes shift gzip block boundaries. Keep the smallest
// stream without reducing image quality or dropping any source records.
const manifestText=JSON.stringify(packed)
const manifest=[5,6,7,8,9].map(memLevel=>gzipSync(manifestText,{level:9,memLevel}))
  .sort((a,b)=>a.length-b.length)[0]
const data=Buffer.concat([manifest,...binary])
function encode91(bytes,digits){
  let bits=0,n=0,out='',i=0
  while(i<bytes.length||bits>0){
    while(bits<14&&i<bytes.length){
      n|=bytes[i++]<<bits
      bits+=8
    }
    const width=(n&8191)>88?13:14
    const pair=n&((1<<width)-1)
    out+=digits[pair%91]+digits[Math.floor(pair/91)]
    n>>>=width
    bits-=width
  }
  return out
}
function decode91(input,digits,length){
  const out=new Uint8Array(length)
  let bits=0,n=0,j=0
  for(let i=0;i<input.length;i+=2){
    const pair=digits.indexOf(input[i])+91*digits.indexOf(input[i+1])
    n|=pair<<bits
    bits+=(pair&8191)>88?13:14
    while(bits>=8&&j<length){
      out[j++]=n&255
      n>>>=8
      bits-=8
    }
  }
  return out
}
const encoded=encode91(data,alphabet)
if(!data.equals(decode91(encoded,alphabet,data.length)))throw Error('Inline data mismatch')
const readData=`const bytes=(${decode91})("${encoded}","${alphabet}",${data.length})
let cursor=${manifest.length}
const decoded=await new Response(new Blob([bytes.subarray(0,cursor)]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
for(const [id,size] of Object.entries(decoded.photos)){
  if(typeof size!=='number')continue
  let raw=''
  for(const b of bytes.subarray(cursor,cursor+size))raw+=String.fromCharCode(b)
  decoded.photos[id]='data:image/webp;base64,'+btoa(raw)
  cursor+=size
}
if(cursor!==bytes.length)throw Error('Invalid thumbnail index')
document.body.insertAdjacentHTML('afterbegin',decoded.markup)
document.getElementById('compactStyle').textContent=decoded.sheet`
html=html.replace(/<script>([\s\S]*?)<\/script>/,(_,js)=>'<script>'+transformSync('(async()=>{'+readData+'\n'+js+'\n})()',{target:'es2022',charset:'utf8',minify:true}).code+'</script>')
if(Buffer.byteLength(html)>512000)throw Error('Inline file too large '+html.length)
fs.writeFileSync('inline.html',html)
console.log(html.length)
