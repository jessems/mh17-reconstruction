"""Build standalone and compact versions without external requests."""
from joint import *
import gzip,base64
def b64(data):return base64.b64encode(data).decode()
tiles=[cv.imread('evidence/census/tile%d.webp'%i) for i in range(7)]
h16=cv.imread('evidence/aircraft/H16.jpg')
assert list(h16.shape[1::-1])==read('evidence/aircraft/cameras')['nose']['H16']['size']
from prediction import polygons,ids,views
manual={k:{v:project(v,o+di)*2.25-.5 for v,(o,di) in zip(views,ps)} for k,ps in zip(ids,polygons())}
def detail(k,r):
 if k in R:
  for v,q in R[k]['views'].items():
   folder='cockpit-state' if v in ['L08','D295'] else 'aircraft'
   path={'plate':'evidence/roof-test/plate.png','X16':'evidence/cockpit-state/X16-roof.png'}.get(v,'evidence/'+folder+'/'+v+'.jpg')
   im=cv.imread(path);a=np.array(q['poly']);wh=max(64,int(np.ptp(a,axis=0).max()*1.8))
   x,y=np.int32((a.max(0)+a.min(0)-wh)/2)
   roi=cv.copyMakeBorder(im,wh,wh,wh,wh,cv.BORDER_CONSTANT)[y+wh:y+wh*2,x+wh:x+wh*2]
   assert roi.shape[:2]==(wh,wh)
   yield v,roi,((a-[x,y]+.5)*288/wh).round(1).tolist()
  return
 if 'record' in r:
  row=records[r['record']]
  r['note']=row['note']
  for v,m in row['measure'].items():
   if k in traces and v in traces[k]:
    yield v,cv.imread(str(out/(k+'-'+v+'.png'))),traces[k][v]
   else:
    ix=m['tile'];x=ix%10*184;y=ix//10%10*184
    poly=None
    if k in manual and v in manual[k]:
     l,t,w=m['box']
     poly=((manual[k][v]-[l,t]+.5)*288/w).round(1).tolist()
    yield v,tiles[ix//100][y:y+184,x:x+184],poly
 else:
  u=np.mean([F[i]['obs']['H16'] for i in (['start','end'] if k=='streak' else [k])],0)
  x,y=np.int32(u)
  yield 'H16',cv.copyMakeBorder(h16,70,70,70,70,cv.BORDER_CONSTANT)[y:y+140,x:x+140],None
for compact in [True,False]:
 d=read('evidence/joint/model')
 d['mesh']=mesh
 for piece in mesh.values():piece['vertices']=np.round(piece['vertices'],4).tolist()
 d['windows']=list(csv.DictReader(open(out/'windows.csv')))
 d['omit']={r['trial'][5:]:[float(r[col]) for col in ('aft','right','up')] for r in csv.DictReader(open(out/'fits.csv')) if r['placement']=='front' and r['trial'].startswith('omit ') and r['model']=='point'}
 thumbs={}
 for k,r in d['info'].items():
  photos=list(detail(k,r))
  if compact and 'axes' not in r:continue
  if 'axes' in r:
   photos=[a for a in photos if a[0] in r['views']]
   assert len(photos)==len(r['views']) and all(q[2] for q in photos),k
  if compact:photos=photos[:1]
  thumbs[k]=[]
  for v,im,line in photos:
   if compact:im=cv.resize(im,(94,94),interpolation=cv.INTER_AREA)
   webp=cv.imencode('.webp',im,[cv.IMWRITE_WEBP_QUALITY,49 if compact else 90])[1]
   thumbs[k].append([v,b64(webp),line])
 suffix='-preview' if compact else ''
 textures=Path('prediction'+suffix+'.html').read_text().split('const pics=')[1].split(',encoded=')[0]
 assert all(q['view'] in json.loads(textures) for q in mesh.values())
 payload=b64(gzip.compress(json.dumps(d,separators=(',',':')).encode(),mtime=0))
 script='const pics='+textures+',encoded="'+payload+'",thumbs='+json.dumps(thumbs,separators=(',',':'))+';\n'
 html=Path('src/joint.html').read_text().replace('FULL','' if compact else 'full').replace('/*APP*/',script+Path('src/photo-mesh.js').read_text()+'\n'+Path('src/joint.js').read_text())
 print(suffix,len(html),len(textures),len(payload))
 Path('joint'+suffix+'.html').write_text(html)
