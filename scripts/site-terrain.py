"""Georegister the published imagery. Keep source downloads on the data volume."""
import os
from pathlib import Path
from collections import Counter
import base64
import csv
from hashlib import sha256
import json
import re
import subprocess
import sys

import cv2 as cv
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

cv.setNumThreads(1)
cv.setRNGSeed(9)
cache=Path(sys.argv[1] if len(sys.argv)>1 else Path(os.environ.get('MH17_RESEARCH', 'research')) / 'flickr/ground')
cache.mkdir(parents=True,exist_ok=True)
out=Path('evidence/sites')
out.mkdir(exist_ok=True)
article='https://aviationweek.com/defense-space/space/update-digitalglobes-after-images-mh17-crash-site'
img='https://aviationweek.com/sites/default/files/uploads/2014/07/MH17_'
cog='Copernicus_DSM_COG_10_N48_00_E038_00_DEM'
sources=[]


def get(url,name):
    dst=cache/name
    if not dst.is_file():
        subprocess.run(['curl','-fsSL','--retry','2',url,'-o',str(dst)],check=True)
    sources.append([name,url,sha256(dst.read_bytes()).hexdigest()])
    return dst


def save(name,header,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def similarity(a,b):
    x,y=a.T
    basis=np.column_stack([np.r_[x,y],np.r_[-y,x],np.repeat(np.eye(2),len(x),axis=0)])
    u,v,h,k=np.linalg.lstsq(basis,b.T.ravel(),rcond=None)[0]
    return np.array([[u,-v,h],[v,u,k]])


def transform(M,a):
    return np.array(a)@M[:,:2].T+M[:,2]


def coordinates(M,p):
    # 1000 x 1000 image centres -> cropped XYZ mosaic -> Web Mercator tile edges.
    x,y=np.moveaxis((transform(M,p)+[39799*256+180.5,22742*256+190.5])/2**24,-1,0)
    return np.stack([np.rad2deg(np.arctan(np.sinh(np.pi*(1-2*y)))),x*360-180],axis=-1)


def align(src,dst,name):
    sift=cv.SIFT_create(contrastThreshold=.012)
    p,d=sift.detectAndCompute(src,None)
    q,e=sift.detectAndCompute(dst,None)
    pairs=[]
    for m,n in sorted(cv.BFMatcher().knnMatch(d,e,k=2),key=lambda t:t[0].distance):
        a,b=np.array(p[m.queryIdx].pt),np.array(q[m.trainIdx].pt)
        if m.distance>.76*n.distance or any(np.linalg.norm(a-t[:2])<4 or np.linalg.norm(b-t[2:])<4 for t in pairs):continue
        pairs.append(np.r_[a,b])
    z=np.array(pairs)
    M,mask=cv.estimateAffinePartial2D(z[:,:2].copy(),z[:,2:].copy(),ransacReprojThreshold=3,maxIters=3000)
    err=np.linalg.norm(transform(M,z[:,:2])-z[:,2:],axis=1)
    save(name+'-matches','qx qy x y kept error',[list(a)+[m,g] for a,m,g in zip(z,mask.ravel(),err)])
    print(name,len(z),sum(mask.ravel()),M.tolist(),np.median(err[mask.ravel()==1]))
    return M


def main():
    f=get(article,'aw.html')
    pre=base64.b64decode(re.findall('src="data:&lt;;base64,([^"]+)',f.read_text())[0])
    before=cv.imdecode(np.frombuffer(pre,np.uint8),cv.IMREAD_GRAYSCALE)
    sources.append(['2012 image 1',article,sha256(pre).hexdigest()])
    q=get(img+'QB_20JUL2014_a.jpg','QB_20JUL2014_a.jpg')
    wv=get(img+'WV1_20JUL2014_a.jpg','WV1_20JUL2014_a.jpg')
    day=get(img+'WV2_21JUL2014_a.jpg','d2a.jpg')
    dem=get(f'https://copernicus-dem-30m.s3.amazonaws.com/{cog}/{cog}.tif','dem.tif')
    assert sha256(q.read_bytes()).hexdigest()=='1c1e24cd8af751a22f3821324a8135999d7599199ef4fa680684ac4ed3b15de4'
    assert sha256(dem.read_bytes()).hexdigest()=='33aa2bc753f72622643db0b199a64b55ccb56cf193f72a855514d6b4d7a73c24'
    # Preserve provenance for the reference used to digitise the controls.
    # The dated satellite images are the only imagery in the terrain viewer.
    for y in range(22742,22747):
        for x in range(39799,39804):
            key=f'16/{y}/{x}'
            get('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/'+key,key.replace('/','-')+'.jpg')
    save('source-hashes','file url sha256',sources)
    small=cv.resize(cv.imread(str(q)),(600,600),interpolation=cv.INTER_AREA)
    # Apply the same greyscale conversion as imread on a PNG export.
    mono=cv.imdecode(cv.imencode('.png',small)[1],cv.IMREAD_GRAYSCALE)
    later=cv.imread(str(day))
    assert before.shape==later.shape[:2]==(600,600)
    mpre=align(mono,before,'oct12')
    mpost=align(mono,cv.imread(str(day),cv.IMREAD_GRAYSCALE),'jul21')
    twin=cv.imread(str(wv),cv.IMREAD_GRAYSCALE)
    mwv=align(mono,twin,'wv1')
    for arr,m,name in [(twin,mwv,'wv1'),(before,mpre,'oct12'),(later,mpost,'jul21')]:
        shifted=cv.warpAffine(arr,m,(600,600),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP)
        cv.imwrite(str(out/(name+'.webp')),shifted,[cv.IMWRITE_WEBP_QUALITY,64 if name=='wv1' else 77])
    for w,quality in [(920,67),(2200,90)]:
        Image.open(q).resize((w,w),Image.Resampling.LANCZOS).save(out/f'jul20-{w}.webp',quality=quality)
    controls=list(csv.DictReader((out/'controls.csv').open()))
    a=np.array([[float(r[i]) for i in ['x_qb','y_qb','x_ref','y_ref']] for r in controls])
    fit=np.array([r['use']=='fit' for r in controls])
    keep=fit.copy()
    def compute(sel):
        m=similarity(a[sel,:2],a[sel,2:])
        return m,np.linalg.norm(transform(m,a[:,:2])-a[:,2:],axis=1)
    first,e0=compute(fit)
    # Exclusion decided after seeing the first residuals. Preserve both fits.
    rejected=np.argmax(np.where(fit,e0,-1))
    assert controls[rejected]['label']=='West field edge'
    keep[rejected]=False
    M,e=compute(keep)
    unit=np.cos(np.radians(coordinates(M,[499.5,499.5])[0]))*2*np.pi*6378137/2**24
    pitch=unit*np.linalg.norm(M[0,:2])
    save('checks','label use first_m retained_m',[[r['label'],'excluded' if i==rejected else r['use'],round(u*unit,3),round(v*unit,3)] for i,(r,u,v) in enumerate(zip(controls,e0,e))])
    print('pixel metres',pitch,'holdouts m',np.round(e[~fit]*unit,2),'west m',e[rejected]*unit)
    tile=Image.open(dem)
    assert tile.size==(3600,3600) and tile.tag_v2[33922][3:5]==(38.,49.) and tile.tag_v2[34735][11]==2
    # Pixel is a point. Grid vertices are at image edges in normalized coordinates.
    n=64
    y,x=np.mgrid[0:n+1,0:n+1]/n*1000-.5
    loc=coordinates(M,np.stack((x,y),axis=-1))
    elev=map_coordinates(np.asarray(tile),[(49-loc[:,:,0])*3600,(loc[:,:,1]-38)*3600],order=1)
    print('surface range',elev.min(),elev.max())
    save('surface','i j lat lon elevation_m',[[i,j,*loc[j,i].round(8),float(elev[j,i])] for j in range(n+1) for i in range(n+1)])
    # A separate window around the most frequent GPS tag. Whole arcsecond tags
    # share the spacing of the DEM here. They do not locate photographed objects.
    readings=Counter((float(r['lat']),float(r['lon'])) for r in csv.DictReader((out/'locations.csv').open()) if r['lat'])
    (lat,lon),_=readings.most_common(1)[0]
    metres=np.pi/180*6378137
    ux=metres*np.cos(np.deg2rad(lat))
    gy=lat-(y-499.5)*pitch/metres
    gx=lon+(x-499.5)*pitch/ux
    height=map_coordinates(np.asarray(tile),[(49-gy)*3600,(gx-38)*3600],order=1)
    save('november','i j lat lon elevation_m',[[i,j,round(gy[j,i],8),round(gx[j,i],8),float(height[j,i])] for j in range(n+1) for i in range(n+1)])
    print('November range',height.min(),height.max())
    gps=[[(b-lon)*ux/pitch/1000+.5,(lat-a)*metres/pitch/1000+.5,count] for (a,b),count in readings.most_common()]
    # x and y below are image fractions for navigation only.
    targets=[[.607,.184],[.542,.635],[.145,.705]]
    print('centres',coordinates(M,np.array(targets)*1000-.5))
    settings=dict(gps=gps,side=round(pitch*1000,3),n=n,matrix=M.tolist(),pre=mpre.tolist(),twin=mwv.tolist(),later=mpost.tolist(),
                  north=np.arctan2(M[0,1],M[0,0]),targets=targets)
    (out/'ground.json').write_text(json.dumps(settings,indent=2)+'\n')


if __name__=='__main__':
    main()
