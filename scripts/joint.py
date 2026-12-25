"""One trial with all cockpit bearings. Rebuild after prediction.py and roof-test.py."""
from prediction import np,cv,read,Path,json,csv,norm,unit,deg,ray,search
from assembly import xform,angle
from census import project
import hashlib,os,zipfile
out=Path('evidence/joint');out.mkdir(exist_ok=True)
def write(k,d):(out/(k+'.json')).write_text(json.dumps(d,default=lambda v:v.tolist(),allow_nan=False,separators=(',',':'))+'\n')
def table(k,rows):
 with (out/(k+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
F=read('evidence/assembly/features')
P=read('evidence/prediction/model')
R=read('evidence/roof-test/model')
C=read('evidence/census/data')
records={s['id']:s for s in C['rows']}
mesh=read('evidence/assembly/mesh');points=np.array(mesh['July panel']['vertices'])[:,:3]
poses={k:np.array(m) for k,m in read('evidence/assembly/registration').items() if k in ['front','fixedScale','side']}
poses['measured']=np.array(read('evidence/panel-place/pose')['measured']) # see PANEL-PLACE.md
traces=read('src/joint-rims')
def extract():
 root=Path(os.environ.get('MH17_RESEARCH', 'research')) / 'flickr'
 if not (root/'photos.csv').exists():return
 photos={'J'+j['position'].zfill(3):j for j in csv.DictReader(open(root/'photos.csv')) if '07-23' in j['album']}
 for v in sorted(set(v for k in traces for v in records[k]['pts'])):
  j=photos[v]
  with zipfile.ZipFile(next((root/'reserve').glob(j['album']+'*.zip'))) as z:raw=z.read(j['member'])
  assert hashlib.sha256(raw).hexdigest()==C['sources'][v]['sha256']
  img=cv.imdecode(np.frombuffer(raw,np.uint8),1)
  for k in traces:
   if v not in records[k]['pts']:continue
   l,t,w=records[k]['measure'][v]['box']
   cv.imwrite(str(out/(k+'-'+v+'.png')),img[t:t+w,l:l+w])
def extra(k,radius):
 c=np.array(F[k]['x']);p=points[norm(points-c)<radius];assert len(p)>10
 _,s,V=np.linalg.svd(p-p.mean(0),full_matrices=False)
 n=V[2];a=[];stats=[]
 for v,U in traces[k].items():
  xy=(np.array(U)+records[k]['measure'][v]['box'][:2]+.5)/2.25
  eye,d=ray(v,xy);t=((c-eye)@n)/(d@n);assert min(t)>0
  q=eye+t[:,None]*d
  m=cv.moments(np.float32((q-c)@V[:2].T*1000))
  l,W=np.linalg.eigh([[m['mu20'],m['mu11']],[m['mu11'],m['mu02']]])
  axis=W[:,1]@V[:2];a.append(axis)
  stats.append(dict(site=k,radius=radius,view=v,mesh_samples=len(p),thickness_ratio=s[-1]/s[1],aspect=np.sqrt(l[1]/l[0]),incidence_deg=angle(eye-c,n),dx=axis[0],dy=axis[1],dz=axis[2]))
 for row in stats:row['spread_deg']=max(angle(i,j) for i in a for j in a)
 return dict(n=n,axes=a,views=list(traces[k])),stats
def catalog():
 info={};stats=[]
 for k,f in F.items():
  info[k]=dict(x=f['x'],part=f['part'],region='Panel' if f['part']=='July panel' else 'Roof' if f['part']=='Roof' else 'Windows' if 'screen' in f['part'] else 'Plate' if f['part'] in ['Front plate','Folded cover'] else 'Sill')
 for i,k in enumerate(P['ids']):
  info[k].update(n=P['normals'][i],axes=F[k]['axes'],views=['J007','J012','J015'])
 for k in traces:
  for radius in [.13,.18,.23]:
   a,st=extra(k,radius);stats.extend(st)
   if radius==.18:info[k].update(a)
 for k,r in R.items():
  if k=='streak':info[k]=dict(part='Roof',region='Roof',x=r['x'])
  assert np.allclose(info[k]['x'],r['x'])
  info[k].update(n=r['n'],axes=[v['axis'] for v in r['views'].values()],views=list(r['views']))
 table('additional',stats)
 for k in traces:
  print(k,[round(next(r['spread_deg'] for r in stats if r['site']==k and r['radius']==z),1) for z in [.13,.18,.23]])
 mapping={}
 for k,r in records.items():
  name=k.split('-',1)[-1] if r['group'] in ['Front','Roof'] else k
  if name=='small':name='lower'
  if name in info:
   assert name not in mapping.values()
   mapping[k]=name;info[name]['record']=k
  else:
   assert k not in info
   info[k]=dict(record=k,region=r['group'],part='Unplaced')
 for k,r in info.items():
  c=records.get(r.get('record'),{})
  if 'axes' in r:reason='Mesh plane trial' if k in traces else 'Angular trial'
  elif 'x' in r:reason='Disputed location' if k=='S2' else 'Position only'
  elif r['region']=='November':reason='No aircraft registration'
  elif r['region']=='Roof':reason='Roof position failed'
  elif c.get('hold') is not None:reason='Panel position failed'
  else:reason='Fewer than three views'
  r['status']=reason
  if k=='streak':r['status']='Composite streak'
 assert len(mapping)==51 and len(info)==336
 table('inventory',[dict(site=k,record=r.get('record',''),region=r['region'],part=r['part'],status=r['status'],axes=len(r.get('axes',[])),location_photos=' '.join(records.get(r.get('record'),{}).get('pts',F.get(k,F['start']).get('obs',{}))),axis_photos=' '.join(r.get('views',[]))) for k,r in info.items()])
 return info
def solve(info,mode,scenarios):
 M=poses[mode];sites=[k for k,r in info.items() if 'axes' in r]
 X=[];A=[];N=[];ix=[];views=[];regions=[]
 for i,k in enumerate(sites):
  s=info[k];a=np.array(s['axes']);n=np.array(s['n']);x=np.array(s['x'])
  if s['region']=='Panel':
   a=unit(a@M[:,:3].T);n=unit(M[:,:3]@n);x=xform(M,x)
  assert np.max(abs(a@n))<1e-6
  X.extend([x]*len(a));A.extend(a);N.extend([n]*len(a));ix.extend([i]*len(a))
  views.extend(s['views']);regions.append(s['region'])
 X=np.array(X);A=np.array(A);N=np.array(N);ix=np.array(ix)
 assert len(sites)==31 and len(ix)==97,(len(sites),len(ix))
 results={};rows=[];summary=[]
 for scenario,group in scenarios.items():
  ok=np.array([k in group for k in sites]);mask=ok[ix]
  weights=1/np.bincount(ix)[ix]
  if scenario=='Balanced':
   weights=weights/np.array([regions.count(r) for r in regions])[ix]
  case={}
  for method in ['point','parallel']:
   vec,p,starts=search(N,A[:,None,:],mask,method=='parallel',x=X,weights=weights)
   u=vec-N*(N*vec).sum(1)[:,None];frac=norm(u)/norm(vec)
   errors=deg((unit(u)*A).sum(1));assert min(frac)>1e-8
   e=np.bincount(ix,weights=errors)/np.bincount(ix)
   if scenario=='Original' and method=='point':
    assert norm(p-xform(M,P['fits']['All']['point']['p']))<.001
   q=p if p is not None else [None]*3
   item=dict(p=p,dir=vec[0] if p is None else None,errors=dict(zip(sites,e)),mae=e[ok].mean(),test=e[~ok].mean() if (~ok).any() else None)
   case[method]=item
   summary.append(dict(placement=mode,trial=scenario,model=method,sites=int(sum(ok)),readings=int(sum(mask)),aft=q[0],right=q[1],up=q[2],train_mean_deg=item['mae'],excluded_mean_deg=item['test'],min_train_projected_fraction=min(frac[mask]),matching_starts=starts))
   for j,i in enumerate(ix):rows.append(dict(placement=mode,trial=scenario,model=method,site=sites[i],region=regions[i],used=int(ok[i]),view=views[j],angle_deg=errors[j],projected_fraction=frac[j]))
  results[scenario]=case
 return results,summary,rows
def main():
 extract();info=catalog()
 ids=[k for k in info if 'axes' in info[k]]
 scenarios={'All':ids,'Original':P['ids'],'Balanced':ids,'Without extra':[k for k in ids if k not in traces],
  'Openings only':[k for k in ids if info[k]['region']=='Panel' or k=='open'],
  'No weak marks':[k for k in ids if k not in [*traces,'round','pit','streak','lower']]}
 for reg in ['Panel','Roof','Plate','Windows']:
  scenarios['Hide '+reg]=[k for k in ids if info[k]['region']!=reg]
 for k in ids:scenarios['omit '+k]=[j for j in ids if j!=k]
 results={};detail=[];rows=[]
 for mode in poses:
  cases=scenarios if mode in ['front','measured'] else {k:v for k,v in scenarios.items() if not k.startswith('omit ')}
  result,s,d=solve(info,mode,cases)
  rows+=s;detail+=d
  results[mode]={k:v for k,v in result.items() if not k.startswith('omit ')}
  if mode in ['front','measured']:
   print(mode)
   for k,t in result.items():
    if not k.startswith('omit '): print(k,np.round(t['point']['p'],3),np.round([t['point']['mae'],t['parallel']['mae']],2))
 table('fits',rows);table('errors',detail)
 write('model',dict(info=info,poses=poses,results=results,scenarios={k:v for k,v in scenarios.items() if not k.startswith('omit ')}))
if __name__=='__main__':main()
