"""Compare the measured directions to arbitrary local directions on the same panel."""
from census import *
c=read('evidence/census/convergence')
old=read('evidence/nine/convergence')['rows']
new=read('evidence/census/axes')
M=np.array(read('evidence/origin/sill-fit')[0]['final'])[:,:3]
M=M/np.linalg.norm(M[0])
assert np.allclose(M@M.T,np.eye(3))
rng=np.random.default_rng(1707)
N=20000
def compare(setname,mode):
 ref=next(r for r in c['results'] if r['set']==setname and r['mode']=='surface')
 ids=ref['ids']
 coords=[];vec=[];normal=[]
 for i,k in enumerate(ids):
  if k in new:
   a=new[k]['runs'][1];vec.append(np.array(a['dirs'])@M.T);normal.append(M@a['n'])
   coords.append(next(p['p'] for p in c['placed'] if p['id']==k))
  else:
   g=old[3*i:3*i+3];coords.append(g[0]['p']);normal.append(g[0]['n']);vec.append([r['a'] for r in g])
 x=np.array(coords)
 v=np.array(vec)
 w=np.cross(np.array(normal)[:,None,:],v)
 # One random angle per physical site. Three readings always move together.
 samples=[]
 for j in range(N//500):
  if mode=='uniform':
   theta=rng.uniform(0,np.pi,(500,len(ids),1,1))
  else:
   n=np.array(normal)
   e=np.array([1.,0.,0.])-n*n[:,0,None]
   e=e/np.linalg.norm(e,axis=1)[:,None]
   avg=v.mean(axis=1)
   bearings=np.arctan2((np.cross(n,e)*avg).sum(1),(e*avg).sum(1))
   theta=(bearings[np.argsort(rng.random((500,len(ids))),axis=1)]-bearings)[...,None,None]
  if not j:theta=np.concatenate([np.zeros_like(theta[:1]),theta])
  u=v*np.cos(theta)+w*np.sin(theta)
  A=np.eye(3)-(u.transpose(0,1,3,2)@u)/3
  rhs=(A@x[None,:,:,None]).sum(axis=1)
  p=np.linalg.solve(A.sum(axis=1),rhs)[:,0:3,0]
  d=x[None,:,:]-p[:,None,:]
  samples.extend(np.sqrt((d*(A@d[...,None])[...,0]).sum(2).mean(1)))
 assert np.isclose(samples[0],ref['rms']), (samples[0],ref['rms'])
 a=np.array(samples[1:])
 return [mode,setname,len(ids),N,round(samples[0],6),*np.quantile(a,[.05,.5,.95]).round(6),np.sum(a<=samples[0]),round(np.mean(a<=samples[0]),5)]
rows=[compare(k,mode) for mode in ['uniform','shuffle'] for k in ['original','stable','all','noTwins','added']]
save('control','mode set sites trials observed_rms_m p05_m median_m p95_m equal_or_closer fraction',rows)
print(*rows,sep='\n')
