"""Image tests for the bright details at P06. Run from the project root."""
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import label


def data(name):
    return json.loads(Path('src',name+'.json').read_text())


def save(name, fields, rows):
    with Path('streak-'+name+'.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(fields.split())
        for row in rows:
            out.writerow([round(float(x),8) if isinstance(x,(float,np.floating)) else x for x in row])


def warm(rgb, box, threshold, colour):
    x,y,x1,y1=box
    r,g,b=rgb[y:y1,x:x1].transpose(2,0,1)
    mask=(r>=g)&(g>=b)&(r-b>=colour)&(g>=threshold)
    lab,n=label(mask,np.ones((3,3)))
    if n==0:return np.empty((0,2),int)
    chosen=1+np.argmax(np.bincount(lab.ravel())[1:])
    hits=np.where(lab==chosen,g,-1)
    ys=np.flatnonzero((lab==chosen).any(axis=1))
    return np.column_stack([x+hits[ys].argmax(axis=1),y+ys])


def prominence(row,x):
    if not row[x-1]<=row[x]>row[x+1]:return 0
    return row[x]-max(row[x-2:x].min(),row[x+1:x+3].min())


def ridge(g,box,minimum):
    x0,y0,x1,y1=box
    points=[]
    for y in range(y0,y1):
        value,x=max((prominence(g[y],i),i) for i in range(x0,x1))
        if value>=minimum:points.append([x,y])
    return np.array(points,int).reshape(-1,2)


def neighbours(g,points,radius,minimum):
    # Search both sides of the warm peak. No hand-picked second window here.
    found=[]
    for j in range(1,len(points)-1):
        block=points[j-1:j+2]
        for x in range(block[:,0].max()-radius,block[:,0].min()+radius+1):
            if np.min(abs(block[:,0]-x))<3:continue
            strength=[prominence(g[y],x) for y in block[:,1]]
            if min(strength)>=minimum:
                found.append((sum(strength),points[j,1],x,points[j,0]))
    return sorted(found,reverse=True)


def project(h,p):
    v=np.array(p)@h[:,:2].T+h[:,2]
    return v[...,:2]/v[...,2:]


def comparisons(k,offset=(0,0)):
    # Put the picked middle at zero. Vary local reference directions.
    h=wide[k]
    centre=refs[k][0]+offset
    shift=project(h,centre)
    yield 'panel',np.array([[1,0,-shift[0]],[0,1,-shift[1]],[0,0,1]])@h
    for name,which in [('local',[1,2,3]),('omit_lower',[1,2]),('omit_upper',[1,3]),('omit_right',[2,3])]:
        source=refs[k][which]-centre
        target=refs['J012'][which]-refs['J012'][0]
        a=np.linalg.lstsq(source,target,rcond=None)[0].T
        yield name,np.vstack([np.c_[a,-a@centre],[0,0,1]])


def fit_x(points,origin):
    x,y=(points-origin).T
    slope,intercept=np.linalg.lstsq(np.c_[y,np.ones(len(y))],x,rcond=None)[0]
    return float(slope),float(intercept)


# A straight 3D line must project to a straight image line in a pinhole camera.
# Test all directions. For a fixed unit normal, the offset can vary within
# +/- radius of the target's projection. Find the smallest worst residual.
theta=np.linspace(0,np.pi,18001)
normal=np.stack([np.cos(theta),np.sin(theta)])
def line_tests(key,kind,setting,points):
    for name,centre in zip(['middle','right'],refs[key][:2]):
        z=(points-centre)@normal
        lo,hi=z.min(0),z.max(0)
        baseline=np.min((hi-lo)/2)
        for r in [0,1,2,4,6,8]:
            slack=np.maximum.reduce([(hi-lo)/2, hi-r, -lo-r])
            idx=np.argmin(slack)
            tests.append([key,kind,setting,name,r,len(points),baseline,slack[idx],idx*.01])
            if setting=='main' and name=='middle' and r==2:
                results[key][kind]['slack']=float(slack[idx])


def gap_tests():
    # A brightness trace may stop at a gap. Repeat the constrained fit on
    # each unbroken section with at least two samples, including short ones.
    rows=[]
    for key,view in results.items():
        p=np.array(view['ridge']['points'])
        centre=np.array(view['middle'])
        pieces=np.split(p,np.where(np.diff(p[:,1])>1)[0]+1)
        view['gaps']=[]
        for i,pts in enumerate([p,*pieces]):
            if len(pts)<2:continue
            z=(pts-centre)@normal
            lo,hi=z.min(0),z.max(0)
            b=np.clip((lo+hi)/2,-2,2)
            errors=np.maximum(b-lo,hi-b)
            j=int(np.argmin(errors))
            n=normal[:,j]
            rows.append([key,'all' if i==0 else 'run',len(pts),pts[0,1],pts[-1,1],*n,b[j],errors[j]])
            if key=='J008' and i in (0,1):
                view['gaps'].append(dict(count=len(pts),normal=n.tolist(),offset=b[j],error=errors[j]))
    save('runs','image selection samples first_y last_y nx ny offset_from_middle required_px',rows)


boxes=data('streak-readings')
grids=data('path-readings')['grids']
controls=data('row-readings')
grids['J008']=controls['J008']
refs={key:np.array([*grids[key]['marks'][1:],controls['upper'].get(key,controls['J008']['upper']),
                    grids[key]['rows'][0][1]]) for key in boxes}
fits=data('paths')['fits']
wide={'J012':np.eye(3),'J007':fits['A-J012-masked']['H']@np.linalg.inv(fits['A-J007-masked']['H']),
      'J008':np.array(fits['J008-J012']['H'])}
src=Path('evidence/paths')
inventory={r['id']:r for r in csv.DictReader((src/'inventory.csv').open())}
results,tests,peaks,search,transfers,lines,profiles={},[],[],[],[],[],[]


def measure(k,b):
    path=src/(k+'.jpg')
    assert sha256(path.read_bytes()).hexdigest()==inventory[k]['sha256']
    im=Image.open(path).convert('RGB')
    assert im.size==(1024,576)
    x,y,w,h=b['tile']
    im.crop((x,y,x+w,y+h)).save(src/(k+'-streak.png'), optimize=True)
    rgb=np.array(im,dtype=int)
    g=rgb[:,:,1]
    middle,right=refs[k][:2]
    view=results[k]=dict(photo=b['photo'],tile=b['tile'],context=b['context'],middle=middle.tolist(),right=right.tolist())
    traces={}
    for t in [90,110,130,150]:
        for colour in [8,12,15]:
            p=warm(rgb,b['warm'],t,colour)
            main=t==110 and colour==12
            traces['warm','main' if main else f'g{t}_c{colour}']=p
            for distance in [8,10,12,16,20]:
                for minimum in [20,30,40]:
                    alternatives=neighbours(g,p,distance,minimum)
                    if alternatives:
                        strength,row,other,peak=alternatives[0]
                        result=[strength,row,other,peak,peak-other]
                        if main and distance==12 and minimum==30:
                            view.update(row=int(row),pair=[int(peak),int(other)])
                    else:result=['']*5
                    search.append([k,t,colour,len(p),distance,minimum,len(alternatives),*result])
    for threshold in [15,20,25,30,40]:
        traces['ridge','main' if threshold==30 else f'p{threshold}']=ridge(g,b['ridge'],threshold)
    for (kind,setting),p in traces.items():
        assert len(p)>=2
        slope,dx=fit_x(p,middle)
        at_right=middle[0]+dx+slope*(right[1]-middle[1])-right[0]
        residual=p[:,0]-(middle[0]+dx+slope*(p[:,1]-middle[1]))
        lines.append([k,kind,setting,len(p),slope,dx,at_right,abs(residual).max()])
        for xx,yy in p:peaks.append([k,kind,setting,xx,yy,*rgb[yy,xx]])
        if setting=='main':
            view[kind]=dict(points=p.tolist(),slope=slope,dx=dx)
        line_tests(k,kind,setting,p)
    if 'row' not in view:
        view['row']=int(np.median(traces['warm','main'][:,1]))
    for j in range(view['row']-1,view['row']+2):
        for i in range(x,x+w):profiles.append([k,i,j,*rgb[j,i]])
    view['profile']=g[view['row']-1:view['row']+2,x:x+w].tolist()
    if 'pair' in view:
        a,c=view['pair']
        for model,matrix in comparisons(k):
            u,v=project(matrix,[[a,view['row']],[c,view['row']]])
            transfers.append([k,model,*u,*v,*(u-v)])


def height_test():
    # Compare at the SAME height after alignment. Only interpolate between
    # consecutive observed rows. Do not bridge a gap or extend any trace.
    from itertools import product
    runs={}
    for k in ['J007','J008']:
        r=results[k]
        for kind in ['warm','ridge']:
            pts=np.array(r[kind]['points'])
            pieces=np.split(pts,np.flatnonzero(np.diff(pts[:,1])>1)+1)
            runs[k,kind]=next(v for v in pieces if r['row'] in v[:,1])
    series=[]
    for dx,dy,ex,ey in product([-1,0,1],repeat=4):
        for (model,a),(other,b) in zip(comparisons('J007',(dx,dy)),comparisons('J008',(ex,ey))):
            assert model==other
            curves=[project(h,runs[key,kind]) for key,h in [('J007',a),('J008',b)]
                    for kind in ['warm','ridge']]
            assert all((np.diff(q[:,1])>0).all() for q in curves)
            top=max(q[0,1] for q in curves)
            bottom=min(q[-1,1] for q in curves)
            row=[model,dx,dy,ex,ey,top,bottom]
            if top>bottom:
                series.append(row+['']*11)
                continue
            # Endpoints and all breakpoints give the extrema for differences
            # between the linearly interpolated curves within this interval.
            mid=(top+bottom)/2
            levels=np.unique([top,bottom,mid]+[y for q in curves for y in q[:,1] if top<y<bottom])
            x=np.array([np.interp(levels,q[:,1],q[:,0]) for q in curves])
            diff=x[2:]-x[:2]
            i=np.searchsorted(levels,mid)
            series.append(row+[mid,*x[:,i],*diff[:,i],*diff.min(1),*diff.max(1)])
            if not any((dx,dy,ex,ey)) and model=='local':
                for k,h,j in [('J007',a,0),('J008',b,2)]:
                    results[k]['alignment']=dict(h=h.tolist(),y=mid,x=x[j:j+2,i].tolist(),
                        anchors=refs[k].tolist(),delta=diff[:,i].tolist())
    save('height','model dx111 dy111 dx114 dy114 top bottom level warm111 other111 warm114 other114 warm_shift other_shift min_warm min_other max_warm max_other',series)


if __name__=='__main__':
    for name,box in boxes.items():measure(name,box)
    gap_tests()
    height_test()
    save('peaks','image trace setting x y red green blue',peaks)
    save('search','image min_green min_red_minus_blue warm_rows radius min_prominence candidates strength y other_x warm_x difference_x',search)
    save('lines','image trace setting samples slope horizontal_miss_middle_px horizontal_miss_right_px max_horizontal_residual_px',lines)
    save('slack','image trace setting target target_radius samples without_target_px required_px normal_deg',tests)
    save('profiles','image x y red green blue',profiles)
    save('alignment','image model warm_x warm_y other_x other_y delta_x delta_y',transfers)
    Path('src/streak.json').write_text(json.dumps(results,separators=(',',':'),allow_nan=False)+'\n')
    for k,r in results.items():
        print(k,r.get('pair'),[(key,round(r[key]['slack'],3)) for key in ['warm','ridge']])
