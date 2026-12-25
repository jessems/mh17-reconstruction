"""Build retrace.html and keep the tile key. Usage: retrace-view.py WORK_FOLDER"""
import sys,json,csv,base64
from pathlib import Path
import numpy as np,cv2 as cv
work=Path(sys.argv[1]);sys.path.insert(0,'scripts');sys.argv=sys.argv[:1]+['none']
import retrace as R
import importlib.util
spec=importlib.util.spec_from_file_location('rr','scripts/rim-relief.py');rr=importlib.util.module_from_spec(spec);spec.loader.exec_module(rr)
key=json.loads((work/'key.json').read_text());old=R.earlier();rd=rr.data['readers']
rows=lambda p:list(csv.DictReader(open(p)))
agree=rows('evidence/retrace/agreement.csv');sec=rows('evidence/rim-relief/sectors.csv');planes=json.loads(Path('evidence/rim-relief/planes.json').read_text())
with open('evidence/retrace/tiles.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('tile site view x0 y0 scale synthetic'.split());w.writerows([n,k['site'],k['view'],*k['origin'],round(k['scale'],5),int(k['truth'] is not None)] for n,k in key.items())
D={};say={}
for i,s in enumerate(R.ids):
 D[s]={};up=[r for r in sec if r['site']==s and r['confirmed']=='raised'];dn=[r for r in sec if r['site']==s and r['confirmed']=='sunken']
 say[s]=' and '.join([f'{len(a)} of 8 edge sections measured as {b}' for a,b in [(up,'raised'),(dn,'sunken')] if a])+'.' if up or dn else 'No edge section passed both height tests.'
 flat=[rr.onplane(i,v,rr.pix(r,i)[j]) for r in rr.READERS for j,v in enumerate(rr.views)];centre=np.mean([f.mean(0) for f in flat],0);ref=np.array(planes[s]['plane'])
 for n,k in key.items():
  if k['site']!=s:continue
  v=k['view'];j=rr.views.index(v);tile=cv.imread(str(work/'tiles'/(n+'.png')))[40:-40,40:-40]
  T=lambda p:((np.asarray(p)-k['origin']+.5)*k['scale']-.5)
  img='data:image/jpeg;base64,'+base64.b64encode(cv.imencode('.jpg',cv.resize(tile,(560,560),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,82])[1]).decode()
  p=rr.resample(rr.pix('readerB',i)[j],1.);q=rr.onplane(i,v,p,ref[2]);az=np.degrees(np.arctan2(*(q-centre).T[::-1]))%360;marks=[]
  for r in up+dn:
   a=int(r['sector']);m=(az>=a)&(az<a+45)
   if not m.any():continue
   arc=T(p[m]);c=T(p.mean(0));mid=arc[len(arc)//2];e=(mid-c)/np.linalg.norm(mid-c)
   # Break arcs at the start of the outline list rather than drawing a chord across the opening.
   jump=np.flatnonzero(np.diff(np.flatnonzero(m))>1);arc=np.roll(arc,-(jump[0]+1),0) if len(jump)==1 else arc
   marks.append(dict(h=round(float(r['outline_mm']),1),arc=arc[::2].round().tolist(),at=np.clip(mid+e*62,45,760).round().tolist()))
  D[s][v]=dict(img=img,lines={'earlier':T(old[s,v]).round(1).tolist(),**{r:T(rd[r][s][v]['outline']).round(1).tolist() for r in rd}},marks=marks,
   pairs=[[r['first'],r['second'],round(float(r['overlap']),3),round(float(r['axis_deg']),1)] for r in agree if r['site']==s and r['view']==v])
Path('retrace.html').write_text(Path('src/retrace.html').read_text().replace('/*DATA*/',json.dumps(dict(sites=D,say=say),separators=(',',':'))))
print(Path('retrace.html').stat().st_size)
