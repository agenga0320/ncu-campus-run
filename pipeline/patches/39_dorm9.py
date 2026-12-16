from pathlib import Path
from shapely.geometry import Polygon,box
from shapely.affinity import rotate
import math,json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('dorm9Steps'):raise SystemExit()
g=next(g for g in w['groups'] if g.get('model')=='osm-202805783')
old=Polygon(g['p'])
def ring(a,b,r,R):
 t=[math.radians(j) for j in range(a,b+1,2)]
 return Polygon([(348.4+d*math.cos(v),274+d*math.sin(v)) for d,T in [(R,t),(r,t[::-1])] for v in T])
q=ring(-90,90,25.35,41.04).union(ring(-22,22,23.14,26)).union(box(370.57,270.56,371.85,277.44))
for s in (-1,1):
 y=274+s*36.66
 q=q.union(box(347.18,y-3.74,353.26,y+3.74)).union(box(344.98,y-3,347.25,y+3))
 for a,r in [(22.35,22.36),(78.35,23.94)]:q=q.union(rotate(box(348.4+r,272.81,375.01,275.19),s*a,origin=(348.4,274)))
def pts(q):return [[round(x,5),round(y,5)]for x,y in q.exterior.coords]
hit=[c for c in w['collision'] if Polygon(c['p']).equals(old)]
assert len(hit)==1
hit[0]['p']=pts(q)
g.update(z0=15.56,h=21.44,door=[370.57,274],p=pts(q))
g=next(g for g in w['groups']if g['n'].startswith('15 地形'))
def remove(f):return any(343<x<394 and 230<y<317 and abs(z-16.6639)<.001 for x,y,z in f[1:])
assert sum(map(remove,g['f']))==402
g['f']=[f for f in g['f']if not remove(f)]
faces=[]
edge=pts(q.union(box(367.8,270.48,372,277.52)))
for u,v in zip(edge,edge[1:]):
 if u!=v:faces.append(['998368',[*u,15.562],[*u,10],[*v,10],[*v,15.562]])
w['groups'].append(dict(n='39 男九舍基座',f=faces,b=[],s=[]))
sign=next(s for s in w['signs'] if s[0]=='男九舍')
sign[1:10]=[370.15,274,-1.5708,6,370.57,274,355.8,274,16.8]
w['refined']['男九舍']=.41
if sign[0] not in w['originalNames']:w['originalNames'].append(sign[0])
w['dorm9Steps']=True
tmp=p.with_suffix('.m9.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
