import json,math,os
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('campusArt'):raise SystemExit()
D=w['dem']
def H(x,y):
 u=(x-D['x0'])/8;v=(y-D['y0'])/8;i=int(u);j=int(v);u-=i;v-=j
 h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
 return h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v)
def group(name):
 global B,S,F,G
 B=[];S=[];F=[]
 G=dict(n=name,b=B,s=S,f=F);w['groups'].append(G)
def block(c,x,y,z,l,b,h,a=0):B.append([c,x,y,z,l,b,h,a])
def ball(c,x,y,z,r,s,t):S.append([c,x,y,z,r,s,t])
def face(c,*pts):F.append([c,*[list(map(float,p))for p in pts]])
def post(x,y,r):w['posts'].append([x,y,r])
def sign(n,x,y,q,r,pitch=.12):
 w['signs'].append([n,x,y,0,2,x,y,q,r,H(x,y)])
 w['originalNames'].append(n);w['refined'][n]=pitch
def rect(c,x,X,y,Y,b=.043):
 face(c,*[[i,j,H(i,j)+b]for i,j in [(x,y),(X,y),(X,Y),(x,Y)]])
# Remove all collision points and panels from the former convex hull.
old=next(g for g in w['groups'] if g['n'].startswith('14 女'))
oldposts={(round(t[1],5),round(t[2],5),.25 if t[0]=='c9c3b6' else .35) for t in old['b']if t[0]=='c9c3b6' or t[4]==.45}
kept=[a for a in w['posts'] if (round(a[0],5),round(a[1],5),a[2])not in oldposts]
assert len(w['posts'])-len(kept)==len(oldposts)
w['posts']=kept;w['groups'].remove(old)
group('14 女一至四舍圍牆')
# Gray plinth, pierced concrete blocks, coping, pilasters and planting.
def fence(x,y,X,Y):
 L=math.hypot(X-x,Y-y);ang=math.atan2(Y-y,X-x);n=math.ceil(L/2.62);l=L/n
 for i in range(n):
  a=x+(X-x)*(i+.5)/n;b=y+(Y-y)*(i+.5)/n;z=H(a,b)
  def rail(c,u,h,s,d,k):block(c,a+u*math.cos(ang),b+u*math.sin(ang),z+h,s,d,k,ang)
  rail('A19D92',0,.47,l+.016,.23,1.28)
  rail('797A73',0,1.13,l,.26,.08)
  rail('A7A79B',0,1.39,l,.105,.052)
  rail('8E9087',0,1.67,l,.28,.135)
  for k in range(11):rail('B7B6AB',(k/10-.5)*l,1.38,.055,.126,.47)
  rail('96968D',-l/2,.79,.23,.31,1.97)
  for r in [-.36,0,.36]:post(a+l*r*math.cos(ang),b+l*r*math.sin(ang),.21)
  if y>-168 or x<-53:
   for u in [-.26,.25]:
    ball('50734A' if i%3 else '5A8046',a+l*u*math.cos(ang)+.41*math.sin(ang),b+l*u*math.sin(ang)-.41*math.cos(ang),z+1.72,.86,.54,.48)
for chain in [[(4,-163.3),(-51,-164),(-54,-167),(-54,-205),(-51,-209.1),(-22,-209.55),(13,-208.68),(59,-205),(63.72,-202),(63.72,-193.3)],[(63.72,-180.2),(63.72,-166),(60,-163.8),(11,-163.3)]]:
 for a,b in zip(chain,chain[1:]):fence(*a,*b)
for x in [4,11]:
 z=H(x,-163.3);block('A4A49D',x,-163.3,z+1.75,.54,.67,3.92);post(x,-163.3,.32)
block('CCC7B9',7.5,-163.3,H(7.5,-163.3)+3.58,7.55,.7,.46)
# East entry. Road edge is near x=65. The canopy stays entirely behind it.
for y in [-193.24,-190.95,-183.16,-180.28]:
 z=H(63.8,y);block('403D3C',63.83,y,z+1.5,.19,.21,3.29);post(63.83,y,.14)
block('3C3A38',63.54,-186.77,H(63.7,-186.77)+3.04,1.75,13.62,.18)
block('4F4440',64.05,-187.16,H(64,-187)+2.69,.24,6.23,.65)
for y in [-192.06,-181.78]:
 block('ACAA9C',63.6,y,H(63.6,y)+.48,.28,2.73,1.1)
 for j in range(8):block('B1AD9F',63.6,y-1.17+j*.33,H(63.6,y)+1.63,.17,.085,1.27)
 for j in range(4):block('999789',63.6,y,H(63.6,y)+1.14+j*.33,.17,2.7,.075)
fence_boxes=B
sign('女一至四舍東門',63.6,-186.8,68.9,-179.9,.0)
group('43 國際學舍南側拱門')
# Distinct concrete arches, inset red brick piers, broad shoulders and narrow curved openings.
def arch(x,y,angle=0):
 z=H(x,y);a=math.cos(angle);b=math.sin(angle)
 def pt(u,v,h):return [x+u*a-v*b,y+u*b+v*a,z+h]
 def part(c,u,v,h,l,d,k):block(c,*pt(u,v,h),l,d,k,angle)
 for s in [-1,1]:
  part('96928D',s*1.02,0,1.84,1.04,.59,4.22)
  part('A09C93',s*.81,0,4.26,.62,.6,1.21)
  part('A14D37',s*.873,-.011,1.4,.754,.637,3.18)
  for j in range(1,18):part('7B483A',s*.872,-.331,j*.166,.749,.016,.013)
  for j in [3.03,3.86]:part('706E69',s*1.02,-.301,j,1.035,.012,.017)
  post(*pt(s*1.02,0,0)[:2],.48)
 part('96948C',0,0,4.53,1.12,.59,.67)
 for i in range(16):
  p,q=math.pi*i/16,math.pi*(i+1)/16
  u,h=.501*math.cos(p),3.72+.5*math.sin(p);v,k=.501*math.cos(q),3.72+.5*math.sin(q)
  for d in [-.299,.299]:face('97938D',pt(u,d,h),pt(v,d,k),pt(v,d,4.26),pt(u,d,4.26))
  face('75726F',pt(u,-.3,h),pt(u,.3,h),pt(v,.3,k),pt(v,-.3,k))
for x in [225,230.4,235.8,241.2,246.6,252,257.4,262.8,266.45,273.6,279]:
 arch(x,-216.5 if x<265 else -218.65)
arch(220,-219,.69);arch(217.1,-224,1.23)
for i in range(32):
 for j in range(9):
  x=216+2*i;y=-232.4+1.78*j
  if x>=268 and x<272:continue
  if x>=268 and j==8:continue
  rect(['B39E8B','BBA591','B9A696'][(i+2*j)%3],x,x+2,y,y+1.78,.055)
for x in [219,225,230.4,235.8,241.2,246.6,252,257.4,262.8,273.6,279]:
 for j in range(8):
  y=-232.4+j*1.78
  for dx in [-.29,0,.29]:rect('915548',x+dx-.078,x+dx+.078,y,y+1.78,.084)
# Recessed plum panels and ivory window surrounds along the south-facing wing.
for i in range(10):
 x=236.5+3.31*i;y=-209.68
 block('E2D8C2',x,y,33.24,3.32,.87,12.45)
 for j in range(3):
  z=29.3+4*j
  block('714447',x,y-.47,z,2.91,.14,3.53)
  block('D9D1BC',x,y-.55,z,1.86,.18,3.52)
  block('52656B',x,y-.65,z+.23,1.63,.09,1.77)
  block('F2EDDE',x,y-.707,z+.23,.065,.045,1.77)
  block('F2EDDE',x,y-.708,z+.69,1.64,.045,.065)
  block('A9AEA9',x-1.21,y-.77,z-.23,.74,.51,.56)
  block('5A6061',x-1.21,y-1.04,z-.23,.55,.04,.37)
for x in [232.9,241.9,260.2,275.7]:
 for j in range(4):ball('477343',x+j*.42,-216.9,H(x,-216.9)+.45,.52,.52,.59)
for x,y in [(226.4,-221.5),(239.6,-221.8),(258.5,-221.3),(274.9,-222)]:
 z=H(x,y)
 rect('827A61',x-.72,x+.72,y-.72,y+.72,.105)
 block('654B39',x,y,z+3.1,.44,.44,6.42,.16)
 for dx,dy,k in [(0,0,8.6),(-1.73,.56,7.81),(1.3,-.9,7.18)]:
  ball('356345' if dx else '4D7946',x+dx,y+dy,z+k,3.13,3.09,2.69)
 post(x,y,.32)
sign('國際學舍南側拱門',249,-216.5,249,-230.7,.088)
s=next(s for s in w['signs']if s[0]=='志道樓');s[5:9]=[180,-253,181.5,-234.8];w['refined'][s[0]]=.16
if s[0]not in w['originalNames']:w['originalNames'].append(s[0])
next(g for g in w['groups']if g.get('model')=='osm-268561418')['h']=10.07

w['collision'].append(dict(p=[[235,-210.4],[267.9,-210.4],[267.9,-209.2],[235,-209.2],[235,-210.4]],holes=[]))
w['campusArt']=[]
def work(n,x,y,q,r,pitch):
 global X,Y,Z
 X=x;Y=y;Z=H(x,y)
 group('44 '+n);G['center']=[x,y]
 w['campusArt'].append([n,x,y])
 sign('公共藝術｜'+n,x,y,q,r,pitch)
def P(u,v,h):return np.array([X+u,Y+v,Z+h])
def unit(v):return v/np.linalg.norm(v)
def tube(c,pts,r,N=10,holes=False):
 A=np.array(pts);U=None
 for i,p0 in enumerate(A):
  t=unit(A[min(len(A)-1,i+1)]-A[max(0,i-1)])
  if U is None:U=np.eye(3)[abs(t).argmin()]
  V=unit(np.cross(t,U));U=np.cross(V,t)
  rad=r[i] if isinstance(r,list) else r
  ring=[p0+rad*(U*math.cos(a)+V*math.sin(a))for a in np.arange(N)*math.tau/N]
  if i:
   for j in range(N):
    if holes and i%2 and j%2:continue
    face(c if type(c)==str else c[j%len(c)],last[j-1],last[j],ring[j],ring[j-1])
  else:face(c if type(c)==str else c[0],*ring[::-1])
  last=ring
 face(c if type(c)==str else c[0],*last)
def pole(c,a,b,r,N=10):tube(c,[P(*a),P(*b)],r,N)
silver=['ACB9C0','D4DADD','F4F4EB','CCD3D4','87979F','75878C','BECAD1','D7DBDD','A4B1B8','83939A']
work('蘊．行',162,2,163,-7,.21)
Z+=.38
pole(silver,(0,0,-.52),(0,0,4.35),.132)
pole(silver,(-.13,-.24,4.27),(.42,.36,4.5),.24)
tube(silver,[P(.41+.88*math.cos(a),.39-.22*math.cos(a),4.58+.88*math.sin(a))for a in np.linspace(0,math.tau,57)],.119,10);post(X,Y,.21)
work('漫步雲端',192,-172,190,-181,-.09)
for i,(x,y) in enumerate([(192,-172),(185,-173),(177,-162),(196,-165),(181,-170),(200,-172),(190,-158),(180,-150),(204,-159),(183,-181),(148,-158),(145,-165),(150,-176),(141,-173)]):
 if any(Point(x,y).distance(Polygon(c['p']))<1 for c in w['collision'])or min(math.hypot(x-a,y-b)-r for a,b,r in w['posts'])<1:continue
 l=[.8,.6,.4][i%3];h=[.5,.45,.4][i%3]
 for u,v,k in [(-.48,0,.7),(.36,.04,.85),(-.08,-.18,1),(.06,.29,.78)]:
  ball('F6F4ED',x+l*u,y+l*v,H(x,y)+h*.28,l*.53,l*.45,h*(k-.28))
 post(x,y,l*.78)
work('為什麼',-417,-90,-410,-97,.16)
for i in range(5):
 for j in range(10):rect('BEAE98' if (i+j)%2 else 'B9A994',-422+2*i,-420+2*i,-100+2*j,-98+2*j,.042)
tube('62696E',[P(0,0,-.2),P(0,0,1.96)],[.94,.55],32)
tube(['B6B1A6','D5D1C6'],[P(0,0,h)for h in [1.96,2.6,3.87]],[.55,.45,.4],48)
tube(silver,[P(0,0,h)for h in [3.86,4.34,4.9,5.25,5.54,5.78,5.95,6]],[.41,.53,.74,.76,.68,.51,.27,.024],30);post(X,Y,.89)
def bench(x,y,l,c,h):
 z=H(x,y)
 block(c,x,y,z+h-.065,l,.63,.13)
 for d in [-1,1]:block(c,x+d*(l/2-.08),y,z+.14,.16,.63,.54)
 for u in np.linspace(-l/2+.3,l/2-.3,math.ceil(l/.7)):post(x+u,y,.32)
bench(-416,-97,4,'8C8780',.45)
for j in range(8):
 x=-417+j*.5;y=-82+.34*math.cos(j*.8)
 block('908E86',x,y,H(x,y)+.94,.465,.36,2.32,.4*math.sin(j*.8));post(x,y,.23)
work('坐聽．松風',-72,-189,-74,-200,.18)
bench(-73.6,-190,3.77,'824E37',.48);bench(173,2,2.44,'807866',.45)
sign('公共藝術｜坐聽．松風（圖書館）',173,2,172,-3,-.17)
tube(['865139','6C3926','AB7052'],[P(0,0,-.28),P(.1,0,4),P(-.26,0,6.1),P(0,0,7.63)],[.21,.13,.07,.018],3);post(X,Y,.22)
for u,h in [(-.95,5.7),(.88,6.6),(-.83,7.27),(.69,5.12)]:
 u0=float(np.interp(h-1.34,[-.28,4,6.1,7.63],[0,.1,-.26,0]))
 pole('754731',(u0,0,h-1.34),(u,.14,h),[.081,.022],4)
 pole('A76446',(u*.65+u0*.35,.091,h-.47),(u*.62,.17,h+.22),[.045,.012],4)
work('坐雲飛想',299,298,299,289,.025)
for i in range(78):
 a=i*2.4;t=2*i/77-1;r=.51*math.sqrt(1-t*t)
 ball('C7C9C3' if i%3 else 'A4ADAC',306.49+r*math.cos(a),298.48+r*math.sin(a),20.737+.54*t,.102,.102,.13)
for x in [293.7,305]:
 for j in range(5):ball('F3F0E9',x+(j-2)*.38,298.5,20.32,.35,.23,.36-.08*abs(j-2))
work('Cycle-90°「羽翼」',-336,31,-332,25,.16)
for i in range(7):
 for j in range(7):rect('B7A191' if i%2 else 'B39C89',-343+2*i,-341+2*i,24+2*j,26+2*j,.044)
pole('999686',(0,0,-.23),(0,0,.18),2.12,38)
pole('71934D',(0,0,.18),(0,0,.2),1.96,38)
pole(silver,(0,0,-.2),(0,0,4.18),.083);post(X,Y,.16)
for d in [-1,1]:
 pole(silver,(0,0,3.95),(d*.89,d*.18,4.52),.049)
 pole(silver,(d*.89+.34,d*.18,3.92),(d*.89-.52,d*.18,5.88 if d<0 else 5.55),.114)
work('太極拱門',153,156,149,145,.075)
pole('958777',(0,0,-.35),(0,0,.24),3.41,52)
def rock(rings):
 colors=['806E58','6B5A48','8C785C','50463D','998266','54493A','71604E','A59171']
 for i,(u,v,z,a,b,t) in enumerate(rings):
  ring=[P(u+a*math.cos(j*.785398+t),v+b*math.sin(j*.785398+t),z+.12*math.sin(j*2.356)*i)for j in range(8)]
  if i:
   for j in range(8):
    face(colors[j],last[j-1],last[j],ring[j]);face(colors[(j+2)%8],last[j-1],ring[j],ring[j-1])
  last=ring
 face('A79878',*last)
rock([(-1.47,0,.2,1,1.2,.1),(-1.97,0,1.51,1.08,1.54,.36),(-1.77,.12,2.85,1.22,1.3,0),(-1.32,.24,3.32,1,1.15,.21)])
rock([(1.7,.1,.2,.8,1.14,.19),(2,0,1,1.06,1.4,0),(1.68,.07,2.69,1.27,1.46,.1),(1,.16,3.65,1.47,1.18,.23)])
rock([(-.15,-.17,2.35,1.85,1.19,.1),(.18,-.2,3.34,2.43,1.5,.14),(.26,.02,3.9,1.68,1.18,.12)])
rock([(-2,-1.1,1.55,.44,.64,0),(-1.89,-1.01,2.15,.85,.81,.3),(-1.65,-1,2.46,.72,.64,.18)])
for u in [-1.86,1.8]:post(X+u,Y,1.18)
work('DNA交響曲',62,362,58,356,.06)
pole('867F72',(0,0,-.25),(0,0,.54),[1.21,.97],4);post(X,Y,.8)
def spiral(t,d):return P(d*.679*math.cos(t*math.tau*1.55),d*.679*math.sin(t*math.tau*1.55),.54+3.6*t)
for d in [-1,1]:
 tube(silver,[spiral(t,d)for t in np.linspace(0,1,94)],.079)
for t in np.linspace(0,1,24):tube('DADCD8',[spiral(t,-1),spiral(t,1)],.027,6)
work('大象五形',334,129,332,120,-.075)
for i,(x,y,l,h) in enumerate([(334,129,1.65,1.72),(339,128,2,1.02),(330,129,1.82,1),(337,132,1.58,.8),(332,132,1.31,.68)]):
 pts=[];rs=[]
 for t in np.linspace(0,1,37):
  if i==0:u=.32-.67*math.sin(t*2);k=.26+1.4*t**1.6;r=.042+.4*(1-t)**1.8
  elif i in [1,2]:u=l*.36*math.cos(math.pi*t);k=.72*h*math.sin(math.pi*t);r=.28+.14*math.cos(math.pi*t)
  else:u=(t-.5)*l*.66;k=.13+.25*math.sin(t*math.pi);r=.03+(h-.41)*math.sin(t*math.pi)**.48
  pts.append([x+u,y+.16*math.sin(t*math.pi),H(x,y)+k]);rs.append(r)
 tube(silver,pts,rs,24,True);post(x,y,.61)
assert len(w['campusArt'])==9
tmp=p.with_suffix('.art.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)
print('Campus art',len(w['campusArt']))

