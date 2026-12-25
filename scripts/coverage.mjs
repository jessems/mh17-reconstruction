import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import vm from 'node:vm'

const read=p=>fs.readFileSync(p,'utf8')
const json=p=>JSON.parse(read(p))
const panel=json('src/cockpit-state.json').panel
const extra=json('src/extra-rims.json')
const rows=read('evidence/repeat/sources.csv').split('\n').map(r=>r.trim().split(',')).filter(r=>r[1]==='J007')
const reserve=(process.env.MH17_RESEARCH || 'research')+'/flickr/reserve'
const original=process.argv[2] || reserve+'/'+(fs.readdirSync(reserve).find(f=>/^2014-07-23-site-.*\.zip$/.test(f)) || '2014-07-23-site-verified-members.zip')
const bytes=original.endsWith('.zip')?execFileSync('unzip',['-p',original,rows[0][8]],{maxBuffer:8000000}):fs.readFileSync(original)
assert.equal(createHash('sha256').update(bytes).digest('hex'),rows[0][9])
const scale=4608/2048
// Approximate pointer centres only. Ring size is a display choice.
const marks=json('evidence/nine/model.json').holes.map(({id,axes})=>{
 assert.equal(axes.length,3)
 let xy=panel[id==='Below P10'?'below':id]?.J007
 if(extra[id]){
  const {region,J007}=extra[id]
  const row=rows.find(r=>r[0]===region)
  xy=[0,1].map(j=>(Number(row[3+j])+J007.reduce((sum,p)=>sum+p[j],0)/J007.length)/scale)
 }
 return {id,xy,r:({P10:47,P11:36,H2:39})[id]||30,model:true}
})
assert.equal(marks.length,9)
// Selected by sight on J007. These are local photo pointers, without cross-view IDs.
const others=[
 ['Left edge',139,634,39],['Window sill',493,560,33],['Torn edge at left',180,787,56],
 ['Fold beside P10',666,653,44],['Dark area below fold',687,750,34],
 ['Torn cluster above P11',1090,490,62],['Upper pair · left',1425,347,37],
 ['Upper pair · right',1505,320,36],['Long upper gap',1658,235,78],
 ['Wide gap above H2',1625,391,60],['Far right edge',1900,535,28],
 ['Two marks in red paint',1924,798,34],['Lower red area',1751,1066,37]
]
others.forEach(([name,x,y,r],i)=>marks.push({id:'Area '+(i+1)+' · '+name,xy:[x,y],r,model:false}))
const webp=args=>'data:image/webp;base64,'+execFileSync('convert',['jpg:-',...args,'webp:-'],{input:bytes,maxBuffer:2000000}).toString('base64')
const overview=webp(['-resize','1440x','-quality','79'])
const tiles=marks.flatMap(({xy:[x,y]})=>{
 const left=Math.round(scale*x)-180,top=Math.round(scale*y)-110
 assert(left>=0&&top>=0&&left+360<=4608&&top+220<=2592)
 return ['(','-clone','0','-crop','360x220+'+left+'+'+top,'+repage',')']
})
const strip=webp([...tiles,'-delete','0','-append','-quality','88'])
const html=read('src/coverage.html').replace('/*MARKS*/',JSON.stringify(marks)).replace('OVERVIEW_URI',overview).replace('STRIP_URI',strip)
new vm.Script(html.split('<script>')[1].split('</script>')[0])
fs.writeFileSync('coverage.html',html)
console.log(marks.length,Buffer.byteLength(html))
