"""Follow the interrupted brightness peaks using only reduced photographs."""
import csv
from hashlib import sha256
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

cv.setNumThreads(2)
cv.setRNGSeed(15)
base=Path('evidence/paths')
inventory={r['id']:r for r in csv.DictReader((base/'inventory.csv').open())}
views=json.loads(Path('src/streak.json').read_text())
images={}
tiles={k:v['tile'] for k,v in views.items()}
tiles['J015']=[40,267,36,28]
for k in tiles:
    path=base/(k+'.jpg')
    assert sha256(path.read_bytes()).hexdigest()==inventory[k]['sha256']
    images[k]=np.asarray(Image.open(path).convert('RGB'),dtype=np.int16)
    assert images[k].shape==(576,1024,3)
display=[38,259,40,36]
x,y,w,h=display
Image.fromarray(images['J015'][y:y+h,x:x+w].astype('uint8')).save(base/'J015-gap.png',optimize=True)


def save(name,fields,rows):
    with open('gap-'+name+'.csv','w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(fields.split())
        for row in rows:
            writer.writerow([round(float(z),10) if isinstance(z,(float,np.floating)) else z for z in row])


def envelope(k,points):
    # x = b + m*(y-y0). Bound all lines passing within half a pixel
    # horizontally at each sampled row by intersecting closed strips.
    x,y=points.T
    t=y-y[0]
    A=np.c_[np.ones(len(t)),t]
    edges=np.vstack([A,-A])
    limits=np.r_[x+.5,.5-x]
    vertices=[]
    for i,u in enumerate(edges):
        for j,v in enumerate(edges[:i]):
            if u[0]*v[1]==u[1]*v[0]:continue
            p=np.linalg.solve([u,v],limits[[i,j]])
            if np.all(edges@p<=limits+1e-9):vertices.append(p)
    assert vertices
    for row in range(y[0],y[-1]+1):
        values=np.array(vertices)@[1,row-y[0]]
        bounds.append([k,row,values.min(),values.max()])


def compare_windows(k,name,xx,yy):
    # Freeze the rasterised path. Slide without changing its shape.
    # Count placements rather than treating adjacent windows as trials.
    for c,colour in enumerate('RGB'):
        g=images[k][:,:,c]
        for step in (1,2,3):
            a=g[:,step:-step]-np.maximum(g[:,2*step:],g[:,:-2*step])
            w=a.shape[1]-np.ptp(xx)
            h=a.shape[0]-np.ptp(yy)
            observed=a[yy,xx-step]
            blocks=np.stack([a[j:j+h,i:i+w] for i,j in zip(xx-xx.min(),yy-yy.min())])
            count=(blocks>0).sum(0)
            weakest=blocks.min(0)
            hits=(observed>0).sum()
            scans.append([k,name,colour,step,len(yy),hits,observed.min(),w,
                          (count[yy[0]]>=hits).sum(),w*h,(count>=hits).sum(),
                          (weakest>=observed.min()).sum()])


def evaluate(k,name,train,check,first,last,quadratic=False):
    xs,ys=train.T
    x=xs.astype(float)
    im=images[k]
    if quadratic:
        left,centre,right=im[ys[:,None],xs[:,None]+np.arange(-1,2),1].T
        x+=.5*(right-left)/(2*centre-left-right)
    a,b=np.polyfit(ys,x,1)
    errors=abs(a*check[:,1]+b-check[:,0])
    yy=np.arange(first,last+1)
    # Snap numerical noise before resolving exact half-column ties to even.
    xx=np.rint(np.round(a*yy+b,9)).astype(int)
    rows=im[yy[:,None],xx[:,None]+np.arange(-1,2)]
    strong=rows[:,1]>np.maximum(rows[:,0],rows[:,2])
    fits.append([k,name,len(ys),len(check),a,b,errors.mean(),errors.max(),(errors<=1+1e-9).sum(),
                 first,last,*strong.sum(0),strong.all(1).sum()])
    if name in ('down','up','without_190','quadratic_down'):
        compare_windows(k,name,xx,yy)
    if name not in ('down','up','without_190','quadratic_down'):return
    start,end=views[k]['ridge']['points'][0][1],views[k]['ridge']['points'][-1][1]
    for y in range(start,end+1):
        xf=a*y+b
        col=round(round(float(xf),9))
        rgb=im[y,col-1:col+2]
        part='fit' if y in ys else 'test' if first<=y<=last else 'between'
        samples.append([k,name,part,y,xf,col,*rgb.ravel()])
    if k=='J008':
        # Little image grid for the row inspector. Display bytes are green values.
        ui[name]=dict(points=np.column_stack([x,ys]).round(5).tolist(),line=[a,b],
                      values=[[r[5],int(r[7]),int(r[10]),int(r[13])] for r in samples[-(end-start+1):]])


fits,samples,scans,bounds=[],[],[],[]
ui={'tile':display}
for k,d in views.items():
    points=np.array(d['ridge']['points'])
    envelope(k,points)
    # Use the first gap in the earlier, fixed list. Lower means every
    # later selected point, including groups separated by shorter gaps.
    split=1+np.flatnonzero(np.diff(points[:,1])>1)[0]
    top,bottom=points[:split],points[split:]
    for name,train,test in [('down',top,bottom),('up',bottom,top)]:
        first,last=test[0,1],test[-1,1]
        evaluate(k,name,train,test,first,last)
        evaluate(k,'quadratic_'+name,train,test,first,last,True)
        if len(train)>2:
            for i,(_,y) in enumerate(train):
                evaluate(k,'without_'+str(y),np.delete(train,i,0),test,first,last)
save('fits','image fit trained selected slope intercept mean_abs_px max_abs_px within_one_px start end red_peaks green_peaks blue_peaks all_three',fits)
save('pixels','image fit part row predicted_x column left_r left_g left_b centre_r centre_g centre_b right_r right_g right_b',samples)
save('controls','image fit channel distance span peaks weakest row_windows row_as_many total_windows total_as_many total_at_least_weakest',scans)
save('bounds','image row min_x max_x',bounds)


def project(h,points):
    z=np.asarray(points)@h[:,:2].T+h[:,2]
    return z[...,:2]/z[...,2:]


def features(k):
    grey=cv.imread(str(base/(k+'.jpg')),0)
    kp,d=cv.SIFT_create(contrastThreshold=.018).detectAndCompute(grey,None)
    return np.float32([p.pt for p in kp]),np.sqrt(d/d.sum(axis=1,keepdims=True))


def match(a,b):
    p,d=keys[a]
    q,e=keys[b]
    distinct=set()
    pairs=[]
    for m,n in sorted(cv.BFMatcher().knnMatch(d,e,k=2),key=lambda v:v[0].distance/(v[1].distance+1e-8)):
        pair=p[m.queryIdx],q[m.trainIdx]
        ids=[(i,*v.round().astype(int)) for i,v in enumerate(pair)]
        if m.distance<.78*n.distance and not distinct.intersection(ids):
            distinct.update(ids)
            pairs.append(np.hstack(pair))
    return np.asarray(pairs)


def mapping(a,b,raw,pad):
    use=np.ones(len(raw),bool)
    for k,v in [(a,raw[:,:2]),(b,raw[:,2:])]:
        x,y,w,h=tiles[k]
        use&=np.any((v<[x-pad,y-pad])|(v>[x+w+pad,y+h+pad]),axis=1)
    pairs=raw[use]
    _,mask=cv.findHomography(pairs[:,:2],pairs[:,2:],cv.USAC_MAGSAC,3,maxIters=20000)
    kept=mask.ravel()>0
    for pair,t in zip(pairs,kept):
        matches.append([a,b,pad,*pair,int(t)])
    z=pairs[kept]
    if len(z)<6:
        models.append([a,b,pad,len(pairs),len(z)]+['']*11)
        return None
    h=cv.findHomography(z[:,:2],z[:,2:],0)[0]
    rms=np.linalg.norm(project(h,z[:,:2])-z[:,2:])/np.sqrt(len(z))
    x,y,w,height=tiles[b]
    nearest=np.min(np.linalg.norm(z[:,2:]-(np.array([x,y])+np.array([w,height])/2),axis=1))
    models.append([a,b,pad,len(pairs),len(z),rms,nearest,*h.ravel()])
    return h


keys={k:features(k) for k in tiles}
pairs={(a,b):match(a,b) for a,b in [('J008','J015'),('J008','J012'),('J008','J007'),
                                    ('J012','J015'),('J007','J015')]}
matches,models,locations=[],[],[]
ui['locations']={}
for pad in (0,10,30):
    H={(a,b):mapping(a,b,v,pad) for (a,b),v in pairs.items()}
    assert H['J008','J015'] is None
    positions=[]
    for via in ['J012','J007']:
        anchored=np.array(views['J008']['alignment']['h'])
        if via=='J012':anchored[:2,2]+=views[via]['middle']
        else:anchored=np.linalg.inv(views[via]['alignment']['h'])@anchored
        for model,first in [('local',anchored),('panel',H['J008',via])]:
            h=H[via,'J015']@first
            ends=project(h,[[574,190.5],[574,194.5]])
            gap=np.linalg.norm(ends[1]-ends[0])
            xy=project(h,[[574,y] for y in range(191,195)])
            positions.append(xy[1].round(4).tolist())
            for row,(x,y) in enumerate(xy,191):
                col,j=round(x),round(y)
                rgb=images['J015'][j,col-1:col+2]
                locations.append([via,model,pad,row,x,y,gap,col,j,*rgb.ravel()])
    ui['locations'][pad]=positions
save('matches','source target pad x y tx ty kept',matches)
save('models','source target pad pairs kept rms closest_to_tile_centre h00 h01 h02 h10 h11 h12 h20 h21 h22',models)
save('locations','via model pad source_row x y four_row_length col row left_r left_g left_b centre_r centre_g centre_b right_r right_g right_b',locations)
Path('src/gap.json').write_text(json.dumps(ui,separators=(',',':'),allow_nan=False)+'\n')
print('114 to 112 at row 192',ui['locations'])
