"""Shape-only comparisons of the original 17 panel sites. Run opening-shape.py first."""
from prediction import np,read,Path,json,csv,ids,x,views,original,polygons,unit
import shapely as sh
out=Path('evidence/outline-fit');out.mkdir(exist_ok=True)
basis=np.array(read('evidence/trace/model')['basis'])
with open('evidence/opening-shape/round-test.csv') as fp:
 cuts={(r['site'],r['fit']):r for r in csv.DictReader(fp) if r['plane']=='base' and r['placement']=='front'}
def write(name,rows):
 with (out/(name+'.csv')).open('w') as fp:
  w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n')
  w.writeheader();w.writerows(rows)
def standard(q):
 poly=sh.Polygon(q)
 assert poly.is_valid and poly.area>0
 return (q-np.array(poly.centroid.coords)[0])/np.sqrt(poly.area)
def observed():
 for k,c,n,ps in zip(ids,x,original()[0],polygons()):
  e=unit(basis[:,0]-n*(n@basis[:,0]));f=unit(np.cross(n,e))
  if f@basis[:,1]<0:f=-f
  result=[]
  for o,d in ps:
   t=((c-o)@n)/(d@n)
   assert min(t)>0
   result.append(standard((o-c+d*t[:,None])@np.stack([e,f],axis=1)))
  yield k,result
def stretch(k,mode):
 if mode=='Flat':return np.eye(2)
 r=cuts[k,mode];ang=np.radians(float(r['axis_deg']))
 u=np.array([np.cos(ang),np.sin(ang)]);ratio=float(r['ideal_ratio'])
 return (np.eye(2)+(ratio-1)*np.outer(u,u))/np.sqrt(ratio)
def profile(name,r):
 if name in ['Circle','Ellipse']:
  t=np.arange(96)*(np.pi/48)
  p=np.stack([r*np.cos(t),np.sin(t)],axis=1)
 elif name=='Capsule':
  t=np.linspace(-np.pi/2,np.pi/2,49)
  half=np.stack([r-1+np.cos(t),np.sin(t)],axis=1)
  p=np.vstack([half,-half])
 else:
  p=np.array({'Square':[[-1,-1],[1,-1],[1,1],[-1,1]],
   'Rectangle':[[-1,-1],[1,-1],[1,1],[-1,1]],
   'Diamond':[[-1,0],[0,-1],[1,0],[0,1]],
   'Taper':[[-1,-1],[1,-.4],[1,.4],[-1,1]],
   'Triangle':[[-1,-1],[1,0],[-1,1]],
   'Waisted':[[-1,-1],[0,-.55],[1,-1],[1,1],[0,.55],[-1,1]]}[name])*[r,1]
 return standard(p)
def templates(name,step=5):
 # For asymmetric profiles also try short, wide shapes. Ratios refer to the drawn x and y axes.
 asym=name in ['Taper','Triangle']
 ratios=np.array([1.]) if name in ['Circle','Square'] else np.arange(1.,4.51,.25)
 if asym or name=='Waisted':ratios=np.r_[1/ratios[:0:-1],ratios]
 angles=np.arange(0,1 if name=='Circle' else 90 if name=='Square' else 360 if asym else 180,step)
 c=np.cos(np.radians(angles));s=np.sin(np.radians(angles))
 rot=np.stack([c,s,-s,c],axis=1).reshape(-1,2,2)
 shapes=np.stack([profile(name,r) for r in ratios])
 return ratios,angles,shapes[:,None]@rot
def score(p,q):
 a=sh.area(sh.intersection(p,q))
 return a/(2-a)
def main():
 shapes=['Circle','Square','Ellipse','Rectangle','Capsule','Diamond','Triangle','Taper','Waisted']
 obs=dict(observed());models={k:templates(k) for k in shapes}
 ui={k:{'traces':obs[k],'fits':{}} for k in ids};rows=[];common=[];summary=[]
 for mode in ['All','Flat','Hide Panel']:
  for name in shapes:
   ratios,angles,bank=models[name]
   bysite=[]
   for k in ids:
    T=stretch(k,mode)
    cand=sh.polygons(bank@T)
    assert np.max(abs(sh.area(cand)-1))<1e-7
    tests=np.stack([score(cand,sh.Polygon(p)) for p in obs[k]])
    bysite.append(tests)
    ui[k]['fits'].setdefault(mode,{})[name]=[]
    for j,v in enumerate(views):
     train=np.delete(tests,j,axis=0).mean(0)
     a,b=np.unravel_index(train.argmax(),train.shape)
     row=dict(placement=mode,site=k,held=v,shape=name,ratio=ratios[a],rotation_deg=angles[b],training=train[a,b],overlap=tests[j,a,b])
     rows.append(row)
     ui[k]['fits'][mode][name].append(dict(r=ratios[a],angle=int(angles[b]),iou=tests[j,a,b],p=bank[a,b]@T))
   # Infer a common ratio on the other 16 sites. Use two views at this site for rotation only.
   scores=np.array(bysite)
   best_by_ratio=scores.mean(1).max(-1)
   for i,k in enumerate(ids):
    train=np.delete(best_by_ratio,i,axis=0).mean(0)
    a=train.argmax()
    for j,v in enumerate(views):
     b=np.delete(scores[i],j,axis=0).mean(0)[a].argmax()
     common.append(dict(placement=mode,site=k,held=v,shape=name,other_sites_ratio=ratios[a],rotation_deg=angles[b],overlap=scores[i,j,a,b]))
   summary.append(dict(placement=mode,shape=name,local=np.mean([r['overlap'] for r in rows[-51:]]),shared=np.mean([r['overlap'] for r in common[-51:]])))
   print(mode,name,round(summary[-1]['local']*100,2),round(summary[-1]['shared']*100,2),flush=True)
  for k in ids:
   ui[k]['fits'][mode]['Other traces']=[]
   for j,v in enumerate(views):
    others=[p for i,p in enumerate(obs[k]) if i!=j]
    val=np.mean([score(sh.Polygon(p),sh.Polygon(obs[k][j])) for p in others])
    ui[k]['fits'][mode]['Other traces'].append(dict(iou=val,p=others[0],second=others[1]))
 assert len(rows)==len(common)==3*17*3*len(shapes)
 write('views',rows);write('shared',common);write('summary',summary)
 repeats=[dict(site=k,held=v,mean_overlap=ui[k]['fits']['All']['Other traces'][j]['iou']) for k in ids for j,v in enumerate(views)]
 write('repeat',repeats)
 print('Repeat',np.mean([r['mean_overlap'] for r in repeats]))
 for k in ['P10','Below P10','P11']:
  for mode in ['All','Flat','Hide Panel']:
   print(k,mode,sorted([(round(100*np.mean([q['iou'] for q in values]),1),n) for n,values in ui[k]['fits'][mode].items()],reverse=True)[:5])
 (out/'data.json').write_text(json.dumps(ui,default=lambda a:a.round(5).tolist(),separators=(',',':'),allow_nan=False))
if __name__=='__main__':main()
