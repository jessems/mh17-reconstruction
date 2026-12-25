"""NOS07 exterior to NOS01 interior. The entire upper gap stays out of both fits."""
import hashlib,csv
from pathlib import Path
import numpy as np
import cv2 as cv

P=Path('evidence/inside-window')
P.mkdir(exist_ok=True)
for row in csv.DictReader(open('evidence/nos-front/sources.csv')):
    if row['id'] in ('NOS01','NOS07'):
        path=Path('evidence/nos-front')/(row['id']+'.webp')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
        assert list(cv.imread(str(path),0).shape)==[int(row['height']),int(row['width'])]

# Inspection coordinates in enlarged crops. Left is outboard in both crops.
# NOS01 reflected for picking, NOS07 unchanged. Undo both before analysis.
n1=np.array([[165,156],[1119,249],[1001,256],[782,325],[564,382],[689,427],[607,535],[282,252],[329,294],[412,239],[591,297],[664,275]])
n7=np.array([[106,181],[949,129],[810,169],[640,239],[448,320],[574,330],[522,418],[195,258],[239,286],[291,243],[457,255],[525,228]])
n1=np.c_[1035.5-n1[:,0]/4,127.5+n1[:,1]/4]
n7=n7/1.5+[1023.5,409.5]
labels='outer_turn inner_turn inner_notch junction dark_chip diagonal_start diagonal_neck broad_edge broad_tip shoulder prong narrow_end'.split()
def save(name,header,data):
    with (P/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(data)
save('picks.csv','name role NOS07_x NOS07_y NOS01_x NOS01_y',
     [[tag,'control' if j<7 else 'test',*n7[j],*n1[j]] for j,tag in enumerate(labels)])
x=np.c_[n7,np.ones(len(n7))]
fits=[];reads=[];pairs=[]
for method in ('affine','projective'):
    for omitted in [-1,*range(7)]:
        idx=np.array([i for i in range(7) if i!=omitted])
        if method=='affine':
            p=x@np.linalg.lstsq(x[idx],n1[idx],rcond=None)[0]
        else:
            u=x@cv.findHomography(n7[idx],n1[idx],0)[0].T
            assert (u[:,2]>0).all() or (u[:,2]<0).all()
            p=u[:,:2]/u[:,2:]
        norm=np.linalg.norm
        miss=norm(p-n1,axis=1)
        tag='none' if omitted<0 else labels[omitted]
        reads.extend([[method,tag,labels[i],*p[i],*n1[i],miss[i]] for i in [*([omitted] if omitted>=0 else []),*range(7,12)]])
        for i in range(7,12):
            for j in range(i+1,12):
                a=p[j]-p[i]
                b=n1[j]-n1[i]
                pairs.append([method,tag,labels[i],labels[j],*a,*b,norm(a-b)])
        endpoint=(p[11]-p[7])-(n1[11]-n1[7])
        fits.append([method,tag,np.median(miss[idx]),miss[omitted] if omitted>=0 else '',np.min(miss[7:]),np.median(miss[7:]),np.max(miss[7:]),norm(endpoint)])
save('fits.csv','method omit median_training omitted_error gap_min gap_median gap_max span_error',fits)
save('held.csv','method omit name predicted_x predicted_y observed_x observed_y miss_px',reads)
save('pairs.csv','method omit start end predicted_dx predicted_dy observed_dx observed_dy vector_error_px',pairs)
assert len(fits)==16 and len(reads)==94 and len(pairs)==160
print('All distances in NOS01 pixels.')
for row in fits:print(row[0],row[1],*[round(float(v),2) if v!='' else '-' for v in row[2:]])

# Cross-sections through the narrow downward projection and two visible mesh wires.
profiles=[]
for name,lo,hi,first,last in [('NOS01',862,926,196,210),('NOS07',1324,1338,566,584)]:
    im=cv.imread('evidence/nos-front/'+name+'.webp',0)
    for threshold in [60,85,110]:
        for y in range(first,last+1):
            indices=np.flatnonzero(im[y,lo:hi]<threshold)+lo
            pieces=np.split(indices,np.where(np.diff(indices)>1)[0]+1) if len(indices) else []
            profiles.append([name,threshold,y,len(pieces),' '.join(f'{a[0]}-{a[-1]}' for a in pieces)])
save('profiles.csv','name threshold y count x_inclusive',profiles)
