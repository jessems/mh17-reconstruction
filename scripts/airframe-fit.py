"""Fit intact-photo views. Input picks, dimensions and model choices are in src/airframe.json."""
import numpy as np, json, csv
from pathlib import Path
from scipy.optimize import least_squares
A=Path('evidence/airframe')
S=json.loads(Path("src/airframe.json").read_text())
P=np.array(S['profile'])
def section(x):
    _,a,b,c=[np.interp(x,(P[:,0]-356.8)*62.94/541.4,col) for col in P.T]
    return (1006.4-(a+b)/2)/8.6,(b-a)/17.2,c*3.1/27.4
def skin(x,z,s):
    centre,h,w=section(x)
    return [x,-s*w*np.sqrt(max(0,1-((z-centre)/h)**2)),z]
def anchors(s):
    end,tip,fin=S['tail'][-1],S['wing'][-1],S['fin'][-1]
    return dict(nose=[0,0,-5/8.6],cone=[62.94,0,section(62.94)[0]],
        **{f'door{i+1}':skin(x,.42,s) for i,x in enumerate(S['doors'])},
        finFront=[fin[1],0,fin[0]],finBack=[fin[2],0,fin[0]],
        wingFront=[tip[1],-s*tip[0],tip[3]],wingBack=[tip[2],-s*tip[0],tip[3]],
        tailTip=[end[2],-s*end[0],end[3]],inlet=np.array(S['engine'])*[1,-s,1])
def camera(t,s):
    u,v,k,az,el,r,d=t
    a,b,c=np.sin([az,el,r]);i,j,l=np.cos([az,el,r])
    eye=np.array([a*j,-s*i*j,b]); right=np.array([s*i,a,0])
    down=np.cross(right,eye)
    mat=np.stack([k*(right*l-down*c),k*(down*l+right*c),-eye*d])
    return np.column_stack([mat,[0,0,1]-31.5*mat[:,0]])
def project(x,t,s):
    M=camera(t,s)
    y=M[:,:3]@np.asarray(x).T+M[:,3:4]
    return (y[:2]/y[2]).T+t[:2]
perturb={}
def fit(row):
    s=row['side']; obs=row['observed']; a=anchors(s)
    keys=['nose','door1','door4','finFront','finBack','inlet']
    if 'tailTip' in obs: keys.append('tailTip')
    def solve(ks):
        xyz=[a[k] for k in ks]; uv=np.array([obs[k] for k in ks])
        def loss(t):return (project(xyz,t,s)-uv).ravel()
        x0=[*np.mean(uv,axis=0),16,-.1,0,0,.002]
        return least_squares(loss,x0,bounds=([-50,-50,8,-.8,-.6,-.4,0],[1350,1000,36,.8,.6,.4,.012]),x_scale='jac',ftol=1.e-12).x
    t=solve(keys)
    if row["id"] in ("Z03","Z97"):perturb[row["id"]]={k:solve([p for p in keys if p!=k]) for k in keys}
    def station(t):
        f=lambda x:project([skin(*x,s)],t,s)[0]-obs['mark']
        q=least_squares(f,[50,-.5],bounds=([44,-1.5],[55,.5]))
        return q.x.tolist()
    checks={}
    for name,p in obs.items():
        if name=='mark':continue
        uv=project([a[name]],t,s)[0]
        checks[name]=dict(role='fit' if name in keys else 'check',xyz=np.array(a[name]).tolist(),
                          uv=uv.tolist(),px=np.linalg.norm(uv-p))
    data=dict(matrix=camera(t,s).tolist(),offset=t[:2].tolist(),params=t.tolist(),checks=checks)
    if 'mark' in obs:
        data['registrationXZ']=station(t)
        data['omitOneXZ']={k:station(solve([p for p in keys if p!=k])) for k in keys}
    return data
out={row['id']:fit(row) for row in S['plates']}
with open(A/'checks.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('id,feature,use,x_m,y_m,z_m,u_px,v_px,predict_u,predict_v,miss_px'.split(','))
    for row in S['plates']:
        k=row['id']; data=out[k]
        print(k,np.round(data['params'],4),np.round(data.get('registrationXZ',[]),3))
        for name,q in data['checks'].items():
            w.writerow([k,name,q['role'],*np.round(q['xyz'],5),*row['observed'][name],*np.round(q['uv'],3),round(q['px'],3)])
            print(' ',name,q['role'],np.round(np.array(q['uv'])-row['observed'][name],1))
test=S['test']
a,b=np.array(test['intact']);c,d=np.array(test['broken'])
scale=np.linalg.norm(d-c)/np.linalg.norm(b-a)
out['comparison']={}
for name,val in test['predict'].items():
    pred=c+scale*(val-a);error=pred-test['seen'][name]
    out['comparison'][name]=dict(uv=pred.tolist(),px=np.linalg.norm(error))
print(out['comparison'])
(A/'fits.json').write_text(json.dumps(out,indent=2)+'\n')

# Similarity fit from the mounted cockpit to the intact reference, with fixed camera estimates.
from scipy.spatial.transform import Rotation
inputs=json.loads(Path('src/airframe-cockpit.json').read_text())
meta=json.loads((A/'sources.json').read_text())
nose=Path('evidence/aircraft')
rims=json.loads((nose/'windows.json').read_text())
anchors3d=[rims[j]['points'][k] for j,k in inputs['guides']]
assert all(p['keep'] for p in anchors3d)
xyz=np.array([p['x'] for p in anchors3d]); centre=xyz.mean(axis=0)
keys=['Z03','Z97']; used=inputs['training']
def adjusted(p):
    rot=Rotation.from_rotvec(p[:3]).as_matrix()*p[3]
    return np.c_[rot,p[4:]-rot@centre]
def move(M,X):
    return X@M[:,:3].T+M[:,3]
def predict(key,X,params):
    scale=np.array(meta[key]['size'])/meta[key]['workingSize']
    return (project(X,params,-1)+.5)*scale-.5-inputs[key]['box'][:2]
def aligned(params):
    def loss(p):
        X=move(adjusted(p),xyz[:used])
        return np.concatenate([(predict(k,X,params[k])-inputs[k]['pixels'][:used]).ravel() for k in keys])
    # Initial orientation maps observed vertical and side-window directions into the aircraft axes.
    res=least_squares(loss,[-1.3,1.4,-1.2,1.7,2.25,1,.75],bounds=([-8]*3+[.01,-10,-10,-10],[8]*7))
    return adjusted(res.x),res.x[3]
params={k:np.array(out[k]['params']) for k in keys}
M,scale=aligned(params)
base=move(M,xyz)
trial=dict(matrix=M.tolist(),metresPerLocalUnit=scale,referenceXYZ=base.tolist(),errors={},drop={},projected={})
for k in keys:
    xy=predict(k,base,params[k])
    trial['projected'][k]=xy.tolist()
    err=np.linalg.norm(xy[:len(inputs[k]['pixels'])]-inputs[k]['pixels'],axis=1)
    print(k,err.round(2))
    trial['errors'][k]=err.tolist()
    for name,t in perturb[k].items():
        m,s=aligned({**params,k:t})
        dist=np.linalg.norm(move(m,xyz)-base,axis=1)
        trial['drop'][k+'-'+name]=dict(scale=s,max_m=dist.max(),mean_m=dist.mean(),matrix=m.tolist())
with open(A/'cockpit-checks.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('photo,rim_index,reading_index,role,u_px,v_px,predicted_u,predicted_v,miss_px'.split(','))
    for k in keys:
        for i,err in enumerate(trial['errors'][k]):
            w.writerow([k,*inputs['guides'][i],'fit' if i<used else 'check',*inputs[k]['pixels'][i],
                        *np.round(trial['projected'][k][i],3),round(err,3)])
print('scale',scale, 'sensitivity', [(k,round(v['scale'],3),round(v['max_m'],3)) for k,v in trial['drop'].items()])
checks={}
for row in csv.DictReader((nose/'nose-checks.csv').open()):
    n=int(row['sample']);checks[n]=max(checks.get(n,0),float(row['error_px']))
cloud=json.loads((nose/'nose-points.json').read_text())
samples=[(i,cloud[i-1]) for i,v in sorted(checks.items()) if v<=3]
assert len(samples)==2101
points=move(M,np.array([row[1:4] for _,row in samples]))
print('point ranges',np.round(np.percentile(points,[0,5,50,95,100],axis=0),2))
trial['guides']=[[move(M,np.array([p['x']]))[0].round(5).tolist() if p['keep'] else None for p in g['points']] for g in rims]
(A/'cockpit.json').write_text(json.dumps(trial,indent=2)+'\n')
(A/'cockpit-points.json').write_text(json.dumps([[i,*np.rint(1000*p).astype(int).tolist()] for (i,_),p in zip(samples,points)],separators=(',',':'))+'\n')
