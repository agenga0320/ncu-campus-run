"""Recessed court, split levels and diagonal entrance. Run site/build.py after this patch.
Reference frame: NLSC TOPO01K_H27 ground outline and stair direction, SHSD
and gm02/03/04/09 for detailing. Heights and tread counts are visual estimates.
"""
import json, math, os
from pathlib import Path
from shapely import box, Polygon, constrained_delaunay_triangles
from math import hypot, cos, sin, atan2

p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('dorm11Forecourt'):raise SystemExit()
G={g['n'].split()[0]:g for g in w['groups'] if not g.get('id')}
g=G['40']
g.update(f=[],b=[],s=[])
old={(275.75,-254.16),(296.9,-253.06),(283.98,-243.2),(295.72,-243.2),
     (274.02,-243.2),(274.02,-258.1),(274.02,-259.85),(301.54,-243.2)}
remain=[c for c in w['collision'] if tuple(round(i,3) for i in c['p'][0]) not in old]
assert len(remain)==len(w['collision'])-8
w['collision']=remain
w['posts']=[i for i in w['posts'] if not (i[0] in (284.13,295.87) and -252<i[1]<-248 and i[2]==.2)]
G['46']['f']=[f for f in G['46']['f'] if not all(273.9<x<294.1 and -262<y<-258 for x,y,z in f[1:])]
D=w['dem']
def H(x,y):
    a=(x-D['x0'])/8;b=(y-D['y0'])/8;i=int(a);j=int(b);a-=i;b-=j
    z=lambda u,v:D['h'][(j+v)*D['nx']+i+u]
    if a+b<=1:return z(0,0)*(1-a-b)+z(1,0)*a+z(0,1)*b
    return z(1,1)*(a+b-1)+z(1,0)*(1-b)+z(0,1)*(1-a)

# Cut only the courtyard out of the grass mesh; retain the DEM for drainage outside it.
N=-239.08
cut=box(275,-262,300.9,N)
grass=[]
for f in G['01']['f']:
    if f[0]!='97b87a' or not any(264<=x<=312 and -272<=y<=-228 for x,y,z in f[1:]):
        grass.append(f);continue
    part=Polygon([v[:2] for v in f[1:]])
    if not part.intersects(cut):grass.append(f);continue
    for tri in constrained_delaunay_triangles(part-cut).geoms:
        pts=list(tri.exterior.coords)[:3]
        if not tri.exterior.is_ccw:pts.reverse()
        grass.append([f[0],*[[x,y,H(x,y)] for x,y in pts]])
G['01']['f']=grass
# Only floor polygons participate in walking. Raised borders, handrails and
# plantings have independent collision footprints and cannot become floors.
floors=[];details=[]
def pt(q,z):return [*q,z]
def face(c,*pts,walk=False):
    (floors if walk else details).append([c,*[[round(a,5) for a in b] for b in pts]])
def surface(c,pts,z,walk=True):
    for tri in constrained_delaunay_triangles(Polygon(pts)).geoms:
        t=list(tri.exterior.coords)[:3]
        if not tri.exterior.is_ccw:t.reverse()
        face(c,*[pt(q,z) for q in t],walk=walk)
def rect(c,x,X,y,Y,z,walk=True):
    face(c,[x,y,z],[X,y,z],[X,Y,z],[x,Y,z],walk=walk)
def wall(c,a,b,z,Z):
    face(c,pt(a,z),pt(b,z),pt(b,Z),pt(a,Z))
def block(c,x,y,z,l,d,h,angle=0):
    g['b'].append([c,x,y,z,l,d,h,angle])
def solid(pts):
    w['collision'].append(dict(p=[*pts,pts[0]],holes=[]))
def frame(a,b):
    x,y=a;X,Y=b;L=hypot(X-x,Y-y);u=(X-x)/L;v=(Y-y)/L
    return lambda s,t:(x+s*u-t*v,y+s*v+t*u)
def barrier(a,b,width=.08):
    P=frame(a,b);l=math.dist(a,b);r=width/2
    solid([P(0,-r),P(l,-r),P(l,r),P(0,r)])
def beam(c,a,b,z,Z,width,h):
    P=frame(a,b);l=math.dist(a,b);r=width/2
    top=[pt(P(0,-r),z),pt(P(l,-r),Z),pt(P(l,r),Z),pt(P(0,r),z)]
    base=[[x,y,t-h] for x,y,t in top]
    face(c,*top);face(c,*base[::-1])
    for i in range(4):face(c,base[i-1],base[i],top[i],top[i-1])
def rail(a,b,z,Z,double=False):
    barrier(a,b,.056)
    L=math.dist(a,b);P=frame(a,b);n=math.ceil(L/1.38)
    for h in ([.56,.93] if double else [.9]):
        beam('B9C6CA',a,b,z+h,Z+h,.055,.055)
    for i in range(n+1):
        f=i/n;x,y=P(f*L,0)
        block('B9C6CA',x,y,z+(Z-z)*f+.36,.043,.043,1.08)
def shrubs(a,b,z,Z,r):
    L=math.dist(a,b);P=frame(a,b);n=math.ceil(L/(r*.65))
    for i in range(n):
        f=(i+.5)/n;x,y=P(f*L,.05*sin(i*4))
        g['s'].append([['345B32','466933','375D39','53733A'][i%4],x,y,z+(Z-z)*f,r*1.04,r,.42+.044*(i%3)])
def coping(a,b,z,Z,width=.22):
    beam('514E4D',a,b,z,Z,width,3.55)
    beam('C9C9C2',a,b,z+.085,Z+.085,width+.06,.105)
    barrier(a,b,width)
def parapet(a,b):
    L=math.dist(a,b);P=frame(a,b);n=math.ceil(L/1.12)
    barrier(a,b,.25)
    beam('BCBDB5',a,b,T+.46,T+.46,.24,.5)
    beam('D3D2C9',a,b,T+.92,T+.92,.31,.19)
    for i in range(n+1):
        block('C7C6BE',*P(i*L/n,0),T+.59,.2,.265,.52,atan2(b[1]-a[1],b[0]-a[0]))
def flight(P,l,r,start,end,z,Z,count):
    for i in range(count):
        a=start+(end-start)*i/count;b=start+(end-start)*(i+1)/count
        h=z+(Z-z)*(i+1)/count
        surface('585251',[P(l,a),P(r,a),P(r,b),P(l,b)],h)
        wall('4E4948',P(l,a),P(r,a),h-(Z-z)/count,h)
        surface('928882',[P(l,a),P(r,a),P(r,a+.026),P(l,a+.026)],h+.003,False)
        for j in range(1,math.ceil((r-l)/.16)):
            u=l+j*.16
            wall('827977',P(u-.005,a-.002),P(u+.005,a-.002),h-(Z-z)/count,h)
B=26.69;T=28.29;L=25.16
# The landing and its stair share the normal of the 5.2 by 5 m chamfer.
span=hypot(5.2,5);u=5.2/span;v=5/span
def A(x,y):return 295.2+u*x+v*(y-8.08),-257+v*x-u*(y-8.08)
xw,yw=A(-4.13,0);xe,ye=A(4.13,0)
# North approach, clay brick paving with a broad stone threshold and a pale inlay.
def edge(x,y):
    f=min(1,max(0,(N-y)/6.5))
    return (1-f)*(H(x,N)+.07)+f*(B+max(0,(x-297)/3.9)*(H(300.9,y)+.06-B))
for x,X in [(275,282.4),(282.4,282.65),(282.65,284.25),(284.25,284.5),(284.5,297),(297,300.9)]:
    ys=[N,-239.72,-242,-245.58,ye]
    for a,b in zip(ys,ys[1:]):
        c='D9D7D0' if a==N else 'C5C6C3' if 282.4<=x<284.5 and a>-245.58 else '887068'
        face(c,*[[i,j,edge(i,j)] for i,j in [(x,b),(X,b),(X,a),(x,a)]],walk=True)
surface('887068',[(275,ye),(xe,ye),(xw,yw),(275,yw)],B)
# The arcade continues west and east past the forecourt.
for x,X in [(275,280),(280,288),(288,296),(296,300.9)]:
    face('CCB59D',*[[i,j,H(i,j)+.07] for i,j in [(x,N),(X,N),(X,-235.18),(x,-235.18)]],walk=True)
# Lower shop walk wraps both sides of the projecting entrance.
rect('8C8580',279.6,300.9,-262,ye,L)
flight(A,-3.04,3.04,0,3.15,B,T,10)
surface('756B66',[A(-4.13,3.15),A(4.13,3.15),A(4.13,8.32),A(-4.13,8.32)],T)
rail(A(0,-.25),A(0,3.4),B-.06,T+.11)
for s in [-1,1]:
    a,b=A(s*4.13,0),A(s*4.13,8.32)
    wall('BDBDB8',A(s*4.13,3.15),b,L-.1,T)
    wall('BDBDB8',b,A(s*3.5,8.32),L-.1,T)
    parapet(A(s*4,3.15),A(s*4,8.12))
    barrier(A(s*4.06,3.15),A(s*4.06,8.32),.14)
    for t in [3.14,4.03]:coping(A(s*t,0),A(s*t,3.2),B+.92,T+.88,.2)
    beam('544A3B',A(s*3.59,0),A(s*3.59,3.18),B+.83,T+.76,.88,.45)
    wall('514E4D',a,A(s*3.04,0),L,B+.92)
    beam('C9C9C2',a,A(s*3.04,0),B+1.005,B+1.005,.18,.105)
    shrubs(A(s*3.59,.16),A(s*3.59,3.06),B+1.04,T+.9,.42)
    solid([a,b,A(s*3.85,8.32),A(s*3.04,3.15),A(s*3.04,0)])
    rail(A(s*2.975,.03),A(s*2.975,3.22),B,T)
    # Fill the outer cheek down to the shops.
    wall('514E4D',a,A(s*4.13,3.15),L-.03,B+.94)
# West tower: independent short flight, raised outer ramp and guard rails.
W=lambda x,t:(x,yw-t)
flight(W,275.28,279.6,0,3.13,B,T,10)
rect('756B66',272.62,279.8,-260.1,yw-3.13,T)
for x in [275.2,279.72]:
    coping(W(x,0),W(x,3.13),B+.85,T+.81,.27)
    if x>276:parapet(W(x,3.13),W(x,5.96))
    rail(W(x+(.21 if x<276 else -.21),0),W(x+(.21 if x<276 else -.21),3.13),B,T)
wall('514E4D',W(279.8,0),W(279.8,3.13),L-.08,B+.82)
wall('BDBDB8',W(279.8,3.13),W(279.8,6),L-.08,T)
rampStart=-240.35
rampEnd=yw-3.13
z0=H(274,rampStart)+.11
for a,b,z,Z in [(N,rampStart,H(274,N)+.085,z0),(rampStart,rampEnd,z0,T)]:
    face('BAB7AE',[272.62,b,Z],[275.35,b,Z],[275.35,a,z],[272.62,a,z],walk=True)
    beam('77726D',(272.65,a),(272.65,b),z,Z,.09,4.2)
    beam('514E4D',(275.31,a),(275.31,b),z,Z,.08,4.2)
rail((272.70,rampStart),(272.70,rampEnd),z0,T,True)
rail((272.70,rampEnd),(272.70,-260),T,T,True)
rail((275.24,rampStart),(275.24,yw),z0,z0+(T-z0)*(yw-rampStart)/(rampEnd-rampStart),True)
wall('77726D',(272.62,-260.1),(275.7,-260.1),23.7,T)
barrier((272.62,-260.04),(275.5,-260.04))

# Flights descending between the hedge beds to the two retail fronts.
def bed(x,X,y):
    rect('544A3B',x,X,y-1.32,y,B+.64,False)
    for a,b in [((x,y),(X,y)),((x,y-1.32),(X,y-1.32)),((x,y),(x,y-1.32)),((X,y),(X,y-1.32))]:
        coping(a,b,B+.64,B+.64,.155)
    solid([(x,y),(X,y),(X,y-1.32),(x,y-1.32)])
    for j in [.38,.88]:shrubs((x+.18,y-j),(X-.18,y-j),B+1.05,B+1.05,.46)
for x,X,y,i,j in [(279.76,xw,yw,282.78,285.72),(xe,300.9,ye,295.04,299.98)]:
    # Outer ends rest against the stair cheeks. The east lip blends back to grade.
    for a,b in [(x,i),(j,X)]:
        bed(a,b,y)
        wall('514E4D',(a,y),(b,y),L-.03,B+.36)
    run=2.61 if x>290 else 2.88
    flight(lambda t,d:(t,y-run+d),i,j,0,run,L,B,9)
    for t in (i,j):
        coping((t,y-1.25),(t,y-run),B+.07,L+.24,.145)
        rail((t,y),(t,y-run),B,L)
# Close off the narrow voids behind the diagonal cheek walls.
for s,P,Q in [(-1,(292.6,-259.5),(292.6,-261.9)),(1,(298.6,-253.7),(300.9,-253.7))]:
    a=A(s*4.13,8.32)
    wall('BDBDB8',a,P,L,T)
    barrier(a,P,.18)
    wall('BCB8AB',(P[0]-.012,P[1]+.012),(Q[0]-.012,Q[1]+.012),L,T)
    barrier(P,Q,.15)
# Walkway at the lower level, glazed shopfronts and projecting fascias.
def shop(a,b,colour,name):
    P=frame(a,b);l=math.dist(a,b);theta=atan2(b[1]-a[1],b[0]-a[0])
    def panel(c,s,t,z,width,depth,h):
        block(c,*P(s,t+.31),z,width,depth,h,theta)
    barrier(P(0,.31),P(l,.31),.62)
    panel('994F40',l/2,-.08,L+1.43,l,.5,2.92)
    for j in range(1,26):
        panel('B07A67',l/2,.176,L+.11*j,l,.012,.011)
    for j in range(3):
        k=(j+.5)*l/3;h=2.1 if j==0 else 1.36
        panel('273F42',k,.185,L+2.17-h/2,l/3-.27,.08,h)
        for r in [-1,0,1]:panel('ABC2BF',k+r*(l/6-.13),.239,L+2.17-h/2,.04,.04,h)
        panel('D6CEBF',k,.245,L+2.17-h,l/3-.19,.16,.065)
        if j:panel('577273',k,.231,L+1.88,l/3-.32,.01,.46)
    panel('323737',l/2,.54,L+2.57,l,.99,.11)
    panel(colour,l/2,1.005,L+2.59,l,.1,.51)
    if name=='glasses':
        for k in [1,1.6]:
            for j in range(16):
                a=j*math.pi/8
                panel('DFE5D9',k+.27*cos(a),1.07,L+2.6+.14*sin(a),.09,.022,.046)
        panel('DFE5D9',1.3,1.07,L+2.63,.14,.027,.034)
    if name=='book':
        glyphs={'N':[17,25,21,19,17,17,17],'C':[15,16,16,16,16,16,15],
          'U':[17,17,17,17,17,17,14],'B':[30,17,17,30,17,17,30],
          'o':[0,0,14,17,17,17,14],'k':[16,16,18,20,24,20,18],
          's':[0,0,15,16,14,1,30],'t':[8,8,30,8,8,8,6],
          'r':[0,0,22,25,16,16,16],'e':[0,0,14,17,31,16,14]}
        for n,char in enumerate('NCU Bookstore'):
            for j,m in enumerate(glyphs.get(char,[])):
                for i in range(5):
                    if m&(16>>i):panel('252927',l/2-(6*n+i-38)*.043,1.061,L+2.59+(3-j)*.05,.044,.014,.051)
    if name=='east':
        for u in [1.15,3.12,4.9]:panel('E3ECE4',u,1.07,L+2.58,1.15,.05,.34)
shop((280,-261.9),(285.74,-261.9),'394541','glasses')
shop((285.8,-261.9),(291.98,-261.9),'EDBE30','book')
shop((300.9,-253.66),(300.9,-247.95),'16564C','east')
for x,y,z in [(xw-.39,yw-.54,B+.74),(xe+.43,ye-.44,B+.74),(272.77,yw-2.9,T)]:
    block('283332',x,y,z+1.38,.089,.089,2.92)
    block('FFDF97',x,y,z+2.96,.22,.22,.35)
    for h,r in [(2.78,.29),(3.14,.4),(3.21,.26),(3.29,.1)]:
        block('2D3838',x,y,z+h,r,r,.08)
    w['posts'].append([x,y,.105])
# Clear the bench and lamp posts from the arcade aisle, preserving the
# planted verge and the parallel walkway. Keep their collision centres in sync.
furniture=G['03']
for x,y in [(270.8298,-236.516),(273.2298,-236.5165),(302.8298,-236.5232),(334.7875,-236.8092)]:
    z=H(x,-232.1)
    for b in furniture['b']:
        if abs(b[1]-x)<.95 and abs(b[2]-y)<.45:
            b[2]+=-232.1-y
            if b[0]=='384945':b[3]=H(b[1],b[2])+.24
            elif b[0]=='a06639':b[3]=z+.51
            elif b[0]=='9c5c36':b[3]=z+(.83 if b[3]<28.4 else 1.07)
            else:b[3]+=z-H(x,y)
    for post in w['posts']:
        if post[:2]==[x,y]:post[1]=-232.1
# Secondary crowns left behind when trees were removed from the colonnade.
trunks=[b for b in furniture['b'] if b[6]>5 and b[4]>.25]
furniture['s']=[s for s in furniture['s'] if not (268<s[1]<340 and -241<s[2]<-235 and
    not any(math.dist(s[1:3],b[1:3])<3.3 for b in trunks))]
g.update(f=floors+details,walkCount=len(floors))
w['dorm11Forecourt']=True
tmp=p.with_suffix('.d11.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)
print('Dorm 11',len(floors),len(details),len(g['b']),len(g['s']),xw,yw,xe,ye)

