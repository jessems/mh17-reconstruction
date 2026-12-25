"""Predict the held region using just the unsigned mean relative to the sill row."""
from prediction import np,read,original,ids,unit,dot,out,csv,zones,deg,save
n,a=original()
B=np.array(read('evidence/trace/model')['basis'])
n=n*np.sign(n@B[:,2])[:,None]
u=unit(B[:,0]-n*(n@B[:,0])[:,None])
v=np.sign(np.linalg.det(B))*np.cross(n,u)
assert v[ids.index('P10')]@B[:,1]>.99
angles=np.arctan2(dot(a,v[:,None,:]),dot(a,u[:,None,:]))
with (out/'sites.csv').open() as source:
 point={r['site']:float(r['mae']) for r in csv.DictReader(source) if r['planes']=='baseline' and r['model']=='point' and r['excluded']!='none'}
rows=[]
for zone,group in zones.items():
 test=np.array([k in group for k in ids])
 theta=np.angle(np.exp(2j*angles[~test]).mean())/2
 err=deg(np.cos(angles[test]-theta))
 for k,e in zip(np.array(ids)[test],err):
  rows.append(dict(excluded=zone,site=k,typical_deg=np.degrees(theta)%180,typical_mae=e.mean(),point_mae=point[k]))
assert len(rows)==len(point)==17
save('typical',rows)
for keys in [['P10'],zones['P10 group'],ids]:
 print(keys[0],len(keys),[np.mean([r[m] for r in rows if r['site'] in keys]) for m in ('typical_mae','point_mae')])
