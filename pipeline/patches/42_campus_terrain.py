# Campus terrain recalibration. Local metres, EPSG:3857 tiles matched to 121.192E,24.968N.
# Sources: NLSC WMTS TOPO01K_H27 (Taoyuan 2011), B5000, MOI_CONTOUR_2.
# Copernicus GLO-30 N24E121 used for relative cross-check only, includes roofs.
# Historical road points and interpolation constraints; no surveyed door elevations.
from pathlib import Path
import os,json,numpy as np
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if 'terrainFit' in w:raise SystemExit()
d=w['dem'];assert (d['nx'],d['ny'],d['step'],d['x0'],d['y0'])==(225,97,8,-744,-344)
X,Y=np.meshgrid(-744+8*np.arange(225),-344+8*np.arange(97))
O=np.array(d['h']).reshape(X.shape)

from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter
# Heights are relative to 110m. TOPO01K_H27 spot readings transcribed at road junctions,
# plus fitted nodes at building pads and transitions. The 8m mesh is not a survey.
P=[]
def row(y,*pairs):
 for x,z in pairs:P.append((x,y,z))
row(-285,(-150,23.8),(-95,23.5),(0,24.8),(165,26.2),(250,26.7),(290,26.3),(355,23.1))
row(-234,(-152,23.4),(-91,22.94),(0,25.1),(68,25.8),(164,27.9),(248,27.55),(270,27.48),(308,27.21),(350,24.91),(365,24.05))
row(-185,(-175,22.5),(-91,22.7),(40,24.4),(160,25.6),(250,25.4),(345,24.5),(373,23.9))
row(-135,(-190,21.6),(-90,22.2),(15,22.87),(69,23.17),(124,23.74),(164,23.62),(200,23.47),(250,23.26),(350,23.5),(400,23.48))
row(-66,(-410,19.7),(-330,19.9),(-275,20.38),(-206,20.62),(-148,20.92),(-89,21.14),(40,21.8),(124,22.09),(230,22.3),(350,23.03),(372,23.13),(398,21.23),(440,17.48))
row(-6,(-365,19.45),(-218,20),(-89,20.14),(30,20.55),(124,21.58),(250,21.9),(350,22.45),(414,17.5))
row(78,(-320,18.6),(-180,18.9),(-87,19.3),(10,19.77),(124,20.71),(250,20.71),(350,21.02),(410,16.3))
row(163,(-300,17.85),(-160,18.33),(-86,17.98),(0,18.12),(124,19.09),(260,19.8),(350,20.1),(402,15.1))
row(203,(-250,17.41),(-180,16.9),(-85,17.5),(-5,17.83),(58,18.04),(124,18.4),(185,18.76),(265,19.33),(330,19.57))
row(274,(-190,17.3),(-86,16.72),(0,16.9),(116,17.6),(190,18.69),(265,19.15),(315,19.1),(358,19.17))
row(355,(-87,16.72),(0,16.8),(110,17.1),(215,15.9),(270,15.47),(314,15.43))
row(412,(-90,16.7),(123,16.7),(266,15.15),(327,14.7))
clip=lambda a:np.clip(a,0,1)
def fade(x,a,b,r):
 u=clip(np.minimum(x-a,b-x)/r+1)
 return u*u*(3-2*u)
H=O.copy()
def blend(mask,Z):
 H[:]+=mask*(Z-H)
T=LinearNDInterpolator(np.array(P)[:,:2],np.array(P)[:,2])(X,Y)
valid=np.isfinite(T);T=np.where(valid,T,O)
mask=fade(X,-124,350,95)*fade(Y,-253,276,49)
mask=np.maximum(mask,fade(X,-390,-125,65)*fade(Y,-74,-55,56))
mask=np.maximum(mask,fade(X,244,313,56)*fade(Y,274,368,36))
blend(mask*valid,T)
# Light regularisation across the fitted surface, retaining the eastern escarpment.
H[:]=O+gaussian_filter(H-O,1.25)
def profile(t,p):return np.interp(t,*zip(*p))
# Rear gate to lake
back=profile(Y,[(-308,23.55),(-260,23.08),(-214,22.87),(-171,22.48),(-136,22.12),(-70,21.1),(-4,20.14),(50,19.63),(83,19.3),(146,18.31),(205,17.5),(236,16.99),(254,16.72)])
blend(fade(X,-104,-72,48)*fade(Y,-270,246,28),back)
# Keep both original level water surfaces except for the whole turtle pond basin.
blend(fade(X,-137,-8,32)*fade(Y,247,385,26),16.72)
blend(fade(X,-225,-152,30)*fade(Y,292,380,38),O)
# Southern dormitory walk and existing plaza. Leave the ramp/step space below the deck.
south=profile(X,[(206,27.78),(264,27.55),(283,27.38),(307,27.21),(320,26.62),(350,24.91),(365,24.36),(388,24.06)])
blend(fade(X,242,364,30)*fade(Y,-240,-232,22),south)
blend(fade(X,273,315,12)*fade(Y,-274,-248,8),np.minimum(H,26.95))
# Eastern edge: terrace in front of auditorium, northern access road falls to 13.
east=profile(X,[(344,23.56),(368,23.24),(386,22.21),(400,20.48),(416,17.42),(434,14.35),(450,14.08)])
blend(fade(X,352,442,21)*fade(Y,-120,-107,16),east)
# preserve the existing 4-storey split between the two sides of Dorm 13
blend(fade(X,420,475,18)*fade(Y,-194,-134,16),O-3.67)
blend(fade(X,432,441,14)*fade(Y,-132,-68,14),profile(Y,[(-135,14.11),(-120,14.23),(-108,14.53),(-90,16.23),(-66,17.54)]))
# Guest house, the east and west walks, and the north dormitory service lane.
north=profile(Y,[(265,19.22),(288,19.16),(296,19.05),(304,18.73),(320,17.46),(340,15.92),(352,15.39),(370,15.25)])
blend(fade(X,265,316,19)*fade(Y,288,369,14),north)
blend(fade(X,326,349,10)*fade(Y,272,288,10),19.1)
blend(fade(X,327,336,17)*fade(Y,290,344,14),profile(Y,[(288,19.1),(300,19.02),(320,17.53),(338,15.99),(350,15.43)]))
blend(fade(X,266,326,12)*fade(Y,347,360,10),profile(Y,[(338,15.98),(352,15.39),(360,15.34)]))
# Keep the ground below the south arcade and the raised entrance deck.
blend(fade(X,212,255,9)*fade(Y,278,314,10),18.97)
blend(fade(X,279,316,10)*fade(Y,295,303,9),19.02)

# Smooth the two approaches to the old auditorium, maintaining the terrace.
blend(fade(X,348,425,16)*fade(Y,-104,-67,12),profile(X,[(344,23.53),(368,23.25),(390,22.11),(408,20.12),(424,18.26),(440,16.31)]))
blend(fade(X,340,352,22)*fade(Y,-136,-84,16),profile(Y,[(-145,23.68),(-136,23.49),(-108,23.43),(-88,23.53),(-70,23.36)]))
blend(fade(X,360,396,14)*fade(Y,-145,-134,10),profile(X,[(360,23.4),(388,23.3),(400,22.1),(410,18.3)]))
# Regrade the basin on the east, keeping the water and entrance stair flights level.
blend(fade(X,320,371,21)*fade(Y,267,288,17),19.1)
blend(fade(X,330,370,21)*fade(Y,253,298,18),np.minimum(H,19.1))
blend(fade(X,324,352,12)*fade(Y,262,288,8),19.1)
blend(fade(X,333,344,12)*fade(Y,305,355,14),profile(Y,[(296,19.02),(320,17.49),(338,15.99),(352,15.36)]))
blend(fade(X,269,320,11)*fade(Y,288,296,9),19.04)
blend(fade(X,329,370,16)*fade(Y,-277,-254,7),24.14)
# Protect existing bridge, sports field, terrace and covered passages.
blend(fade(X,-130,-18,12)*fade(Y,255,379,12),O)
blend(fade(X,0,91,22)*fade(Y,281,331,22),O)
blend(fade(X,-240,-126,28)*fade(Y,-42,118,25),O)
blend(fade(X,-164,-116,20)*fade(Y,-178,-145,22),O)
blend(fade(X,221,255,10)*fade(Y,331,370,12),15.97)
# Even out the descent around the bend south of the auditorium.
blend(fade(X,380,432,12)*fade(Y,-120,-108,12),profile(X,[(360,23.36),(378,23.1),(392,21.5),(416,17.33),(434,14.35),(448,14.22)]))
H=np.round(H,3)

def at(A,x,y):
 u=(x+744)/8;v=(y+344)/8;i=min(max(int(u),0),223);j=min(max(int(v),0),95);u-=i;v-=j
 return A[j,i]+(A[j,i+1]-A[j,i])*u+(A[j+1,i]-A[j,i])*v if u+v<=1 else A[j+1,i+1]+(A[j+1,i]-A[j+1,i+1])*(1-u)+(A[j,i+1]-A[j+1,i+1])*(1-v)
from shapely.geometry import Polygon
from functools import lru_cache
D=H-O
@lru_cache(None)
def dz(x,y):return float(at(D,x,y))
def move(a,i,h):a[i]=round(float(a[i]+h),5)
buildings={int(g['n'][:3]):g for g in w['groups']if g.get('model')}
offset={};bases={};names={};pads=[]
fixed={9:3.54,11:.46,12:0,13:-1.02,21:-3.67,24:2.265,26:0,33:1.02,34:.12,35:.12,37:3.39,39:-4.04,48:0,57:0,58:0,87:0,88:0,132:0}
for i,g in buildings.items():
 x,y=g['door'];z=g['z0'];b=Polygon(g['p'])
 delta=dz(x,y)
 # Lift rigid bodies enough to keep first-floor windows clear of the highest edge.
 if i not in fixed and i not in (54,134,130):
  delta=max(delta,max(min(at(H,*t)-z-.12,dz(*t))for t in b.exterior.coords))
 adj=round(float(fixed.get(i,delta)),5)
 bases[i]=z;offset[i]=adj;names[g['n'][4:]]=adj
 move(g,'z0',adj)
 pads.append((i,z,b.bounds))
w['terrainFit']={buildings[i]['model']:a for i,a in offset.items()if a}
def foundation(x,y,z):
 if x>410 and x<480 and -200<y<-117:return offset[21]
 if 221<x<266 and 330<y<374:return -3.8
 choices=[(abs(z-Z),i)for i,Z,(a,b,c,d)in pads if a-4<=x<=c+4 and b-4<=y<=d+4]
 if choices:
  diff,i=min(choices)
  if diff<.08:return offset[i]
 return dz(x,y)
# Regrade plaza approach from the new road elevation to the raised landing.
def plaza(x,y,z):
 t=-239.2-y
 if t<=0:return dz(x,y)
 if t>=11.8:return 2.265
 h=dz(x,-239.2)
 return h+(2.265-h)*min(1,t/(11.8 if x<=284 or x>=296 else 9.4))
def shift(k,x,y,z):
 if k=='40':return plaza(x,y,z)
 if k=='37':return .46
 if k=='39':return 3.54
 if k=='33':return -3.8 if y>330 else -1.02
 if k=='08':return -3.92
 if k in ('16','21','22','25','02b'):return 0
 if k=='07' and x>300:return 2.36
 return dz(x,y)
for g in w['groups']:
 k=g['n'].split()[0]
 if g.get('model'):
  for t in g['b']+g['s']:move(t,3,offset[int(k)])
  continue
 for f in g['f']:
  pts=f[1:];min0=min(t[2] for t in pts)
  if k=='15':
   lift=foundation(*pts[0][:2],max(t[2]for t in pts))
  for a in pts:
   x,y,z=a
   move(a,2,lift if k=='15' else shift(k,x,y,z))
   if k in ('15','37','39') and z==min0:a[2]=round(min(a[2],at(H,x,y)-.28),5)
 for t in g['b']+g['s']:move(t,3,shift(k,*t[1:4]))
for st in w['youBike']['stations']:
 for item in st['items']:move(item,3,dz(*item[1:3]))
for s in w['signs']:
 if len(s)>9:move(s,9,names.get(s[0],dz(*s[1:3])))
for a in w['xiPlatforms']:
 for i in (6,7,8):move(a,i,-3.8)
d['h']=H.ravel().tolist()
tmp=p.with_suffix('.terrain.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)

