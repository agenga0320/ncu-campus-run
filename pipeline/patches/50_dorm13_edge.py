"""Restore the strip of grade clipped by the old diagonal boundary at Dorm 13.
Reuse the actual DEM triangle planes, retaining the original mesh on the inside.
"""
from pathlib import Path
import json,os,math
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('dorm13East'):raise SystemExit()
border=w['boundary'][0]
i=border.index([479.5448,-127.4034])
a,b,c,d=border[i-1:i+3]
def cut(u,v,y):return [u[0]+(v[0]-u[0])*(y-u[1])/(v[1]-u[1]),y]
v=cut(a,b,-107);q=cut(c,d,-191.2)
new=[v,[485.75,-114.0],[485.75,-185.6],[481.9,-189.4],q]
border[i:i+2]=new
assert Polygon(border).is_valid
# The rendered ground continues a few metres beyond the pedestrian limit.
pad=Polygon([v,[490.5,-111.5],[490.5,-187.3],[482,-191],q,c,b])
walk=Polygon([[478.86,-113],[483.39,-113],[483.39,-187.4],[478.86,-187.4]])
groups=next(g for g in w['groups']if g['n'].startswith('46 '))
dm=w['dem']
def height(x,y):
 u=(x-dm['x0'])/8;v=(y-dm['y0'])/8;i=math.floor(u);j=math.floor(v);u-=i;v-=j
 h=lambda a,b:dm['h'][(j+b)*dm['nx']+i+a]
 return h(0,0)*(1-u-v)+h(1,0)*u+h(0,1)*v if u+v<=1 else h(1,1)*(u+v-1)+h(0,1)*(1-u)+h(1,0)*(1-v)
import shapely as sh
total=0
for x in range(456,496,8):
 for y in range(-200,-96,8):
  A=(x,y);B=(x+8,y);C=(x+8,y+8);D=(x,y+8)
  for t in [[A,B,D],[B,C,D]]:
   u=pad.intersection(Polygon(t))
   for color,part in [('97B87A',u.difference(walk)),('AAA291',u.intersection(walk))]:
    if part.area<1e-10:continue
    for f in sh.get_parts(sh.constrained_delaunay_triangles(part)):
     if f.area<1e-10:continue
     total+=f.area
     groups['f'].append([color,*[[round(X,6),round(Y,6),round(height(X,Y),6)]for X,Y in list(orient(f).exterior.coords)[:3]]])
assert abs(total-pad.area)<.0001
w['dorm13East']=True
tmp=p.with_suffix('.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)

