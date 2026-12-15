"""調整客家學院轉角小屋，讓湖側走廊直通北牆。"""
from pathlib import Path
import json,math,os
from shapely.geometry import Polygon,box
root=Path(__file__).resolve().parents[2]
p=root/'data/walk114.json'
w=json.loads(p.read_bytes())
key='hakka-college'
e=next(q for q in json.loads((root/'data/models.json').read_bytes())['models'] if q['model']==key)
x,y,z,a,s,base=e['placement'];assert a==7
a=math.radians(a);u,v=math.cos(a),math.sin(a)
def xy(i,j):
 return [round(x+s*(i*u-j*v),6),round(y+s*(i*v+j*u),6)]
def local(P):
 i,j=P[0]-x,P[1]-y
 return ((i*u+j*v)/s,(j*u-i*v)/s)

if w.get('hakkaCorner'):raise SystemExit(0)
def move(i,j):
 return i+20.4, j if j<=-28.5 else -28.5+.4*(j+28.5)
hits=[]
for c in w['collision']:
 q=Polygon([local(pt) for pt in c['p']])
 if box(22,-46,48,-9).contains(q) and q.area>500:
  c['p']=[xy(*move(*local(pt)))for pt in c['p']]
  c['holes']=[[xy(*move(*local(pt)))for pt in ring]for ring in c['holes']]
  hits.append(c)
 elif box(49,-32,62,19.3).contains(q) and 3<q.area<4:hits.append(c)
assert len(hits) in (11,13),len(hits)
w['collision']=[c for c in w['collision']if c not in hits or Polygon(c['p']).area>30]
g=next(g for g in w['groups']if g['n'].startswith('21 客家'))
faces=g['f'][:52]
for f in faces:
 for pt in f[1:]:
  i,j=local(pt)
  if 19<i<51 and j<0:pt[:2]=xy(*move(i,j))
def side(i,j,I,J,h):
 a=xy(i,j);b=xy(I,J)
 faces.append(['918F84',a+[h],b+[h],b+[z-1.1],a+[z-1.1]])
def block(i,j,r,b):
 pts=[(i-r,j-b),(i+r,j-b),(i+r,j+b),(i-r,j+b),(i-r,j-b)]
 w['collision'].append(dict(p=[xy(*pt)for pt in pts],holes=[]))
 return pts
for i in [50.66,60.14]:
 for j in [-19.2,-10.4,-1.6,7.3,18.16]:block(i,j,.94,.94)
for i in [23.5,35.5]:
 pts=block(i,-38,.94,.94)
 for a0,b0 in zip(pts,pts[1:]):side(*a0,*b0,z)
block(55.4,-20.55,3.38,.38)
side(49.2,-20.9,49.2,19.5,z+.006)
side(61.6,19.5,61.6,-20.9,z+.006)
steps=[]
for j in range(3):
 steps.append(['A29A8E',*xy(61.6+(j+.5)*.88,-.7),z+.074-.17*(j+1)-.37,.88*s,40.4*s,.74,a])
g.update(b=steps,f=faces)
w['hakkaCorner']=True
sign=next(q for q in w['signs']if q[0]=='客家學院')
sign[5:9]=xy(55,-9)+xy(97,-16)
w['refined'][sign[0]]=.195
tmp=p.with_suffix('.hc.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
