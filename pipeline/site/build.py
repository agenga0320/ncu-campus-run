"""Build NCU landscape tiles and site meshes. Run from NCU-Campus root with Python, Shapely 2.1+, numpy, Pillow and scipy."""
import json,math,struct,hashlib,sys,runpy
from collections import defaultdict
from pathlib import Path
import numpy as np
from shapely import Polygon,Point,LineString,box,STRtree,union_all,constrained_delaunay_triangles
from shapely.affinity import translate,rotate
from math import cos,sin,pi,hypot,atan2
R=Path(__file__).resolve().parent
from materials import TEX,generate
if not (TEX/'rings.png').exists():generate()
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('scratch/surfaces')
out.mkdir(exist_ok=True,parents=True)
w=json.loads(Path('data/walk114.json').read_bytes())
D=w['dem']
def H(x,y):
 u=(x-D['x0'])/D['step'];v=(y-D['y0'])/D['step'];i=int(u);j=int(v);u-=i;v-=j
 h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
 return h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v)
G={g['n'].split()[0]:g for g in w['groups'] if not g.get('model')}
q=json.loads(Path('pipeline/geometry.json').read_bytes())
sizes={'lawn':6,'meadow':7,'asphalt':3,'rubber':2,'granite':2,'bronze':1,'pool':5,'stone':2,'marble':1.6,'steel':1,'pavers':2.76,'redwalk':2.64,'promenade':4,'piazza':4,'clay':(2.3,1.8),'side':2.4,'wall':3,'block':2.6,'edge':3.2,'boards':3.4,'pale':4.8,'tiles':2.4,'dust':4,'chain':1.15,'volnet':1.2,'tennisnet':.73,'goalnet':1.1,'hoopnet':.55,'rings':.47}
mesh=defaultdict(list);section='ground';W='FFFFFF';solid='plain';posts=[]
def face(key,pts,c=W,axis=None,ref=None):
 # Metre-locked planar UVs. Separate elevations are stored for flat and terrain scenes.
 a,b,d=pts[:3];ax,ay,az=[b[i]-a[i] for i in range(3)];bx,by,bz=[d[i]-a[i] for i in range(3)]
 nx,ny,nz=ay*bz-az*by,az*bx-ax*bz,ax*by-ay*bx
 if abs(nx)+abs(ny)+abs(nz)<1.e-11:return
 s=sizes.get(key,1);sx,sy=s if isinstance(s,tuple) else (s,s)
 side=max(abs(nx),abs(ny))>abs(nz)
 data=[]
 for x,y,z in pts:
  if axis is not None:
   ca,sa=axis;u=ca*x+sa*y;v=z if side else ca*y-sa*x
  elif side:u,v=(y,z)if abs(nx)>abs(ny) else (x,z)
  else:u,v=x,y
  flat=.30+z-(H(x,y) if ref is None else ref)
  if key=='pool':flat=.203 if section=='water' else flat
  data.append((x,y,z,flat,u/sx,1-v/sy,*bytes.fromhex(c)))
 bucket=mesh[(section,key)]
 for i in range(1,len(data)-1):
  bucket.extend((data[0],data[i],data[i+1]))
def cube(k,x,y,z,l,b,h,c=W,a=0,ref=None):
 ca,sa=cos(a),sin(a);t=[(x+ca*i-sa*j,y+sa*i+ca*j,z+r) for r in [-h/2,h/2]for i,j in [(-l/2,-b/2),(l/2,-b/2),(l/2,b/2),(-l/2,b/2)]]
 for ids in [[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]:
  face(k,[t[i] for i in ids],c,(ca,sa)if ids in [[0,1,5,4],[2,3,7,6]] else None,H(x,y)if ref is None else ref)
def tube(k,p,q,r,c=W,n=8,ref=None):
 p=np.asarray(p);q=np.asarray(q);d=q-p;d=d/np.linalg.norm(d)
 u=np.cross(d,np.eye(3)[abs(d).argmin()]);u=u/np.linalg.norm(u);v=np.cross(d,u)
 dirs=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
 a,b=r if isinstance(r,tuple)else (r,r)
 l=[p+i*a for i in dirs];t=[q+i*b for i in dirs]
 for j in range(n):face(k,[l[j-1],l[j],t[j],t[j-1]],c,ref=ref)
 face(k,l[::-1],c,ref=ref);face(k,t,c,ref=ref)
def ball(k,x,y,z,a,b,h,c=W,n=12,ref=None):
 l=None
 for th in np.linspace(-pi/2+.005,pi/2-.005,n//2+1):
  t=[(x+a*cos(th)*cos(j*2*pi/n),y+b*cos(th)*sin(j*2*pi/n),z+h*sin(th)) for j in range(n)]
  if l:
   for j in range(n):face(k,[l[j-1],l[j],t[j],t[j-1]],c,ref=ref)
  else:face(k,t[::-1],c,ref=ref)
  l=t
 face(k,l,c,ref=ref)
class Surface:
 def __init__(self,fs):
  self.tris=[(p[1],a,b) for p in fs for a,b in zip(p[2:],p[3:])]
  self.polys=[Polygon([a[:2]for a in t])for t in self.tris];self.tree=STRtree(self.polys)
 def draw(self,shape,k,c=W,lift=.012,axis=None):
  for idx in self.tree.query(shape,predicate='intersects'):
   (x,y,z),(a,b,h),(d,e,f)=self.tris[idx];det=(a-x)*(e-y)-(b-y)*(d-x)
   if abs(det)<1e-8:continue
   u=((h-z)*(e-y)-(f-z)*(b-y))/det;v=((a-x)*(f-z)-(d-x)*(h-z))/det
   part=shape & self.polys[idx]
   if part.area<1e-7:continue
   for tri in constrained_delaunay_triangles(part).geoms:
    face(k,[(i,j,z+(i-x)*u+(j-y)*v+lift)for i,j in list(tri.exterior.coords)[:3]],c,axis)
def pick(g,*cols):return [f for f in G[g]['f']if f[0] in cols]
def fill(shape,k,c=W,lift=.083):
 # Clip exactly to the two triangles of each 8 m DEM cell
 if shape.is_empty:return
 if shape.geom_type in ('MultiPolygon','GeometryCollection'):
  for child in shape.geoms:
   if child.area>1e-6:fill(child,k,c,lift)
  return
 import shapely
 shapely.prepare(shape)
 a,b,d,e=shape.bounds
 for x in np.arange(math.floor((a-D['x0'])/8)*8+D['x0'],d,8):
  for y in np.arange(math.floor((b-D['y0'])/8)*8+D['y0'],e,8):
   for t in [[(x,y),(x+8,y),(x,y+8)],[(x+8,y+8),(x+8,y),(x,y+8)]]:
    if not shapely.intersects_xy(shape,(x+4),(y+4)) and not shape.intersects(Polygon(t)):continue
    poly=shape & Polygon(t)
    if poly.area<1e-7:continue
    for tri in constrained_delaunay_triangles(poly).geoms:
     face(k,[(i,j,H(i,j)+lift)for i,j in list(tri.exterior.coords)[:3]],c)
def strip(a,b,width):return LineString([a,b]).buffer(width/2,cap_style='flat')
def run(name):exec(compile((R/name).read_text('utf-8-sig'),name,'exec'),globals())

def stage(name):
 global mesh
 run(name+'.py')
 cache={a+'__'+b:np.array(v,float) for (a,b),v in mesh.items()}
 np.savez(out/(name+'.npz'),**cache)
 mesh=defaultdict(list)
stage('ground')
stage('sports')
(out/'posts.json').write_text(json.dumps(posts),'utf8')
stage('objects')
stage('aprons')
run('pack.py')
