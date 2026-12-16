"""Campus-wide vertical alignment. Heights in m, local zero ~110 m.
NLSC WMTS TOPO01K_H27, GoogleMapsCompatible z19, spot elevations
read to an approximate local xy (121.192,24.968). Not survey control.
Separate the historical checkpoints from design constraints.
"""
from pathlib import Path
import json,os
import numpy as np
import shapely as sh
from shapely.geometry import LineString,Polygon
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.ndimage import gaussian_filter
from functools import lru_cache
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('verticalAudit'):raise SystemExit()
d=w['dem'];nx,ny=d['nx'],d['ny']
X,Y=np.meshgrid(d['x0']+8*np.arange(nx),d['y0']+8*np.arange(ny))
O=np.array(d['h']).reshape(X.shape)
def H(x,y,A=O):
 u=(np.asarray(x)-d['x0'])/8;v=(np.asarray(y)-d['y0'])/8;i=np.clip(u.astype(int),0,nx-2);j=np.clip(v.astype(int),0,ny-2);u-=i;v-=j
 return np.where(u+v<=1,A[j,i]+(A[j,i+1]-A[j,i])*u+(A[j+1,i]-A[j,i])*v,A[j+1,i+1]+(A[j+1,i]-A[j+1,i+1])*(1-u)+(A[j,i+1]-A[j+1,i+1])*(1-v))
refs={}
def area(n,*data):refs[n]=data
area('中大路與正門',(447,26,119.24),(498,30,115.77),(569,27,115.2),(607,26,115.24),(652,27,115.22),(692,26,115.19),(753,26,115.30),(816,23,115.48),(892,25,116.37),(944,24,116.94),(998,23,117.7),(1021,24,117.96),(1053,24,118.37))
area('圓環北段與東西兩側',(339,93,131.12),(344,26,131.49),(382,72,128.73),(390,104,126.88),(417,116,125.13),(438,95,123.12),(444,64,121.26),(383,24,130.42),(378,37,130.65),(386,-6,127.23),(397,-26,126.47),(443,-15,121.86))
area('校史館及東南坡地',(387,-38,127.23),(397,-54,131.23),(423,-53,124.41),(444,-49,123.46),(446,-88,121.46),(429,-77,128.27),(373,-66,133.13),(360,-106,133.21),(375,-116,133.21),(397,-113,132.94),(410,-140,131.48),(439,-113,122.85),(439,-136,124.12),(459,-115,117.12),(497,-117,117.82),(355,-154,133.7),(362,-181,134.59),(380,-167,132.58),(419,-176,129.26),(421,-201,129.24),(459,-183,116.82),(437,-210,120.39))
area('北側宿舍與會館',(277,372,125.28),(293,351,125.34),(331,354,125.52),(278,331,126.18),(266,319,128.01),(331,332,129.03),(346,321,127.02),(281,302,128.94),(331,299,128.94),(302,284,129.09),(353,280,129.12),(371,278,129.03),(328,259,129.21),(334,229,129.51),(313,199,129.57),(393,198,128.79),(374,242,128.64),(417,248,124.71),(451,223,123.25),(452,153,116.48),(432,145,120.14))
area('文學院與行政區',(184,200,128.76),(265,200,129.33),(331,200,129.57),(207,179,129.39),(276,178,130.12),(321,179,130.06),(276,151,130.15),(246,124,130.41),(273,74,131.46),(207,75,131.25),(295,90,130.71),(344,75,131.97),(288,20,131.67))
area('理學院與北側校道',(-12,362,125.88),(54,368,126.09),(85,362,125.89),(124,367,125.67),(65,348,126.48),(125,343,127.2),(110,331,127.29),(55,335,126.69),(31,312,126.54),(38,285,126.54),(55,291,126.51),(83,290,126.78),(107,297,127.32),(-3,282,126.96),(23,271,126.83),(56,270,128.1),(121,287,127.71),(56,235,128.13),(88,234,128.31),(117,235,128.1),(89,209,128.01))
area('圖書館與中央草坪',(124,200,128.4),(96,176,128.4),(125,165,129.09),(171,160,129.24),(124,114,129.9),(161,118,129.48),(124,78,130.71),(161,77,131.19),(127,39,131.01),(145,-3,131.34),(72,-8,131.07),(10,-8,130.92),(47,61,129.03),(70,17,129.24),(127,-47,132.09))
area('西側工程區',(-597,29,125.22),(-578,3,126.39),(-596,-38,126.45),(-545,-17,126.46),(-527,46,125.39),(-484,90,124.89),(-508,18,126.57),(-483,-2,127.12),(-414,-1,127.29),(-414,-64,129.69),(-383,48,126.42),(-339,48,126.03),(-295,48,126.06),(-390,18,129.3),(-332,3,129.51),(-319,-25,129.46),(-303,-63,129.86),(-337,-65,129.9),(-278,-65,130.38),(-316,-112,131.16),(-448,-73,130.12),(-514,-65,130.07))
area('運動場及中大湖周邊',(-277,213,126.24),(-238,205,126.57),(-196,205,126.87),(-247,174,126.78),(-203,174,126.75),(-198,146,126.81),(-237,127,128.49),(-199,120,128.61),(-185,238,126.68),(-142,221,126.72),(-180,285,126.21),(-128,291,126.39),(-129,204,127.2),(-88,202,127.5),(-38,217,127.98),(-177,321,126.09),(-161,298,126.21),(-128,317,126.78),(-151,335,126.86),(-120,320,125.85),(-54,292,125.94))
area('後門與宿舍區',(-202,-128,131.28),(-162,-129,131.49),(-119,-126,132.09),(-117,-152,132.12),(-162,-181,132.09),(-97,-199,132.87),(-89,-143,132.27),(69,-138,133.17),(111,-138,133.74),(165,-138,133.62),(202,-138,133.47),(257,-138,133.26),(68,-188,134.85),(69,-234,136.1),(89,-235,136.78),(125,-218,137.34),(148,-218,137.44),(160,-234,137.56),(162,-206,137.43),(164,-185,136.84),(214,-181,136.55),(220,-239,137.52),(308,-238,137.21),(345,-239,134.91),(283,-278,134.72),(263,-281,135.59))
# Fit an 8m triangular surface. Bound curvature and penalize transverse tilts,
# without levelling an entire street or smoothing over a retaining wall.
checks=[];observations=[]
for name,points in refs.items():
 for j,(x,y,z) in enumerate(points):
  (checks if j%5==2 else observations).append((x,y,z-110,name))
def weights(x,y):
 u=(np.atleast_1d(x)-d['x0'])/8;v=(np.atleast_1d(y)-d['y0'])/8
 i=np.clip(u.astype(int),0,nx-2);j=np.clip(v.astype(int),0,ny-2);u-=i;v-=j
 row=np.arange(len(i));k=j*nx+i
 return sparse.csr_matrix((np.stack([np.maximum(1-u-v,0),np.minimum(u,1-v),np.minimum(v,1-u),np.maximum(u+v-1,0)]).ravel(),(np.tile(row,4),np.stack([k,k+1,k+nx,k+nx+1]).ravel())),shape=(len(i),O.size))
def region(x,X1,y,Y1):return (X>=x)&(X<=X1)&(Y>=y)&(Y<=Y1)
prior=np.full(O.shape,.18)
prior[region(-625,-155,-123,310)|region(355,1060,-222,280)|region(-50,125,210,392)]=.045
prior[region(380,490,-227,-115)]=.015
prior[region(217,264,277,372)|region(265,334,280,367)|region(270,316,-278,-234)]=12
prior[region(240,360,-240,-231)|region(-104,-72,-260,250)]=5
# Original lake level harmonized separately. Maintain width of accessible deck.
prior[region(314,352,271,290)]=7
target=O.copy()
for x0,x1,y0,y1,val,wt in [
 (-130,-12,251,379,16.72,8),(-191,-137,300,351,16.48,2.7),
 (-265,-150,-24,110,18.53,1.4),(-284,-181,151,234,16.58,1.3),
 (-396,-300,40,56,16.19,2),(394,407,211,255,13.74,2.6),(-369,-315,-29,14,19.35,1.4),(-520,-428,-124,-78,20.12,.65),
 (28,74,284,322,16.51,1.6),(7,24,272,335,16.68,1.6),(20,116,366,396,15.94,.6),
 (436,448,-136,-120,14.14,5),(412,424,-204,-171,19.25,2.7),
 (449,484,-202,-167,6.95,1.7),(432,441,-201,-175,7.12,.94),
 (366,384,-199,-169,23.82,1.4),(376,396,-203,-165,22.83,1.2),(458,485,-97,-28,7.33,.6),
 (466,485,0,59,7.52,.5),(414,433,154,250,11.6,.33),
 (398,413,210,253,13.32,.65),(381,390,189,206,18.35,.55),
 (344,364,245,298,19.03,2.4),(384,402,279,329,16.7,.9)]:
 mask=region(x0,x1,y0,y1);target[mask]=val;prior[mask]=wt
# Ensure the access street stays level across both lanes.
mask=(X>=464)&(abs(Y-26)<34)
target[mask]=np.interp(X[mask],[464,497,565,690,760,814,895,945,1039],[8.52,5.77,5.22,5.19,5.31,5.48,6.37,6.94,8.18])
prior[mask]=1.6
D=[];B=[]
def term(m,y=0,wt=1):
 D.append(m*wt);B.append(np.broadcast_to(y,m.shape[0])*wt)
term(sparse.diags(prior.ravel()),(target*prior).ravel())
def anchors(a,wt):
 x,y,z=map(np.asarray,list(zip(*a))[:3]);term(weights(x,y),z,wt)
anchors(observations,4)
anchors([(380,-108,22.74),(385,-108,22.23),(400,-108,20.38),(417,-110,17.78),(418,-120,16.86),(438,-120,14.25),(414,-138,18.54),(406,-145,19.99),(398,-158,22.1),(380,-160,23.04),
 (440,-68,12.06),(438,-101,13.02),(443,-16,11.76),(442,48,10.75),(444,71,11.7),(413,115,15.35),
 (375,198,18.47),(403,198,13.66),(372,234,18.74),(408,235,13.36),(368,281,18.98),(356,300,18.94),
 (442,194,8.68),(449,232,10.68),(366,309,18.36),(333,348,15.42),(265,351,15.41),(213,344,17.13),
 (-719,-11,15.56),(-655,-37,16.41),(-660,-72,16.49),(-547,-78,19.6),(-243,41,18.57),(-175,125,18.41),
 (-93,-259,23.08),(347,-234,25.12),(283,-234,27.38),(290,350,15.45),(-89,250,16.73)],4.5)
def diff(n,k):return sparse.diags([np.ones(n-k)*v for v in ([1,-1] if k==1 else [1,-2,1])],np.arange(k+1),shape=(n-k,n))
term(sparse.kron(sparse.eye(ny),diff(nx,2)),wt=1.65)
term(sparse.kron(diff(ny,2),sparse.eye(nx)),wt=1.65)
term(sparse.kron(diff(ny,1),diff(nx,1)),wt=1.4)
roads=json.loads((p.parents[1]/'pipeline/geometry.json').read_bytes())['roads']
limits=[];constraints=[]
# Some later footpaths were added without a geometry.json record.
def match(path):
 line=LineString(path)
 return next((r for r in roads if abs(path[0][0]-r['points'][0][0])<.01 and line.hausdorff_distance(LineString(r['points']))<.02),dict(kind='path',width=3,name=''))
for j,path in enumerate(w['paths']):
 road=match(path)
 l=LineString(path)
 if l.length<2:continue
 xy=sh.get_coordinates(sh.line_interpolate_point(l,np.linspace(0,l.length,max(2,int(l.length/3)+1))))
 x,y=xy.T;u,v=np.gradient(xy,axis=0).T
 width=float(road['width'])/2
 r=width/np.maximum(.1,np.hypot(u,v));u*=r;v*=r
 m=weights(x,y)
 if len(x)>2:term(diff(len(x),2)@m,wt=4.2)
 term(weights(x-v,y+u)-weights(x+v,y-u),wt=1.65 if width>=2 else .85)
 if road['kind']!='steps':term(diff(len(x),1)@m,wt=.65)
 if road['kind']!='steps':
  # Soft grade bound for circulation; the natural embankment remains steeper.
  q=sh.get_coordinates(sh.line_interpolate_point(l,np.linspace(0,l.length,max(2,int(l.length)+1))))
  a=weights(*q.T)
  constraints.append(diff(len(q),1)@a)
  limits.extend((np.linalg.norm(np.diff(q,axis=0),axis=1)*(.133 if width>=2 else .15)).tolist())
A=sparse.vstack(D,format='csr');rhs=np.concatenate(B)
N=spsolve((A.T@A).tocsc(),A.T@rhs).reshape(O.shape)
C=sparse.vstack(constraints,format='csr');lim=np.asarray(limits)
normal=(A.T@A).tocsc();base=A.T@rhs
# Penalise only excessive slopes. Keep previously flagged segments near their bound.
active=np.zeros(len(lim),bool)
for loop in range(6):
 v=C@N.ravel()
 active |= np.abs(v)>lim
 sel=active
 M=C[sel];y=np.clip(v[sel],-lim[sel],lim[sel])
 N=spsolve(normal+600*(M.T@M),base+600*M.T@y).reshape(O.shape)
# Horizontal pond, running track and landing surfaces.
N[region(-136,-8,248,384)]=16.72
N[region(312,352,264,288)]=19.1
for box in [(217,264,277,372),(265,333,280,360),(270,316,-278,-234),(-104,-72,-254,244),(240,360,-240,-231)]:
 m=region(*box);N[m]=O[m]
# Protect the full edges of the two approach ramps and the original opening
# at the stage. Retain the high northern landing at Dorm 13.
m=region(216,264,280,368)|region(272,320,-280,-232)
N[m]=O[m]
# North door sits on 5F. Level the landing under the green canopy,
# retaining the bank west of the building rather than through the door.
for x0,y0,t in [(424,-128,15.97),(424,-136,14.66),(424,-144,14.9),
 (432,-120,14.62),(432,-128,14.24),(432,-136,14.11),(432,-144,14.08),
 (440,-128,14.22),(440,-136,14.1),(440,-144,14.02)]:
 N[(X==x0)&(Y==y0)]=t
N=N.round(4)



# Model footprints are not reliable support polygons for open ground floors.
# Read whichever mesh the game displays. Intersect it just above its bearing plane;
# ONLY extend those individual wall/column contacts, never its bounding rectangle.
from hashlib import sha256
M={e['model']:e for e in json.loads((p.parent/'models.json').read_bytes())['models']}
gs={g['n'].split()[0]:g for g in w['groups']};blds={int(k):g for k,g in gs.items()if g.get('model')}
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
def move(v,j,h):v[j]=round(float(v[j]+h),6)
@lru_cache(None)
def delta(x,y):
 i=(x-d['x0'])/8;j=(y-d['y0'])/8;a=max(0,min(nx-2,int(i)));b=max(0,min(ny-2,int(j)));i-=a;j-=b
 return float(L[b,a]*(1-i-j)+L[b,a+1]*i+L[b+1,a]*j if i+j<=1 else L[b+1,a+1]*(i+j-1)+L[b+1,a]*(1-i)+L[b,a+1]*(1-j))
L=N-O
# Preserve multilevel entrances and the south court; do not lower suspended corridors.
fixed={9:0,10:0,11:0,13:0,21:1.16,24:0,26:-.57,37:0,39:0,48:0,54:0,132:0}
moveBy={};labels={};rows=[]
skirt=gs['15'];old=skirt['f'];F=[]
for f in old:
 x,y,h=f[1]
 # Existing stepped north/south sections and buried basement.
 if 199<x<265 and 280<y<373 and abs(h-19.1)<.1:continue
 elif 409<x<480 and -199<y<-116 and (h<17.2 or f[0]=='A76650'):
  for t in f[1:]:move(t,2,fixed[21])
  F.append(f)
for i,g in sorted(blds.items()):
 key=g['model'];z=g['z0'];tri=mesh(g)
 sec=sliceAt(tri,z+.0217)
 assert len(sec)
 xy=sh.get_coordinates(sh.segmentize(sh.linestrings(sec),1.0)).T
 a=H(*xy,N);prev=H(*xy,O)
 # Minimize the entry drop, permitting a shallow embed at the uphill edge.
 adj=round(float(a.max()-z-.065),5)
 # The garage is cut into the bank: seat its east entrance, not its rear wall.
 if i==97:adj=round(float(H(*g['door'],N)+.12-z),5)
 if i==133:adj=round(float(H(*g['door'],N)+.025-z),5)
 if i==134:adj=round(float(np.median(a)-z),5)
 if i==130:adj=round(float(a.max()-z),5)
 if i==12:adj=round(float(a.max()-z-.12),5)
 if i==58:adj=round(float(np.median(a)-z+.085),5)
 if i in fixed:adj=fixed[i]
 moveBy[i]=adj;labels[g['n'][4:]]=adj
 move(g,'z0',adj)
 w['terrainFit'][key]=round(w['terrainFit'].get(key,0)+adj,6)
 for v in g['b']+g['s']:move(v,3,adj)
 before=len(F)
 if i not in (11,21,54,132):
  # Merge pairs of collinear edges; split long edges at terrain scale.
  # Entire width of each small column is preserved.
  for cut in [z+.0217]+([tri[:,:,2].min()+.012] if i in [10,14,37,109,134] else []):
   lines=sliceAt(tri,cut)
   if not len(lines):continue
   curves=sh.line_merge(sh.multilinestrings(np.round(lines,5))).simplify(.001)
   segments=[]
   for l in sh.get_parts(curves):
    u=np.array(l.segmentize(3).coords) if l.length>.0001 else []
    if len(u)>1:segments.extend(np.stack([u[:-1],u[1:]],axis=1))
   if i in (13,36,49,51):
    # Preserve even sub-centimetre return corners on separate masonry piers.
    segments=[]
    for l in sh.segmentize(sh.linestrings(lines),3):
     u=np.array(l.coords);segments.extend(np.stack([u[:-1],u[1:]],axis=1))
   if not segments:continue
   v=np.array(segments);e=v.mean(1)
   terrain=np.minimum(np.min(H(v[:,:,0],v[:,:,1],N),axis=1),H(*e.T,N))
   top=round(float(cut+adj-(.0217 if cut==z+.0217 else .012)),6)
   for (u,b),h in zip(v,terrain):
    if h>top+.1 or np.max(abs(u-b))<.00001:continue
    bottom=round(float(min(h,top)-.48),5)
    x,y=map(float,u);q,r=map(float,b)
    # Retain the moulded brick jambs, without doubling the same vertical face.
    if i==13 and min(x,q)>=251.98 and (abs((y+r)/2-340.6)<.36 or abs((y+r)/2-348.4)<.36):
     if max(abs(y-r),abs(x-q))<.78:continue
     if max(abs(y-r),abs(x-q))>=.78 and min(x,q)>=252:continue
    F.append(['88877F' if top-h<1.45 else '918F84',[x,y,top],[q,r,top],[q,r,bottom],[x,y,bottom]])
 rows.append([i,g['n'][4:],key,len(xy[0]),z,z+adj,adj,min(prev),max(prev),min(a),max(a),len(F)-before])
skirt['f']=F
w['hakkaDeck'][2]+=moveBy[26]
# Rigid anchors (buildings, carried signs, artworks) vs terrain-draped objects.
for g in w['groups']:
 k=g['n'].split()[0]
 if g.get('model') or k in ('15','33','45','40','08','16','37','39'):continue
 if k=='25':
  for f in g['f']:
   for t in f[1:]:move(t,2,moveBy[87])
  continue
 if k=='21':
  for t in g['b']:move(t,3,moveBy[26])
  # The raised arcade includes a return outside the main wall footprint.
  for f in g['f']:
   for v in f[1:]:move(v,2,moveBy[26])
  continue
 if k=='22':
  g['f']=[f for f in g['f'] if f[0]!='87827B']
  for t in g['b']:move(t,3,moveBy[12])
  g['b']=[t for t in g['b'] if t[3]+t[6]/2>H(t[1],t[2],N)]
 if k=='44':
  art=g['n'][3:];dx=delta(*g['center'])
  if art=='坐雲飛想':continue
 for f in g['f']:
  for v in f[1:]:
   x,y,z=v;dz=delta(x,y)
   if k=='01' and f[0]=='449ea7':
    # Still-water faces are level. The separate watercourses keep their gradient.
    if x<0:dz=16.36-z
    elif x>300:dz=18.75-z
    elif x>200:dz=21.86-z
    else:dz=23.38-z
   elif k=='44' and not (art in ('為什麼','Cycle-90°「羽翼」')and f[0]in ('BEAE98','B9A994','B7A191','B39C89')):
    dz=delta(*min([(334,129),(339,128),(330,129),(337,132),(332,132)],key=lambda u:(u[0]-x)**2+(u[1]-y)**2)) if art=='大象五形' else dx
   move(v,2,dz)
 for t in g['b']+g['s']:
  x,y=t[1:3];dz=delta(x,y)
  if k=='07':
   dz=16.72-H(x,y) if x<0 else 19.1-H(x,y)
  if k=='43' and -211<y<-209:dz=moveBy[40]
  if k=='43' and y<-211 and len(t)==8 and t[6]>4 and t[2]>-226:
   # Provide a small buried footing below the pier on sloped paving.
   t[6]+=.32;dz-=.16
  if k=='44' and art not in ('漫步雲端','為什麼','坐聽．松風'):dz=dx
  move(t,3,dz)
for st in w['youBike']['stations']:
 for item in st['items']:move(item,3,delta(*item[1:3]))
for s in w['signs']:
 if len(s)>9:move(s,9,labels.get(s[0],delta(*s[1:3])))
 if s[0]=='男13舍':
  s[5:9]=[431.5,-138.8,432,-124];s[9]=14.16;w['refined'][s[0]]=.10
# Visual contact for the elevated passage between the two humanities wings.
# Paired beams and discrete piers keep the original east-west walk open.
support=[];paving=[]
def part(c,x,y,b,t,l,a):
 support.append([c,x,y,(b+t)/2,l,a,t-b,0])
ceiling=blds[54]['z0']-.26
for y in [113.83,119.2,129.39]:
 part('CCBFA9',258.15,y,ceiling-.33,ceiling+.06,16.45,.88)
 for x in [250.68,258.15,265.62]:
  h=float(H(x,y,N))
  part('897D6F',x,y,h-.35,h+.45,.88,.88)
  part('D8CCB9',x,y,h+.44,ceiling-.39,.67,.67)
  part('B5A998',x,y,ceiling-.56,ceiling-.36,.84,.84)
  part('EBE0CA',x,y,ceiling-.39,ceiling-.25,1.05,1.05)
  w['posts'].append([x,y,.47])
for x in [250.68,258.15,265.62]:
 part('D9CEB9',x,121.59,ceiling-.28,ceiling+.04,.67,16.88)
# A paved approach over the grade change at the north door of Dorm 13.
def rz(x,y):
 return max(float(H(x,y,N))+.065,14.23-.015*(y+139.56))
for i in range(6):
 x=429.54+1.35*i
 for j in range(5):
  y=-139.56+1.15*j
  paving.append(['C3B7A4' if j%2 else 'CBBFAC',*[[u,v,rz(u,v)] for u,v in [(x,y),(x+1.35,y),(x+1.35,y+1.15),(x,y+1.15)]]])
for x in (429.54,437.64):
 for j in range(5):
  y=-139.56+1.15*j
  paving.append(['8F8273',[x,y,rz(x,y)],[x,y+1.15,rz(x,y+1.15)],[x,y+1.15,13.25],[x,y,13.25]])
w['groups'].append(dict(n='46 文學館穿堂支柱與男十三舍門廊鋪面',b=support,s=[],f=paving))
d['h']=N.ravel().tolist()
w['verticalAudit']=1
tmp=p.with_suffix('.surface.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)


