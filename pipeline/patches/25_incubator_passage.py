"""單二舍北翼下方有東西向道路，依地圖 covered way 1324331899 留通道。"""
from pathlib import Path
from shapely.geometry import Polygon,box
import json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if any(g['n'].startswith('25 單二舍')for g in w['groups']):raise SystemExit(0)
building=next(g for g in w['groups']if g.get('model')=='osm-269122546')
q=Polygon(building['p'])
hit=[c for c in w['collision'] if Polygon(c['p']).equals(q)]
assert len(hit)==1
w['collision'].remove(hit[0])
def poly(q):
 return dict(p=[list(t) for t in q.exterior.coords],holes=[])
# collision at ground level only, retain the whole outline for the upper floors
pieces=q.difference(box(-131.6,-151.28,-116.4,-145.68))
for piece in pieces.geoms:w['collision'].append(poly(piece))
faces=[]
def foot(x,X,y,Y,z=22.552):
 pts=list(box(x,y,X,Y).exterior.coords)
 for a,b in zip(pts,pts[1:]):faces.append(['827E76',[*a,z],[*b,z],[*b,21.24],[*a,21.24]])
for y in [-151.28,-145.68]:
 foot(-129.735,-118.385,y-.07,y+.07)
 for x in [-129.37,-124.08,-118.8]:
  w['collision'].append(poly(box(x-.23,y-.195,x+.23,y+.195)))
  foot(x-.23,x+.23,y-.195,y+.195)
g=next(g for g in w['groups']if g['n'].startswith('15 地形'))
def old(f):
 return -132<f[1][0]<-117 and min(a[1]for a in f[1:])<-145.9 and max(a[1]for a in f[1:])>-151.38
assert sum(map(old,g['f']))==16
g['f']=[f for f in g['f']if not old(f)]
foot(-129.86,-118.4,-145.66,-144.86)
foot(-129.86,-118.4,-152.36,-151.3)
w['groups'].append(dict(n='25 單二舍穿堂牆腳',b=[],s=[],f=faces))
w['signs'].append(['創新育成中心與單二舍穿堂',-130,-148.48,1.57,5,-124,-148.48,-144,-148.22,21.78])
w['originalNames'].append(w['signs'][-1][0])
w['refined'][w['signs'][-1][0]]=.076
tmp=p.with_suffix('.inc.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
