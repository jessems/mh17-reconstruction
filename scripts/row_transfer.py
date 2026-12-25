"""Check P06 by transferring nine lower sites before looking at the upper marks.
Run at the project root. Only measured image coordinates and working copies enter.
"""
import csv
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.stats import rankdata
from photographs import mapping, IMAGES


def data(name):
    return json.loads(Path('src', name+'.json').read_text())


def save(name, fields, rows):
    with Path('row-'+name+'.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(fields.split())
        for row in rows:
            writer.writerow([round(float(v), 8) if isinstance(v,(float,np.floating)) else v for v in row])


def transform(h, xy):
    p = np.asarray(xy, float)
    a = p @ h[:, :2].T + h[:, 2]
    return a[..., :2] / a[..., 2:]


def table(view):
    return np.array([[i,j,*pt] for j,row in enumerate(view['rows'],1)
                     for i,pt in enumerate(row) if pt is not None],float)


def norm(p):
    return np.linalg.norm(p, axis=-1)


def rms(d):
    return np.sqrt(np.mean(d*d))


def image(name):
    path, digest = (Path('evidence/010.jpg'), IMAGES[0][1]) if name == 'A' else (
        Path('evidence/paths',name+'.jpg'), inventory[name]['sha256'])
    assert sha256(path.read_bytes()).hexdigest()==digest
    return np.array(Image.open(path).convert('L'),float)


inventory = {r['id']:r for r in csv.DictReader(open('evidence/paths/inventory.csv'))}
picks = data('row-readings')
views = data('path-readings')['grids']
views['J008'] = picks['J008']
fits = data('paths')['fits']
back = data('reverse')
sites = table(views['J012'])
grid = mapping(sites[:,:2], sites[:,2:])[0]
to_a = np.linalg.inv(fits['A-J012-masked']['H'])
rear = np.array(back['repeat']['fit'])
maps = {'J012':np.eye(3), 'A':to_a, 'J007':fits['A-J007-masked']['H']@to_a,
        'J008':np.linalg.inv(fits['J008-J012']['H']), 'J058':np.array(back['J058']['fit']),
        'J075':np.array(back['J075']['fit'])}
routes = {k:(k,h) for k,h in maps.items()}
routes.update(via120=('J075',rear@maps['J058']),via121=('J058',np.linalg.inv(rear)@maps['J075']))
# Reuse the original sites in J012. The upper round feature is a separate check.
labels = ['left','middle','right','upper']
probe = np.array(views['J012']['marks']+[picks['upper']['J012']])
lattice_probe = transform(np.linalg.inv(grid),probe)
offsets = np.mgrid[-5:6,-5:6].reshape(2,-1).T/10
zero = 60
assert not offsets[zero].any()
modes = ['contrast','spread','rings','step']
summary, site_rows, phase_rows, folds, checks, exclusion, agreement = [],[],[],[],[],[],[]
output = {'views':{},'back':{},'source':{'points':sites[:,2:].tolist(),'marks':probe.tolist()}}
images = {name:image(name) for name in maps}


def score(raw, h, radius):
    # Use the same visible sites for all displacements and radii.
    corners = np.array([[-1,-1],[1,1],[-1,1],[1,-1]])*.75
    bounds = transform(h,sites[:,None,:2]+corners)
    positions = sites[np.all((bounds>=1)&(bounds<np.array(raw.shape[::-1])-2),axis=(1,2)), :2]
    t = np.arange(16)*np.pi/8
    rays = np.stack([np.cos(t),np.sin(t)],-1)[:,None,:]*np.linspace(0,radius,6)[None,:,None]
    test = positions[:,None]+offsets
    xy = transform(h, test[:,:,None,None]+rays)
    assert (xy>=0).all() and (xy<np.array(raw.shape[::-1])-1).all()
    vals = map_coordinates(raw,np.moveaxis(xy[...,::-1],-1,0),order=1)
    scores = [np.median(np.ptp(vals,axis=-1),axis=-1), np.std(vals,axis=(-1,-2)),
              np.ptp(vals.mean(-2),axis=-1), np.median(np.abs(np.diff(vals,axis=-1)).max(-1),axis=-1)]
    return positions, np.array(scores)


def record(name,method,pred):
    v=views[name]
    targets=v['marks']+[v['upper'] if name=='J008' else picks['upper'][name]]
    errors=[]
    for label,q,target in zip(labels,pred,targets):
        if target is None:
            checks.append([name,method,label,*q,'','',''])
            errors.append(None)
        else:
            errors.append(norm(q-target))
            checks.append([name,method,label,*q,*target,errors[-1]])
    return {'xy':pred.tolist(),'errors':errors}


def try_rows(name):
    dest = table(views[name])
    src = np.array([sites[np.all(sites[:,:2]==p[:2],axis=1),2:][0] for p in dest])
    x,y=src,dest[:,2:]
    raw,aff = mapping(x,y)
    for method,h in [('rows',raw),('affine',aff)]:
        fit = record(name,method,transform(h,probe))
        if method=='rows':
            fit.update(targets=y.tolist(),rms=rms(norm(transform(h,x)-y)))
            output['views'][name]['rows']=fit
    # Remove whole rows, including both columns wherever available.
    for j in np.unique(dest[:,1]):
        drop=dest[:,1]==j
        if sum(~drop)<5:continue
        h=mapping(x[~drop],y[~drop])[0]
        pred=transform(h,probe)
        record(name,'drop_'+str(int(j)),pred)
        for item,est in zip(dest[drop],transform(h,x[drop])):
            exclusion.append([name,int(j),int(item[0]),*item[2:],*est,norm(est-item[2:]),*pred[1],norm(pred[1]-transform(raw,probe)[1])])


def search(route,name,h,radius):
    pos,scores=score(images[name],h@grid,radius)
    for mode,values in zip(modes,scores):
        ranks=(rankdata(values,axis=1)-1)/120
        mean=ranks.mean(axis=0)
        best=int(np.argmax(mean))
        selected=offsets[best]
        moved=transform(h@grid,lattice_probe+selected)
        oos=[]
        for j in np.unique(pos[:,1]):
            held=pos[:,1]==j
            choice=int(np.argmax(ranks[~held].mean(axis=0)))
            oos.extend(ranks[held,choice])
            folds.append([route,radius,mode,int(j),*offsets[choice],sum(held),ranks[held,choice].mean(),ranks[held,zero].mean()])
        place=1+int((mean>mean[zero]).sum())
        summary.append([route,name,radius,mode,len(pos),place,mean[zero],*selected,mean[best],np.mean(oos),*moved[1]])
        if mode!='contrast':continue
        for off,avg in zip(offsets,mean):
            phase_rows.append([route,radius,*off,avg])
        if radius!=.2:continue
        for p,raw,v in zip(pos,values,ranks):
            site_rows.append([route,int(p[0]),int(p[1]),*transform(h@grid,p),raw[zero],v[zero],
                              *transform(h@grid,p+selected),raw[best],v[best]])
        if route in ['A','J007','J008']:
            output['views'][route]['shift']=record(name,'contrast',moved)
        if route in ['J058','J075']:
            output['back'][name]=dict(direct=transform(h,probe).tolist(),shift=moved.tolist(),
                rank=place,spacing=selected.tolist(),plain=transform(h@grid,pos).tolist(),
                moved=transform(h@grid,pos+selected).tolist())
    return [(transform(h@grid,lattice_probe+offsets[np.argmax(rankdata(v,axis=1).mean(0))])) for v in scores]


def mask_sensitivity():
    # Trim retained matches. Existing descriptor support and the original inlier
    # selection can still depend on the neighbourhood of the excluded points.
    pairs=np.array([[float(r[k]) for k in ['x','y','target_x','target_y']] for r in
        csv.DictReader(open('path-matches.csv')) if r['fit']=='J008-J012' and r['retained']=='1'])
    for a,b in [((30,25),(50,57)),((40,35),(65,78)),((50,45),(75,88))]:
        take=np.all([np.any(np.abs(pairs[:,:2]-[581,205])>b,axis=1),
                     np.any(np.abs(pairs[:,2:]-[440,365])>a,axis=1)],axis=0)
        u,v=pairs[take,:2],pairs[take,2:]
        for kind,h in [('inverse',np.linalg.inv(mapping(u,v)[0])),('forward',mapping(v,u)[0])]:
            record('J008',f'{kind}_{a[0]}_{len(u)}',transform(h,probe))


if __name__=='__main__':
    for name in ['A','J007','J008']:
        output['views'][name]={'pick':views[name]['marks'][1],'base':record(name,'texture',transform(maps[name],probe))}
        try_rows(name)
    mask_sensitivity()
    for radius in [.15,.2,.25]:
        results = {k:search(k,n,h,radius) for k,(n,h) in routes.items()}
        for mode,p,q in zip(modes,results['J058'],results['J075']):
            transferred=transform(rear,p)
            delta=norm(transferred-q)
            agreement.append([radius,mode,*p[1],*transferred[1],*q[1],delta[1]])
            if mode=='contrast' and radius==.2:
                output.update(baseMiss=back['repeat']['errors'][1],shiftMiss=delta[1])
            if mode=='rings' and radius==.2:
                output['ringMiss']=delta[1]
                for key,pts in [('J058',p),('J075',q)]:
                    output['back'][key]['rings']=pts[1].tolist()
    save('search','route image radius method sites original_rank original_score dx dy best_score withheld_score middle_x middle_y',summary)
    save('offsets','route radius dx dy contrast_rank_mean',phase_rows)
    save('sites','route column row x y contrast rank shifted_x shifted_y shifted_contrast shifted_rank',site_rows)
    save('withheld','route radius method row dx dy count withheld_rank original_rank',folds)
    save('checks','image method mark x y observed_x observed_y miss_px',checks)
    save('omissions','image row column observed_x observed_y x y miss_px middle_x middle_y centre_shift_px',exclusion)
    save('rear','radius method in120_x in120_y via120_x via120_y in121_x in121_y difference_px',agreement)
    Path('src/row-test.json').write_text(json.dumps(output,separators=(',',':'),allow_nan=False)+'\n')
    for name,r in output['views'].items():
        print(name, {k:round(v['errors'][1],2) for k,v in r.items() if k!='pick'})
    print('Rear pair before / after shifting',output['baseMiss'],output['shiftMiss'])
