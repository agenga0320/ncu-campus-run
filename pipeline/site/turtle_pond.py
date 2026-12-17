# Local frame from NLSC PHOTO2, west to east. Metres. Walk and flat exports
# use the same water plane relative to the reference grade.
import random
rng=random.Random(7441)
angle=-.033
ca,sa=cos(angle),sin(angle)
L=7.90
def loc(x,y):return (332.84+ca*x-sa*y,279.84+sa*x+ca*y)
def P(x,y,z):return (*loc(x,y),z)
def hp(x,y):return H(*loc(x,y))
def edgePoint(i,r,t):
 if i==0:return (L+r*cos(pi*(t-.5)),r*sin(pi*(t-.5)))
 if i==1:return (L*(1-2*t),r)
 if i==2:return (-L+r*cos(pi*(t+.5)),r*sin(pi*(t+.5)))
 return (L*(2*t-1),-r)
def ringPts(r):
 return [loc(*edgePoint(i,r,j/n)) for i in range(4)for n in [64 if i%2==0 else 32] for j in range(n)]
def band(k,i,a,b,l,h,z,Z,c):
 face(k,[P(*edgePoint(i,r,t),s)for t,r,s in [(a,l,z),(a,h,Z),(b,h,Z),(b,l,z)]],c,ref=19.1)
def Cb(x,y,z,l,w,h,c,k='plain',a=0):
 cube(k,*P(x,y,z),l,w,h,c,a+angle,ref=19.10)
def rod(p1,p2,r,c,k='plain',n=7):
 tube(k,P(*p1),P(*p2),r,c,n,ref=19.10)
def orb(x,y,z,l,b,h,c,n=8,k='plain'):
 ball(k,*P(x,y,z),l,b,h,c,n,ref=19.10)
def poly(k,ps,c):
 face(k,[P(*v)for v in ps],c,ref=19.10)
def tint(c,m):
 return ''.join('%02X'%min(255,max(0,int(x*m)))for x in bytes.fromhex(c))
# The original coarse pond is the only water body in this footprint.
for tag in [('water','pool'),('terrain','block'),('terrain','edge'),('paving','piazza')]:
 a=np.asarray(mesh[tag]).reshape(-1,3,9)
 xx,yy=a[:,:,:2].mean(1).T
 mask=(xx>312.55)&(xx<353)&(yy>267.5)&(yy<292.25)
 mesh[tag]=list(a[~mask].reshape(-1,9))
# Alternating bands of radial grey and brown pavers with recessed mortar.
section='paving'
for i in range(4):
 def course(a,b,r,R,lift,c):
  pts=[]
  for t,d in [(a,r),(a,R),(b,R),(b,r)]:
   u,v=loc(*edgePoint(i,d,t))
   pts.append((u,v,H(u,v)+lift))
  face('stone',pts,c)
 for j in range(96):course(j/96,(j+1)/96,8.04,11.86,.104,'5F5C5C')
 for row in range(16):
  r=8.16+.23*row
  count=round((pi*(r+.11) if i%2==0 else 2*L)/.288)
  for j in range(count):
   a=(j+.022)/count;b=(j+.978)/count
   color=('FCF8F0' if row in (4,10,15) and (j//3)%3!=1 else rng.choice(['968A84','867E79','958E8A','A59A8C','B9AFA2','B2A99F','B6A99F','A09691']))
   course(a,b,r+.006,r+.224,.116,tint(color,rng.uniform(.91,1.07)))
# Raised pale stone, narrow drip line, separate chamfer, staggered coping joints.
section='turtleCoping'
for i in range(4):
 n=30 if i%2==0 else 18
 for j in range(n):
  a=j/n;b=(j+1)/n
  for l,h,z,Z,c in [(7.60,7.60,19.29,19.78,'B4BAAE'),(8.155,8.155,18.68,19.58,'A3AAA9'),(8.155,8.23,19.58,19.615,'898F92'),(8.23,8.23,19.615,19.77,'A4ABAC'),(7.6,8.23,19.77,19.77,'A0A6A4')]:
   band('marble',i,a,b,l,h,z,Z,c)
  a+=.004/n;b-=.004/n
  for l,h,z,Z,c in [(8.235,8.235,19.622,19.788,'D8DDE0'),(8.235,8.211,19.788,19.811,'F8FCFB'),(7.597,8.211,19.811,19.811,'F5F8F8'),(7.575,7.597,19.787,19.811,'DEE7E9'),(7.575,7.575,19.61,19.787,'D9DFDB')]:
   band('marble',i,a,b,l,h,z,Z,tint(c,rng.uniform(.968,1.04)))
# Horizontal water with a shallow colour transition and fine ripples.
waterZ=19.492
section='turtleWater'
for i in range(4):
 for j in range(48):
  for k in range(7):
   a=j/48;b=(j+1)/48
   u=k/7;v=(k+1)/7
   if i%2==0 and not k:
    poly('plain',[(L*(1-i),0,waterZ),(*edgePoint(i,v*7.66,a),waterZ),(*edgePoint(i,v*7.66,b),waterZ)],'718853')
   else:band('plain',i,a,b,u*7.66,v*7.66,waterZ,waterZ,tint('758954',1+.054*u+.026*sin(19*a+i)+rng.uniform(-.024,.024)))
# South tiled pump enclosure and two bent service pipes.
section='turtleCoping'
Cb(0,-7.05,19.48,4.68,1.69,.51,'B5B9AB','marble')
Cb(0,-7.05,19.745,4.72,1.71,.062,'DBD4BF','marble')
for i in range(33):Cb(-2.345+i*.1465,-6.20,19.61,.008,.012,.235,'D9DFC9')
for i in range(4):Cb(0,-6.20,19.505+.066*i,4.69,.012,.008,'D9DFC9')
for dx in [-1.49,0,1.49]:
 Cb(dx,-7,19.783,1.32,1.03,.022,'706A59')
 for j in range(12):Cb(dx-.60+.109*j,-7,19.8,.08,.96,.023,'AA9278')
for x in [1.5,1.82]:
 pts=[(x,-5.93,19.42)]+[(x,-6.13+.2*cos(t),19.625+.2*sin(t))for t in np.linspace(0,pi/2,8)]+[(x,-6.36,19.825)]
 for a,b in zip(pts,pts[1:]):rod(a,b,.033,'A6B7AE')
# Two low igneous stone piles. Randomness is fixed across all exports.
section='turtleRocks'
def rock(x,y,z,l,b,h):
 color=rng.choice(['A59D96','9D9286','B6B1AE','BFB2A6','958E8A'])
 n=8
 last=None
 for lev,scale in [(-.65,.7),(-.21,1),(.36,.89),(.72,.56)]:
  t=[]
  for i in range(n):
   a=(i+rng.uniform(-.16,.16))*2*pi/n
   size=scale*rng.uniform(.87,1.16)
   t.append((x+cos(a)*l*size,y+sin(a)*b*size,z+h*(lev+rng.uniform(-.13,.13))))
  if last:
   for j in range(n):
    c=tint(color,rng.uniform(.82,1.19))
    poly('stone',[last[j-1],last[j],t[j]],c)
    poly('stone',[last[j-1],t[j],t[j-1]],tint(c,1.05))
  last=t
 for j in range(n):poly('stone',[t[j-1],t[j],(x-.06*l,y,z+.85*h)],tint(color,1.17))
for sx in [-7.95,7.92]:
 for j in range(12):
  t=j*pi/6
  rock(sx+1.05*cos(t),.96*sin(t),19.51,.49,.39,.24)
 for a,b,z,l,m,h in [(0,0,19.73,1.02,.85,.65),(-.35,.12,20.16,.61,.62,.5),(.47,-.16,20.04,.55,.59,.44),(.02,.09,20.54,.41,.44,.38),(-.035,.13,20.86,.245,.225,.185)]:
  rock(sx+a,b,z,l,m,h)


# Match basking turtles to actual stone triangles, not a nominal pile height.
from shapely import Point
stones=np.asarray(mesh['turtleRocks','stone']).reshape(-1,3,9)
def topRock(x,y):
 pt=np.array(loc(x,y))
 levels=[]
 for tri in stones:
  a,b,c=tri[:,:3]
  if max(abs(a[0]-pt[0]),abs(a[1]-pt[1]))>2.1:continue
  m=np.stack([b[:2]-a[:2],c[:2]-a[:2]],axis=1)
  if abs(np.linalg.det(m))<1e-8:continue
  t,u=np.linalg.solve(m,pt-a[:2])
  if t>=0 and u>=0 and t+u<=1:levels.append(a[2]+(b[2]-a[2])*t+(c[2]-a[2])*u)
 return max([waterZ]+levels)
section='turtleWildlife'
def turtle(x,y,rot,s,swim=False):
 z=waterZ-.027 if swim else topRock(x,y)+s*.014
 f,g=cos(rot),sin(rot)
 def at(a,b,h):return (x+s*(a*f-b*g),y+s*(a*g+b*f),z+s*h)
 def pt(a,b,h,r,c,n=6):orb(*at(a,b,h),s*r,s*r,s*r,c,n)
 for j in (-1,1):
  for k in [-1,1]:
   rod(at(.071*j,k*.07,0),at(.11*j,k*.139,-.025),(.029*s,.021*s),'404E32')
  pt(.208,j*.036,.078,.013,'B5512E')
  pt(.231,j*.03,.088,.009,'181F15')
 rod(at(.09,0,.013),at(.216,0,.075),(.041*s,.033*s),'6D793D',n=9)
 pt(.219,0,.077,.041,'657341',9)
 rod(at(-.12,0,.012),at(-.20,0,-.023),(.024*s,.002*s),'3B4833')
 rings=[]
 for d,h in [(1,-.005),(1.01,.013),(.89,.042),(.53,.082),(.21,.098)]:
  rings.append([at(.163*d*cos(a),.124*d*sin(a),h)for a in np.arange(14)*pi/7])
 for i,rr in enumerate(rings[1:]):
  for j in range(14):
   col=tint(['A99D58','343C22','53542B','41482E'][i],rng.uniform(.78,1.17))
   poly('plain',[rings[i][j-1],rings[i][j],rr[j],rr[j-1]],col)
 poly('plain',rings[-1],'685B37')
 poly('plain',rings[0][::-1],'A09262')
for sx in [-7.95,7.92]:
 for i in [0,2,4,6,7,8,9,10,11]:
  t=i*pi/6
  turtle(sx+1.08*cos(t),.97*sin(t),t+rng.uniform(-1.25,1.25),rng.uniform(.72,1.14))
for x,y,a in [(-12.7,1.2,2.2),(-10.2,-1.1,-2),(5.5,1,1.7),(9,-2.7,3.25),(-2,-4.9,1.6),(2.4,5.7,-.5)]:
 turtle(x,y,a,.95,True)
 for r in [.24,.39,.59]:
  t=rng.random()*2*pi
  for j in range(12):
   poly('plain',[(x+d*cos(u),y+d*.81*sin(u),waterZ+.004)for d,u in [(r,t),(r+.011,t),(r+.011,t+.18),(r,t+.18)]],'B3BC89')
   t+=.18
# Furniture footprints in the same frame as the paving.
fixtures=[]
def block(x,y,l,w,a=0):
 corners=[loc(x+i*cos(a)-j*sin(a),y+i*sin(a)+j*cos(a)) for i,j in [(-l/2,-w/2),(l/2,-w/2),(l/2,w/2),(-l/2,w/2)]]
 fixtures.append([list(v)for v in corners+corners[:1]])
section='turtleGarden'
def pot(x,y):
 z=hp(x,y)+.025
 block(x,y,.72,.72)
 for r,Rd,h,Hd,c in [(.36,.37,0,.12,'5B7361'),(.26,.215,.12,.23,'325F55'),(.215,.40,.23,.55,'396B5B'),(.41,.42,.55,.61,'779A79'),(.38,.35,.61,.76,'396456'),(.39,.41,.76,.81,'6B9985'),(.34,.34,.81,.83,'443F2F')]:
  rod((x,y,z+h),(x,y,z+Hd),(r,Rd),c,n=14)
 for j in range(12):
  t=j*pi/6
  orb(x+.381*cos(t),y+.381*sin(t),z+.52,.044,.045,.053,'95AF79',5)
 orb(x,y,z+1.03,.415,.415,.39,'5F782E',10)
 for j in range(19):
  t=j*pi*.764;h=j*.017
  r=(.35**2-h**2)**.5
  orb(x+r*cos(t),y+r*sin(t),z+1.01+h,.14,.14,.129,rng.choice(['7D982E','93A733','607F27','859F37']),5)
def seat(x,y,a):
 z=hp(x,y)+.08
 block(x,y,2.15,.53,a)
 for s in (-.77,.77):Cb(x+s*cos(a),y+s*sin(a),z+.13,.24,.43,.49,'C1C0B8','marble',a)
 Cb(x,y,z+.408,2.14,.53,.135,'ECECE1','marble',a)
def lantern(x,y):
 z=hp(x,y)
 block(x,y,.32,.32)
 for h,l,r,Rd in [(-.05,.24,.176,.15),(.24,.44,.124,.096),(.44,2.84,.055,.037),(2.84,2.99,.062,.15)]:
  rod((x,y,z+h),(x,y,z+l),(r,Rd),'404537')
 orb(x,y,z+3.12,.157,.157,.192,'FDEBC2')
 rod((x,y,z+3.29),(x,y,z+3.39),(.21,.041),'37382E')
 for i in range(4):
  t=i*pi/2
  u=x+.132*cos(t);v=y+.132*sin(t)
  rod((u,v,z+2.98),(u,v,z+3.3),.014,'3B3E34')
for pos in [(-9.5,-12.33),(-2.3,-12.33),(4.4,-12.33),(9.9,-12.23),(4.9,12.42),(11.6,11.65),(-16.35,-9.18),(-17.8,7.8)]:pot(*pos)
for args in [(-6,-12.25,0),(2.04,-12.25,0),(7.36,-12.25,0),(8.27,12.39,0),(-18.09,-6.75,-1.01)]:seat(*args)
for args in [(-11.1,-12.11),(12.1,-11.38),(13.2,11.42),(2.61,12.54)]:lantern(*args)
# Twin vine-covered frames and fan-shaped travellers' palms, flanking the east approach.
def palm(x,y,d):
 z=hp(x,y)
 block(x,y,.75,.86)
 rod((x,y,z-.17),(x,y,z+1.65),(.31,.17),'816642')
 for i in range(-7,8):
  t=i*.151
  u,v=sin(t),cos(t)
  p=np.array([x,y,z+1.12])
  direct=np.array([u*cos(d),u*sin(d),v]);lat=np.array([-sin(d),cos(d),0])
  wide=np.array([v*cos(d),v*sin(d),-u])
  base=p+direct*(1.17+.51*v)+lat*rng.uniform(-.24,.24)
  rod(tuple(p),tuple(base),(.072,.048),rng.choice(['B6964F','7D984E','83954D']))
  span=1.81+rng.random()*.74
  old=None
  for j in range(9):
   f=j/8
   m=base+direct*f*span+np.array([0,0,-.54*f**3])+lat*.24*sin(f*pi+i)
   width=(.20+.06*v)*sin(f*pi)**.56+.01
   w1=wide*width+lat*width*.7
   if j in [4,7] and i%3==0:w1*=.54
   row=[m-w1,m+.08*lat,m+w1]
   if old:
    for k in [0,1]:poly('plain',[old[k],old[k+1],row[k+1],row[k]],['416532','649133','3E793B','82A349'][(k+i)%4])
   old=row
def pergola(x,y):
 z=hp(x,y)
 for i in [-1,1]:
  for j in [-1,1]:
   a=x+1.66*i;b=y+.79*j
   block(a,b,.14,.14)
   Cb(a,b,z+1.26,.135,.135,2.81,'74523C')
   Cb(a,b,z+2.44,.21,.21,.15,'AD8658')
  Cb(x,y+i*.79,z+2.64,4.39,.17,.21,'74513C')
 for j in range(-6,7):Cb(x+j*.337,y,z+2.81,.108,2.42,.159,'A67C51')
 for j in range(68):
  a=x+rng.uniform(-2.11,2.11);b=y+rng.uniform(-1.06,1.06);h=z+2.96+rng.uniform(-.17,.14)
  orb(a,b,h,.49,.396,.27,rng.choice(['446B29','54782E','679033','456429']),5)
  if j%2==0:orb(a,b,h+.21,.13,.145,.115,'CC6750',5)
  if abs(b-y)>.85:
   orb(a,b,h-.18,.21,.18,.42,'43662B',5)
for s in [-1,1]:
 palm(16.38,9.98*s,1.45 if s>0 else 1.73)
 pergola(19.47,7.44*s)


# Blossom trees beside the paths. Keep headroom below the branches.
def blossom(x,y):
 z=hp(x,y)
 block(x,y,.39,.39)
 rod((x,y,z-.1),(x+.10,y,z+2.55),(.142,.091),'705441')
 for i in range(7):
  a=i*2.399
  p=x+.1,y,z+1.67+.098*i
  q=x+.8*cos(a),y+.8*sin(a),z+3.01+.13*i
  rod(p,q,(.066,.032),'624536')
  for j in [-1,1]:
   l=a+j*.62
   b=q[0]+cos(l)*.58,q[1]+sin(l)*.58,q[2]+.96
   rod(q,b,(.033,.012),'735044')
   for m in range(4):
    t=rng.random()*6.28;r=rng.uniform(.17,.62)
    c=rng.choice(['AE4557','BD5365','D05763','CB6A73','E78082','97474E'])
    orb(b[0]+cos(t)*r,b[1]+sin(t)*r,b[2]+rng.uniform(-.44,.43),.55,.47,.53,c,6)
for p in [(14.1,-10.74),(14.1,10.37),(-17.84,-9.05)]:blossom(*p)
# Individual bicycle hoops, tyres, spokes, frames and baskets. They sit
# along the forecourt margins shown in the accommodation office views.
def bike(x,y,theta,body):
 z=hp(x,y)+.047
 def at(i,j,k):return (x+i*cos(theta)-j*sin(theta),y+i*sin(theta)+j*cos(theta),z+k)
 def bar(a,b,r,c):rod(at(*a),at(*b),r,c,n=5)
 for e in [-.517,.517]:
  for i in range(16):
   a=i*pi/8;b=a+pi/8
   def edge(t):return (e+.316*cos(t),0,.337+.316*sin(t))
   bar(edge(a),edge(b),.023,'292D2B')
   if i%2==0:bar((e,0,.337),edge(a),.005,'B4B7B0')
 for i,j in [((-.517,0,.337),(-.15,0,.81)),((-.517,0,.337),(-.018,0,.29)),((-.15,0,.81),(-.018,0,.29)),((-.15,0,.75),(.402,0,.81)),((-.018,0,.29),(.402,0,.81)),((.517,0,.337),(.362,0,1.035))]:bar(i,j,.024,body)
 bar((.36,-.252,1.035),(.36,.252,1.035),.022,'3D423E')
 bar((-.15,0,.8),(-.18,0,.92),.018,'A49F8E')
 Cb(*at(-.165,0,.93),.246,.165,.065,'453936',a=theta)
 Cb(*at(.62,0,.756),.265,.325,.056,'383D3A',a=theta)
 for i in [-1,1]:
  for j in [-1,1]:bar((.62+i*.13,j*.16,.75),(.62+i*.16,j*.18,.96),.012,'535852')
  bar((.46,i*.18,.96),(.78,i*.18,.96),.014,'525650')
  bar((.62+i*.16,-.18,.96),(.62+i*.16,.18,.96),.014,'525650')
 bar((0,0,.3),(-.18,-.18,-.02),.013,'48483F')
for side in [-1,1]:
 for j in range(4):
  x=(20.35 if side>0 else 19.98)+.04*cos(j);y=side*(3.65+.69*j)
  t=side*.085+pi*(side==1)+rng.uniform(-.057,.057)
  Cb(x,y,hp(x,y)-.065,1.91,.692,.244,'C1B5A5','marble')
  bike(x,y,t,['7E3735','D2BDA3','376688','376457'][j])
  block(x,y,1.7,.46,t)




