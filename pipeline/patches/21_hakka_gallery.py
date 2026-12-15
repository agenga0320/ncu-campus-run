"""湖側迴廊。修復舊副翼與柱列碰撞、牆腳高差，並銜接步道。"""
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
def rotate(P):return [round(x+P[1]-y,6),round(y-P[0]+x,6)]
if w.get('hakkaDeck'):raise SystemExit(0)
# 19_hakka_rotate rotated only the main footprint, leaving the east pavilion and six small obstacles behind.
hits=[]
for c in w['collision']:
 q=Polygon([local(k)for k in c['p']])
 if box(8,-29,47,49).contains(q) and (q.area>500 or 2.5<q.area<6):hits.append(c)
assert len(hits)==7,len(hits)
for c in hits:
 c['p']=[rotate(pt) for pt in c['p']]
 c['holes']=[[rotate(pt)for pt in h]for h in c['holes']]
columns=json.loads((root.parent/'taiwan-buildings-3d/ncu-refined/ncu-hakka-college/info.json').read_bytes())['gallery_columns_mm']
for i,j in columns:
 w['collision'].append(dict(p=[xy(i+dx,j+dy)for dx,dy in [(-.94,-.94),(.94,-.94),(.94,.94),(-.94,.94),(-.94,-.94)]],holes=[]))
terrain=next(q for q in w['groups']if q['n'].startswith('15 地形接合'))
old=[f for f in terrain['f']if any(abs(pt[2]-z)<.001 and abs(pt[0]-x)<33 and abs(pt[1]-y)<33 for pt in f[1:])]
assert len(old)==52,len(old)
terrain['f']=[f for f in terrain['f'] if f not in old]
faces=[]
for f in old:
 pts=[rotate(f[1]),rotate(f[2])]
 faces.append([f[0],pts[0]+[z],pts[1]+[z],pts[1]+[z-1.1],pts[0]+[z-1.1]])
for a0,b0 in [((49.2,-32.6),(49.2,19.5)),((61.6,19.5),(61.6,-32.6)),((61.6,-32.6),(49.2,-32.6)),((47,-31.2),(49.2,-31.2)),((49.2,-18.8),(47,-18.8))]:
 p1,p2=xy(*a0),xy(*b0)
 faces.append(['918F84',p1+[z+.006],p2+[z+.006],p2+[z-1],p1+[z-1]])
steps=[]
for j in range(3):
 # Each tread runs along the lake and returns at the south entry.
 rise=z+.074-.17*(j+1)
 for i,k,dx,dy in [(61.6+(j+.5)*.88,-6.55-(j+1)*.44,.88,52.1+(j+1)*.88),(55.4+j*.44,-32.6-(j+.5)*.88,12.4+j*.88,.88)]:
  steps.append(['A29A8E',*xy(i,k),rise-.37,dx*s,dy*s,.74,a])
w['groups'].append(dict(n='21 客家學院湖側迴廊基座',b=steps,f=faces,s=[]))
w['hakkaDeck']=[x,y,z+.074,u/s,v/s]
sign=next(q for q in w['signs']if q[0]=='客家學院')
sign[5:9]=xy(55,-6)+xy(87,-37)
w['refined'][sign[0]]=.205
tmp=p.with_suffix('.hakka.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)
