"""Re-seat Dorm 12 only. Keep the opening beneath the neighbouring connector."""
from pathlib import Path
import json, os, math
import numpy as np
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('dorm12Steps'):raise SystemExit()
key='osm-268824892'
g=next(o for o in w['groups'] if o.get('model')==key)
skirt=next(o for o in w['groups'] if o['n'].startswith('15 '))
old=g['z0']
def owned(f):
 x,y,z=f[1]
 return 265<x<320 and 350<y<372 and abs(z-old)<.001
F=[f for f in skirt['f'] if not owned(f)]
assert len(skirt['f'])-len(F)==142
g['z0']=z=15.3883
w['terrainFit'][key]=-4.18

from hashlib import sha256
M={e['model']:e for e in json.loads((p.parent/'models.json').read_bytes())['models']}
def mesh(g):
 e=M[g['model']];m=e.get('passage') or e['mesh'];raw=(p.parent/'models'/m['file']).read_bytes()
 assert sha256(raw).hexdigest()[:12]==m['hash']
 v=np.frombuffer(raw,'f',count=m['nv']*3).reshape(-1,3)[:,[0,2,1]].astype(float);v[:,1]*=-1;v[:,2]+=w['terrainFit'].get(g['model'],0)
 f=np.frombuffer(raw,'I' if m['big']else 'H',offset=12*len(v),count=m['nt']*3).reshape(-1,3)
 c=np.frombuffer(raw,'B',offset=len(raw)-m['nt'])
 if m['hash']==e['mesh']['hash']:
  mask=~np.isin(np.array(e['palette'])[c],[t for t in e['hide']if t not in (e.get('recolor') or {})])
  f=f[mask]
 return v[f]
def sliceAt(t,z):
 a=t[(t[:,:,2].min(1)<z)&(t[:,:,2].max(1)>z)]
 I,J=np.where((a[:,:,2]<z)!=(np.roll(a[:,:,2],-1,1)<z))
 r=a[I,J];q=a[I,(J+1)%3]-r
 lines=(r[:,:2]+q[:,:2]*((z-r[:,2])/q[:,2])[:,None]).reshape(-1,2,2)
 return lines[np.linalg.norm(lines[:,1]-lines[:,0],axis=1)>.00003]
tri=mesh(g)
assert abs(tri[:,:,2].min()-z)<.001
# The surveyed front court is nearly level. Fill the exposed rear foundation
# under the actual bearing perimeter without spanning the west passage.
sec=sliceAt(tri,z+.0091)
for u,v in sec:
 x,y=np.round(u,6).tolist()
 a,b=np.round(v,6).tolist()
 F.append(['9B9182',[x,y,z],[a,b,z],[a,b,z-1.24],[x,y,z-1.24]])
skirt['f']=F
e=M[key];cx,cy,_,angle=e['placement'][:4]
a=math.radians(angle);co=math.cos(a);si=math.sin(a)
def world(x,y):return [round(cx+x*co-y*si,5),round(cy+x*si+y*co,5)]
c=next(c for c in w['collision'] if c['p']==g['p'])
# Leave the three runs of steps and the side landing walkable.
c['p']=g['p']=[world(x,y)for x,y in [(-24.67,7.61),(24.65,7.61),(24.65,-1.8),(24.39,-1.8),(24.39,-1.435),(20.52,-1.435),(20.52,-6.83),(-24.67,-6.83),(-24.67,7.61)]]
g['door']=world(1.77,-6.83)
g['h']=round(float(tri[:,:,2].max()-z),4)
s=next(s for s in w['signs'] if s[0]=='男十二舍')
s[1:3]=world(1.77,-9.11)
s[5:10]=g['door']+world(1.77,-20.9)+[z]
w['refined'][s[0]]=.334
if s[0] not in w['originalNames']:w['originalNames'].append(s[0])
w['dorm12Steps']=[cx,cy,co,si,z]
tmp=p.with_suffix('.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)
print('Male 12 foundation:',len(sec),'segments, door',g['door'])

