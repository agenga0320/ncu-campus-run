"""NCU YouBike 2.0, official station snapshots, 2026-12-15.
https://apis.youbike.com.tw/json/station-yb2.json
https://www.ncu.edu.tw/p/412-1000-333.php?Lang=zh-tw
Coordinates are official, layout, bike occupancy and dock spacing are illustrative.
"""
import os,json,math
from pathlib import Path
import numpy as np
from math import sin,cos,pi
root=Path(__file__).resolve().parents[2]
p=root/'data/walk114.json'
w=json.loads(p.read_bytes())
if 'youBike' in w:raise SystemExit(0)
# Replace the old reduced rows, retaining the existing rental mechanic.
for x,y,X,Y in w['youbike']:
 ring=[[x,y],[X,y],[X,Y],[x,Y]]
 w['collision']=[c for c in w['collision'] if c['p']!=ring]
w['groups']=[g for g in w['groups']if g['n']!='27 YouBike 站']
w['youbike']=[]
d=w['dem']
def elev(x,y):
 u,v=(x-d['x0'])/d['step'],(y-d['y0'])/d['step'];i,j=int(u),int(v);u-=i;v-=j
 def h(a,b):return d['h'][(j+b)*d['nx']+i+a]
 return h(0,0)*(1-u-v)+u*h(1,0)+v*h(0,1)if u+v<=1 else h(1,1)*(u+v-1)+(1-u)*h(0,1)+(1-v)*h(1,0)
parts={};stations=[]
def start(n):
 global F
 F=[];parts[n]=F
def face(c,*pts):F.append([c,*[[round(float(v),5) for v in pt]for pt in pts]])
def prism(c,a,b):
 face(c,*a[::-1]);face(c,*b)
 for i in range(len(a)):face(c,a[i-1],a[i],b[i],b[i-1])
def box(c,x,y,z,X,Y,Z):
 prism(c,*[[(x+i*X/2,y+j*Y/2,z+k*Z/2)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]for k in [-1,1]])
def tube(c,a,b,r,n=6):
 a,b=np.array(a),np.array(b);t=b-a;t=t/np.linalg.norm(t)
 u=np.cross(t,[0,0,1]if abs(t[2])<.95 else [1,0,0]);u=u/np.linalg.norm(u)*r;v=np.cross(t,u)
 prism(c,*[[p+u*cos(j*2*pi/n)+v*sin(j*2*pi/n)for j in range(n)]for p in [a,b]])
def ring(c,x,r,R,width,lo=0,hi=2*pi,n=24):
 last=None
 for a in np.linspace(lo,hi,n+1):
  pts=[(x+t*cos(a),y,.326+t*sin(a))for t,y in [(r,-width),(R,-width),(R,width),(r,width)]]
  if last:
   for j in range(4):face(c,last[j-1],last[j],pts[j],pts[j-1])
  last=pts
dark='263134';rubber='202628';metal='9AA8AB';white='FCFBEC';yellow='FFBB08';orange='F77514';green='17814C'
start('dock')
box('717778',.67,0,.027,.24,.32,.054)
box('ADB1AA',.67,0,.426,.146,.14,.812)
box('EEF0E7',.67,0,.835,.206,.172,.16)
box(green,.67,0,.922,.21,.18,.037)
box('36433C',.561,0,.84,.018,.107,.058)
box(yellow,.67,0,.73,.155,.151,.054)
start('bike')
for x in [-.521,.52]:
 ring(rubber,x,.277,.326,.025)
 ring('BDC7C5',x,.261,.278,.019)
 tube(metal,(x,-.065,.326),(x,.065,.326),.043,8)
 for a in np.arange(10)*pi/5:
  tube('9BA6A8',(x,0,.326),(x+.27*cos(a),0,.326+.27*sin(a)),.005,3)
 ring(white if x>0 else yellow,x,.337,.361,.042,.28,2.91,13)
ring(yellow,-.521,.125,.332,.032,.47,2.68,11)
for y in [-.045,.045]:
 tube(white,(-.52,y,.326),(-.185,y,.685),.018)
 tube(white,(-.52,y,.326),(-.07,y,.302),.02)
 tube(white,(.52,y,.326),(.437,y,.735),.024)
tube(metal,(-.125,0,.47),(-.237,0,.91),.021)
tube(yellow,(-.08,0,.302),(-.19,0,.729),.041)
tube(yellow,(-.14,0,.402),(.168,0,.433),.047)
tube(yellow,(.16,0,.433),(.443,0,.709),.05)
tube(white,(.456,0,.655),(.395,0,.957),.041)
tube(dark,(.394,0,.924),(.39,0,1.07),.022)
tube(metal,(.39,-.197,1.069),(.39,.197,1.069),.017)
for k in [-1,1]:
 tube(rubber,(.396,.176*k,1.07),(.28,.246*k,1.068),.023)
 tube(metal,(-.08,k*.081,.302),(-.08+k*.13,k*.108,.302),.014)
 box(dark,-.08+k*.13,k*.134,.302,.084,.091,.027)
tube('EAEAE0',(-.08,-.074,.302),(-.08,.074,.302),.101,12)
box('DDDCD3',-.298,-.068,.31,.462,.045,.103)
box(dark,-.256,0,.923,.208,.175,.063);box(dark,-.148,0,.919,.089,.095,.047)
box('CA3F25',-.867,0,.455,.057,.084,.068)
box(dark,.385,0,1.084,.134,.143,.049);box('8DBDB2',.383,0,1.111,.09,.104,.008)
box('566360',.625,0,.749,.32,.336,.038)
for z in [.781,.864,.959]:
 for k in [-1,1]:
  box('44514E',.625,.169*k,z,.349,.016,.017)
  box('44514E',.625+.166*k,0,z,.016,.349,.017)
for k in [-1,1]:
 for t in [-.165,-.055,.055,.165]:
  box('566360',.625+t,.169*k,.854,.013,.014,.221)
  box('566360',.625+.166*k,t,.854,.014,.013,.221)
box(white,.803,0,.778,.037,.106,.054)
def lettering(text,font,size,c,y,z,maxwidth):
 from matplotlib.textpath import TextPath
 from matplotlib.font_manager import FontProperties
 import manifold3d as mf
 path=TextPath((0,0),text,size=size,prop=FontProperties(fname='C:/Windows/Fonts/'+font))
 bounds=path.get_extents();u=(bounds.x0+bounds.x1)/2;scale=min(1,maxwidth/bounds.width)
 contours=[a[::-1].copy() for a in path.to_polygons()]
 cs=mf.CrossSection(contours)
 m=cs.extrude(.006).to_mesh()
 for tri in m.tri_verts:
  face(c,*[((X-u)*scale,y-Z,z+Y)for X,Y,Z in m.vert_properties[tri,:3]])
def marker(i,name):
 start('sign'+str(i))
 box('676E66',0,0,.08,.41,.37,.16)
 box('445852',0,0,1.31,.139,.137,2.52)
 box(green,0,0,2.61,1.84,.141,.94)
 box('FFCB18',0,-.012,2.793,1.855,.14,.583)
 box('F7BC12',0,0,1.71,.155,.152,.167)
 lettering('YouBike','arialbi.ttf',.438,'23463B',-.084,2.655,1.61)
 lettering(name,'msjhbd.ttc',.195,'FFFFFF',-.073,2.232,1.695)
def barrier(x,y,X,Y):
 w['collision'].append(dict(p=[[x,y],[X,y],[X,Y],[x,Y],[x,y]],holes=[]))
# Anchor in the available verge. Keep road and path centerlines clear.
for i,(num,name,lat,lng,n,x,y,spacing)in enumerate([
 ('500304001','中央大學圖書館',24.96813,121.19467,62,269.45,14.37,.685),
 ('500304032','中央大學依仁堂',24.96712,121.19096,61,-105.15,-97.31,.663),
 ('500305053','中央大學國民運動中心',24.96976,121.19037,35,-156.97,192.78,.65)]):
 marker(i,name)
 items=[];label='YouBike｜'+name
 def put(k,X,Y,z,a=0):items.append([k,round(X,5),round(Y,5),round(z,5),round(a,6)])
 half=(n//2 if n%2 else n//2-1)*spacing/2
 sx=x;sy=y+(half+1.0)*(1 if i==2 else -1)
 angle=2.03 if i==2 else .46
 cam=[x+7.1,sy+2.6]if i==2 else [x+5.9,sy-6.1]
 put('sign'+str(i),sx,sy,elev(sx,sy)+.067,angle)
 w['posts'].append([sx,sy,.19])
 for j in range(n):
  side=-1 if j%2 else 1
  X=x-side*.975
  Y=y+spacing*(j//2)-half
  a=0 if side==1 else pi
  z=max(elev(X+dx,Y)for dx in [-.89,0,.89])+.066
  # thin parking plinth follows the DEM by bay
  put('pad'+str(i),X,Y,z,a)
  put('dock',X,Y,z,a)
  if (j*37+i*13)%101<54:put('bike',X-.082*side,Y,z,a)
 width=1.95
 barrier(x-width,y-half-.26,x+width,y+half+.26)
 w['youbike'].append([x-width,y-half-.26,x+width,y+half+.26])
 stations.append(dict(number=num,name=name,lat=lat,lng=lng,capacity=n,center=[x,y],sign=[sx,sy],camera=cam,items=items))
 w['signs'].append([label,sx,sy,angle,4,sx,sy,*cam,elev(sx,sy)])
 w['refined'][label]=[-.042,-.17,-.06][i];w['originalNames'].append(label)
for i,spacing in enumerate([.685,.663,.65]):
 start('pad'+str(i))
 box('A4A59C',0,0,-.26,1.946,spacing,.519)
 box('F1E8CE',-.859,0,.0005,.053,spacing,.005)
 box('E7DFCE',0,spacing/2-.008,.0005,1.77,.013,.005)
w['youBike']=dict(parts=parts,stations=stations)
tmp=p.with_suffix('.ub.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
