"""Same marks, angles read from one photograph or the other. Run: python scripts/spray-pairs.py WORK"""
import csv,sys
sys.path.insert(0,'scripts')
import spray as s
from spray import *
keep=s.T.copy();rows=[]
for a,b in [('J007','J012'),('J007','J015'),('J012','J015')]:
 i=np.array([k for k,g in enumerate(G) if a in g and b in g])
 for v in (a,b):
  t=keep.copy();t[i]=np.array([D[v]['t'][G[k][v]] for k in i]);s.T[:]=unit(t-N*(t*N).sum(1)[:,None])
  p,q,h=[fit(m,i,'direction') for m in ['parallel','point','trend']];g=(loglike('point',q,i,'direction')-loglike('parallel',p,i,'direction')).sum()
  rows.append(dict(marks_shared_by=a+' '+b,marks=len(i),angles_from=v,gain=g,distance=np.exp(q[2]),aft=loc(q)[0],right=loc(q)[1],up=loc(q)[2],turn_per_m_aft=np.degrees(h[1]),turn_per_m_up=np.degrees(h[2])));print({k:x if isinstance(x,(str,int)) else round(float(x),2) for k,x in rows[-1].items()})
with (out/'same-marks.csv').open('w') as f:w=csv.DictWriter(f,rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
