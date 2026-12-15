import json,math,random,shapely
import numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,nearest_points
from shapely.geometry.polygon import orient
from math import sin,cos,atan2,hypot,pi,sqrt,log
from pathlib import Path
random.seed(17)
d=json.load(open('pipeline/geometry.json',encoding='utf8'))
FACTS=json.load(open('pipeline/buildings.json',encoding='utf8'))
dem=json.load(open('pipeline/dem.json',encoding='utf8'))
DX,DY,DS,NX,NY,DH=dem['x0'],dem['y0'],dem['step'],dem['nx'],dem['ny'],dem['h']
def H(x,y):
 # piecewise-linear over the DEM grid, split along the (1,0)-(0,1) diagonal; walk.html ground() must match
 fx=(x-DX)/DS;fy=(y-DY)/DS;i=min(max(int(fx),0),NX-2);j=min(max(int(fy),0),NY-2);fx-=i;fy-=j
 h=lambda a,b:DH[(j+b)*NX+i+a]
 if fx+fy<=1:return h(0,0)+(h(1,0)-h(0,0))*fx+(h(0,1)-h(0,0))*fy
 return h(1,1)+(h(0,1)-h(1,1))*(1-fx)+(h(1,0)-h(1,1))*(1-fy)
TRI=[]
for j in range(NY-1):
 for i in range(NX-1):
  x,y=DX+i*DS,DY+j*DS
  TRI+=[Polygon([(x,y),(x+DS,y),(x,y+DS)]),Polygon([(x+DS,y),(x+DS,y+DS),(x,y+DS)])]
TREE=shapely.STRtree(TRI)
# Google satellite: the 國民運動中心 indoor pool north of the road is a roofed hall (solar panels), but OSM maps it only as
# leisure=swimming_pool, so it would draw as open water. Turn it into a building; the road runs between it and the hall to the south.
for sf in list(d['surfaces']):
 if sf.get('id')==268851917:
  d['surfaces'].remove(sf)
  d['buildings'].append({'id':268851917,'name':'中大國民運動中心（室內游泳池）','points':sf['points'],'holes':[],'type':'sports','levels':3,'height':12,'context':False,'center':list(Polygon(sf['points']).centroid.coords[0])})
# User + Street View: the lane between 曦望居 and 男十二舍 runs on north under the buildings; OSM draws them nearly touching.
# Carve a 6 m ground-floor passage; the part above 4.2 m is drawn separately (PIL) and is not a collision footprint.
# User: the lane along 曦望居's east side also runs west under its east block into the inner courtyard.
CUTS=[(LineString([(265,342),(265,386)]).buffer(3,cap_style=2),('曦望居','男十二舍')),
      (LineString([(252,312),(268,312)]).buffer(3,cap_style=2),('曦望居',))];PIL=[]
for CUT,names in CUTS:
 for b in d['buildings']:
  if b['name'] not in names:continue
  full=Polygon(b['points'],b['holes']).buffer(0)
  if not full.intersects(CUT):continue
  rest=full.difference(CUT);rest=max(getattr(rest,'geoms',[rest]),key=lambda q:q.area)
  PIL.append((b['id'],full.intersection(CUT)))
  b['points']=[list(c) for c in rest.exterior.coords];b['holes']=[[list(c) for c in r.coords] for r in rest.interiors]
d['roads'].append({'id':-2,'kind':'service','name':'','width':7,'points':[[265,350],[265,386]]})
d['roads'].append({'id':-3,'kind':'footway','name':'','width':3,'points':[[265,312],[250,312]]})
# User: drop the detached NCU woodland lot NW of the campus (separate outer ring of the OSM campus multipolygon) and the lane beside it
d['boundary']=[r for r in d['boundary'] if not Polygon(r).bounds[0]<-650 or Polygon(r).area>100000]
_main=Polygon(max(d['boundary'],key=lambda r:Polygon(r).area)).buffer(10)
d['roads']=[r for r in d['roads'] if _main.intersects(LineString(r['points']))]
P=[Polygon(b['points'],b['holes']).buffer(0) for b in d['buildings']]
land=unary_union([Polygon(p) for p in d['boundary']])
# 烏龜池 has a paved loop around it that OSM does not map; add it as a footway 2.5 m outside the shore
for sf in d['surfaces']:
 if sf['tags'].get('name')=='烏龜池':
  ring=Polygon(sf['points']).buffer(2.5).exterior
  d['roads'].append({'id':-1,'kind':'footway','name':'烏龜池步道','width':3,'points':[list(c) for c in ring.coords]})
roads=[LineString(r['points']) for r in d['roads']]
network=unary_union(roads)
W=[Polygon(s['points'],s['holes']).buffer(0) for s in d['surfaces'] if s['tags'].get('natural')=='water']
WU=unary_union(W)
# 百花川: open concrete channel ~3 m wide; gaps where roads cross (no culvert in OSM there)
crossing=unary_union([l.buffer(r['width']/2+.6,cap_style=2) for l,r in zip(roads,d['roads']) if r['name']!='百花川松林步道'])
CH=unary_union([LineString(s['points']).buffer(1.6,cap_style=2) for s in d.get('streams',[])]).intersection(land).difference(crossing)
WET=unary_union([WU,CH])
blocked=unary_union(P+W)
DZ=[];SHORT=[];ENTLOG=[];APR=[];OSMENT=[e[:2] for e in json.loads(Path('pipeline/osm_entrances.json').read_text(encoding='utf8'))];groups=[]; signs=[]; sz=[]; posts=[]; ZOFF=0
def group(name):
 global G,ZOFF
 G=dict(n=name,b=[],f=[],s=[]);groups.append(G);ZOFF=0
def face(c,pts):G['f'].append([c,*[[x,y,z+ZOFF] for x,y,z in pts]])
def box(c,x,y,z,w,l,h,a=0):G['b'].append([c,x,y,z+ZOFF,w,l,h,a])
def ball(c,x,y,z,w,l,h):G['s'].append([c,x,y,z+ZOFF,w,l,h])
def polys(g):return [g] if g.geom_type=='Polygon' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
def flat(p,z,c):
 for q in polys(p):
  for t in shapely.constrained_delaunay_triangles(q).geoms:face(c,[[x,y,z] for x,y in list(orient(t).exterior.coords)[:3]])
def plane(p,z,c,wet=False):
 # drape on terrain: cut by the DEM triangles so every piece is exactly planar
 if not wet:p=p.difference(WET)
 if p.is_empty:return
 idx=TREE.query(p)
 for piece in shapely.intersection([TRI[k] for k in idx],p):
  for q in polys(piece):
   if q.area<1e-4:continue
   for t in shapely.constrained_delaunay_triangles(q).geoms:face(c,[[x,y,H(x,y)+z-ZOFF] for x,y in list(orient(t).exterior.coords)[:3]])
def strip(line,w,z,c):plane(line.buffer(w/2,quad_segs=3),z,c)
def dense(ring,step=2):
 pts=[];cs=list(ring.coords)
 for A,B in zip(cs,cs[1:]):
  n=max(1,math.ceil(hypot(B[0]-A[0],B[1]-A[1])/step))
  pts+=[(A[0]+(B[0]-A[0])*k/n,A[1]+(B[1]-A[1])*k/n) for k in range(n)]
 return pts+[cs[-1]]
group('01 校地與綠地')
plane(land,0,'97b87a')
for w in W:
 rings=[w.exterior,*w.interiors];wl=min(H(*p) for r in rings for p in r.coords)-.35
 flat(w,wl,'449ea7')
 for r in rings:
  pts=dense(r)
  for A,B in zip(pts,pts[1:]):face('8f8b73',[[*A,wl-.6],[*B,wl-.6],[*B,H(*B)],[*A,H(*A)]])
 for r in rings:strip(r,1,.055,'b7b59b')
if not CH.is_empty:
 plane(CH,-.85,'4f8f86',wet=True)
 for q in polys(CH):
  for r in [q.exterior,*q.interiors]:
   pts=dense(r)
   for A,B in zip(pts,pts[1:]):face('9d998c',[[*A,H(*A)-1.3],[*B,H(*B)-1.3],[*B,H(*B)+.12],[*A,H(*A)+.12]])
  strip(q.exterior,.7,.12,'c9c4b6')
 random.seed(5)
 for s in d.get('streams',[]):
  l=LineString(s['points'])
  for k in range(1,int(l.length),2):
   q=l.interpolate(k);v=l.interpolate(k+.5);a=atan2(v.y-q.y,v.x-q.x)
   for sd in (-1,1):
    x,y=q.x+sin(a)*2.5*sd,q.y-cos(a)*2.5*sd
    if not land.contains(Point(x,y)) or crossing.contains(Point(x,y)):continue
    ball('4f7f45',x,y,H(x,y)+.3,.75,.75,.45)
    if random.random()<.7:ball(random.choice(['c8475a','d9667a','e08a3c']),x+random.uniform(-.3,.3),y+random.uniform(-.3,.3),H(x,y)+.62,.35,.35,.18)
for i,s in enumerate(d['surfaces']):
 t=s['tags'];p=Polygon(s['points'],s['holes']).buffer(0)
 if t.get('natural')=='water':continue
 elif t.get('leisure')=='track':
  plane(p,.04,'5483a4')
  for j in range(7):strip(Polygon(s['points']).buffer(-j*1.2).boundary,.13,.05,'e7efed')
 elif t.get('leisure')=='pitch':
  plane(p,.033,'7eac68' if t.get('sport')=='baseball' else '639c92');strip(p.boundary,.16,.042,'fffae1')
 elif t.get('landuse')=='grass':plane(p,.02+i*.0004,'8eb46e')
 elif t.get('amenity'):plane(p,.03,'a4a497')
group('02 道路與步道')
asphalt=unary_union([l.buffer(r['width']/2,quad_segs=3) for l,r in zip(roads,d['roads']) if r['width']==7])
plane(asphalt.buffer(.48),.061,'d4ceba');plane(asphalt,.069,'676e70')
bridges=[]
for i,(l,r) in enumerate(zip(roads,d['roads'])):
 if r['width']==3:
  strip(l,3,.052+i*.00005,'d8c9ad')
  if l.intersects(WU):bridges.append(l.buffer(1.4,cap_style=2).intersection(WU.buffer(1.2)))
 elif r['kind'] not in ['cycleway','service']:
  for k in range(2,int(l.length)-3,8):
   u,v=l.interpolate(k),l.interpolate(k+3);a=atan2(v.y-u.y,v.x-u.x);ox,oy=-sin(a)*.07,cos(a)*.07
   face('eadfba',[[u.x-ox,u.y-oy,H(u.x,u.y)+.082],[v.x-ox,v.y-oy,H(v.x,v.y)+.082],[v.x+ox,v.y+oy,H(v.x,v.y)+.082],[u.x+ox,u.y+oy,H(u.x,u.y)+.082]])
group('02b 中大湖木橋')
for bp in bridges:
 plane(bp,.28,'a8875e',wet=True)
 for q in polys(bp):
  for A,B in zip(dense(q.exterior,1.6),dense(q.exterior,1.6)[1:]):
   if WU.buffer(-.3).contains(Point(A)):
    box('6d5038',A[0],A[1],H(*A)+.75,.12,.12,1.0);mx,my=(A[0]+B[0])/2,(A[1]+B[1])/2
    box('8a6a4a',mx,my,H(mx,my)+1.22,hypot(B[0]-A[0],B[1]-A[1]),.08,.08,atan2(B[1]-A[1],B[0]-A[0]))
for i,(b,p) in enumerate(zip(d['buildings'],P)):
 n=FACTS.get(str(b['id']),{}).get('name',b['name']);group('%03d '%(i+1)+n);G['id']=b['id'];G['p']=b['points'];G['holes']=b['holes']
 # sit on the highest ground under the footprint so no side is buried; the plinth wall runs down to the lowest
 hs=[H(*pt) for pt in dense(p.exterior,3)];ZOFF=z0=max(hs);zb=min(hs)-.3-z0
 f=FACTS.get(str(b['id']),{})
 f0=f
 # built into a slope: floors count from the downhill ground; the uphill side is buried (doors there open onto an upper floor)
 if f.get('hillside'):ZOFF=z0=min(hs);zb=-.3
 if b.get('context') and not f:f={'h':4.6 if p.area<60 else 11.5}
 ribbon=f.get('windows')=='ribbon';fins=f.get('fins');gl=f.get('glass_entry');dish=f.get('dish');dome=f.get('dome')
 dorm=b['type']=='dormitory';gym=any(k in n for k in ['依仁','羽球','運動中心','力學','實習一廠']);lib=n=='總圖書館';aud=n=='大禮堂'
 h=f['h'] if 'h' in f else f['floors']*3.7+.6 if 'floors' in f else (b['height'] if p.area>350 else (4.6 if p.area<130 else 8))
 if gym and not f:h=13.5
 ac=not (lib or gym)  # window air-conditioners hang under many campus windows
 wall=f.get('wall') or (random.choice(['e4e2dc','e9e6de','d9d8d2','e2ddd2']) if not dorm else random.choice(['e3ddd2','d9d2c4','e8e3d8']))
 accent=f.get('accent') or ('32616b' if lib else '975238' if aud else random.choice(['577985','5a7488','54786c','797469']))
 G['h']=h;flat(p,h,'c0c4bf');flat(p,.008,wall)
 edges=[]
 for ring in [orient(p).exterior,*orient(p).interiors]:
  for A,B in zip(ring.coords,list(ring.coords)[1:]):
   x,y=A;dx,dy=B[0]-x,B[1]-y;L=hypot(dx,dy)
   if L<.01:continue
   a=atan2(dy,dx);u,v=cos(a),sin(a)
   face(wall,[[x,y,zb],[*B,zb],[*B,h],[x,y,h]])
   if ring.is_ccw and L>3:
    q=Point(x+dx/2+v*5,y+dy/2-u*5)
    score=q.distance(network)-min(L,45)*.4+1000*blocked.contains(q)+(500 if L<7 else 0)
    if lib:score-=200 if v>.9 else 0
    if f.get('entry_toward'):score=q.distance(Point(f['entry_toward']))+1000*blocked.contains(q)+(500 if L<7 else 0)
    edges.append((score,A,B))
 _,ea,eb=min(edges);ENT={}
 # Doors: where OSM footways/service lanes end at (or touch) the wall. Several ways meeting = main door.
 # Big buildings (>1200 m2) may get a second door at least 20 m away; otherwise the best-facing edge as before.
 if not f.get('entry_toward'):
  ext=orient(p).exterior;hits=[]
  # street-view-confirmed doors (buildings.json "entries") win; then OSM entrance nodes; then footway ends
  for q in f.get('entries',[]):hits+=[(Point(q),'man%d'%k) for k in range(5)]
  for q in OSMENT if not f.get('entries') else []:
   if ext.distance(Point(q))<3:hits+=[(Point(q),'osm%d'%k) for k in range(5)]
  for l,r in zip(roads,d['roads']) if not f.get('entries') else []:
   if r['kind'] not in ('footway','path','steps','pedestrian','service') or l.distance(p)>5:continue
   for c,tol in [(l.coords[0],5),(l.coords[-1],5)]+[(c,1.6) for c in l.coords]:
    if ext.distance(Point(c))<tol:hits.append((Point(c),r['id']));break
  spots=[]
  for q,rid in hits:
   for sp in spots:
    if sp[0].distance(q)<6:sp[1].add(rid);break
   else:spots.append([q,{rid}])
  big=[r for l,r in zip(roads,d['roads']) if r['width']==7]
  spots.sort(key=lambda sp:(-len(sp[1]),min(l.distance(sp[0]) for l,r in zip(roads,d['roads']) if r['width']==7)))
  pick=spots[:2] if f.get('entries') else spots[:1]+[sp for sp in spots[1:] if p.area>1200 and sp[0].distance(spots[0][0])>20][:1]
  for q,_ in pick:
   segs=[(A,B) for A,B in zip(ext.coords,list(ext.coords)[1:]) if hypot(B[0]-A[0],B[1]-A[1])>3.5]
   if not segs:continue
   A,B=min(segs,key=lambda e:LineString(e).distance(q));L=hypot(B[0]-A[0],B[1]-A[1]);t=LineString((A,B)).project(q);m=min(L/2,3.2)
   ENT.setdefault((A,B),[]).append(max(m,min(L-m,t)))
 ENTLOG.append((n,sum(len(v) for v in ENT.values()) if ENT else 0,'指定朝向' if f.get('entry_toward') else '街景確認' if f.get('entries') else '推估（街景已確認有門）' if f.get('_entry_checked') else ''))
 if not ENT:ENT={(ea,eb):[None]}
 FIRST=next(iter(ENT))
 G['z0']=z0;G['door']=[(FIRST[0][0]+FIRST[1][0])/2,(FIRST[0][1]+FIRST[1][1])/2]
 for ring in [orient(p).exterior,*orient(p).interiors]:
  for A,B in zip(ring.coords,list(ring.coords)[1:]):
   x,y=A;dx,dy=B[0]-x,B[1]-y;L=hypot(dx,dy)
   if L<.1:continue
   a=atan2(dy,dx);u,v=cos(a),sin(a)
   def at(t,f):return x+u*t+v*f,y+v*t-u*f
   def bx(c,t,f,z,w,l,k):box(c,*at(t,f),z,w,l,k,a)
   mids=[L/2 if t is None else t for t in ENT.get((A,B),[])];entry=bool(mids)
   bx('747671',L/2,.035,.41+zb/2,L,.15,.82-zb);bx('f6f1df',L/2,0,h+.27,L+.12,.46,.56)
   bx(accent,L/2,.11,h-.35,L,.29,.46)
   for mid in mids:
    dz=H(*at(mid,2.5))-z0;dz=dz if dz>1.5 else 0;fh=h/max(1,round(h/3.72));dz=round(dz/fh)*fh;ZOFF=z0+dz  # ground outside sits above the base (hillside): door on that floor
    w=min(6,L*.8);sx,sy=at(mid,.22)
    if gl:
     gw=min(10,L*.4);bx('7fa6b8',mid,.06,h/2,gw,.14,h-.6)
     for gt in range(int(gw//1.6)+1):bx('d8dcdc',mid-gw/2+gt*gw/max(1,int(gw//1.6)),.14,h/2,.08,.1,h-.6)
    bx(accent,mid,.14,1.65,w,.42,3.3);bx('213e47',mid,.38,1.48,w*.69,.09,2.91)
    for f in [-.34,0,.34]:bx('d6d5c7',mid+w*f,.45,1.48,.09,.10,2.91)
    for f in [-.12,.12]:bx('efd6a2',mid+w*f,.51,1.3,.045,.07,.62)
    # a path hugging the wall: keep the canopy short and post-free so it doesn't stand on the path
    dp=Point(*at(mid,.05))  # paths that end at the door lead to it; only ones running past count
    clr=min([rl.distance(dp)-rd['width']/2 for rl,rd in zip(roads,d['roads']) if min(Point(rl.coords[0]).distance(dp),Point(rl.coords[-1]).distance(dp))>6]+[99])
    cd=3.3 if clr>2.2 else 1.6  # 1.6 m clears the window AC units so the name board stays visible
    if cd<3.3:SHORT.append(n)
    bx('eee8d8',mid,cd*.45,3.42,w+.9,cd,.31);bx(accent,mid,cd-.18,3.53,w+.94,.16,.6)
    if L>7 and cd==3.3:
     for t in [-1,1]:bx('d9cebd',mid+t*(w/2-.12),2.67,1.67,.27,.27,3.35)
    q=Point(*at(mid,4));dest=nearest_points(q,network)[1]
    APR.append(LineString([at(mid,.1),q.coords[0],dest.coords[0]]).buffer(min(w,4)/2+2.5))
    strip(LineString([at(mid,.1),q.coords[0],dest.coords[0]]),min(w,4),.048+i*.000025,'d3c7b0')
    if (A,B)==FIRST and mid==mids[0] and not b.get('context') and not f0.get('nosign'):signs.append([n,*at(mid,cd+.03),a,w,*at(mid,0)]);sz.append(z0+dz);DZ.append((n,round(dz,1)))
   ZOFF=z0
   floors=max(1,round(h/(6.5 if gym else 3.72)));sh=h/floors
   if L<2.3:continue
   count=max(1,round(L/(4.9 if gym else 3.55)));bay=L/count
   for j in range(floors):
    z=j*sh
    if j:bx('eee8d8',L/2,.095,z,L,.28,.18)
    for k in range(count):
     t=bay*(k+.5)
     if j==0 and any(abs(t-m)<4.2 for m in mids):continue
     if gl and any(abs(t-m)<min(10,L*.4)/2+.3 for m in mids):continue
     ww=bay*(.88 if lib or gym else .66);wh=sh*(.65 if lib else .49);cz=z+sh*(.56 if not gym else .64)
     if ribbon:ww=bay+.02;wh=sh*.42
     bx(random.choice(['345565','416575','466d7c','3a5863']),t,.078,cz,ww,.13,wh)
     bx('d5d9d2',t,.16,cz,.075,.085,wh)
     if not ribbon:bx('efe7d3',t,.19,cz-wh/2,ww+.22,.46,.13)
     if (dorm or lib or gym) and not ribbon:bx('f3eee1',t,.18,cz+wh/2,ww+.21,.54,.13)
     if ac and random.random()<.22:bx(random.choice(['d6d6d0','cfd0cc','e0dfda']),t+ww*.28,.34,cz-wh/2-.4,.78,.55,.52)
    if ribbon:bx('f2efe6',L/2,.45,z+sh*.56+sh*.21+.1,L,.9,.16);bx(accent,L/2,.2,z+sh*.56-sh*.21-.12,L,.4,.22)
   if L>6:
    for k in range(count+1):
     if any(abs(k*bay-m)<3.3 for m in mids):continue
     if fins:bx(accent if k==0 else 'ece6d6',k*bay,.3,h/2,.26,.62,h)
     elif k%2==0 or lib or gym:bx(accent if k==0 else 'e2dac8',k*bay,.12,h/2,.24,.38,h)
 q=shapely.maximum_inscribed_circle(p,tolerance=.4);cx,cy=q.coords[0];r=min(5,q.length*.65)
 box('a9aba2',cx,cy,h+1.14,r*1.55,r,2.28);box('eae7d9',cx,cy,h+2.3,r*1.65,r+.38,.25)
 for j in range(4):box('647475',cx,cy-r*.5-.04,h+.68+j*.28,r,.1,.12)
 if dome:ball('eeede2',cx,cy,h+2.4,r*.81,r*.81,r*.83)
 if dish:
  dx,dy=cx+r*.9,cy+r*.9;box('d9d8d2',dx,dy,h+1.6,1.2,1.2,3.2);ball('f4f4f0',dx,dy,h+3.9,3.6,3.6,1.1);box('cfcfc8',dx,dy,h+4.9,.25,.25,1.6)
 if aud:ball('cfaa80',cx,cy,h-.1,13,13,4)
# taiwan-buildings-3d (CC0) meshes replace the box buildings they cover: fitted to the OSM footprint's min rectangle,
# model front (-Y) turned toward the door edge, height = our floor-count height. Footprint collision unchanged.
TB=json.loads(Path('pipeline/tb3d.json').read_text(encoding='utf8'));TBUSED=[];ORI=[]
import shapely.affinity
def _fit(G):
 n=G['n'][4:]
 p=Polygon(G['p'],G['holes']);rc=list(p.minimum_rotated_rectangle.exterior.coords);c=p.centroid
 cands=[]
 for k in range(4):
  th=atan2(rc[1][1]-rc[0][1],rc[1][0]-rc[0][0])+k*pi/2;ux,uy=cos(th),sin(th);vx,vy=-uy,ux
  cands.append(((sin(th)*(G['door'][0]-c.x)-cos(th)*(G['door'][1]-c.y)),ux,uy,vx,vy))
 # orientation check: plan-view overlap of the model with the OSM footprint for each of the 4 turns
 fp=unary_union([Polygon([q[:2] for q in t]) for _c,*t in TB[n]['tris'] if Polygon([q[:2] for q in t]).area>1e-6])
 iou=[]
 for _s,ux,uy,vx,vy in cands:
  us=[x*ux+y*uy for x,y in p.exterior.coords];vs=[x*vx+y*vy for x,y in p.exterior.coords];u0,u1,v0,v1=min(us),max(us),min(vs),max(vs)
  wp=shapely.affinity.affine_transform(fp,[ux*(u1-u0),vx*(v1-v0),uy*(u1-u0),vy*(v1-v0),ux*u0+vx*v0,uy*u0+vy*v0])
  iou.append(round(wp.intersection(p).area/wp.union(p).area,3))
 # pick the turn whose plan shape (overlap with OSM, aspect ratio) fits best; near-ties (symmetric blocks) fall back to facing the door
 asp=[log(TB[n]['aspect']/((max(x*c_[1]+y*c_[2] for x,y in p.exterior.coords)-min(x*c_[1]+y*c_[2] for x,y in p.exterior.coords))/(max(x*c_[3]+y*c_[4] for x,y in p.exterior.coords)-min(x*c_[3]+y*c_[4] for x,y in p.exterior.coords)))) for c_ in cands]
 sc=[iou[k]-.15*abs(asp[k]) for k in range(4)];kd=cands.index(max(cands));kb=max(range(4),key=lambda k:sc[k])
 # a door placed from Street View (entries) only loses to a clearly better shape fit
 kk=kb if sc[kb]-sc[kd]>(.15 if FACTS.get(str(G['id']),{}).get('entries') else .03) else kd
 mf=FACTS.get(str(G['id']),{}).get('model_front')  # compass direction of the model's front, checked in Street View
 if mf:kk=max(range(4),key=lambda k:-cands[k][3]*mf[0]-cands[k][4]*mf[1])
 ORI.append((n,'door',kd,'shape',kb,'use',kk,[round(v,2) for v in sc]))
 _,ux,uy,vx,vy=cands[kk]
 if TB[n].get('georef'):ux,uy,vx,vy=1,0,0,1;ORI[-1]=(n,'georef (x east, y north)')
 G['_dbg']=(fp.convex_hull if fp.geom_type!='Polygon' else fp,[c_[1:] for c_ in cands],iou)
 us=[x*ux+y*uy for x,y in p.exterior.coords];vs=[x*vx+y*vy for x,y in p.exterior.coords];u0,u1,v0,v1=min(us),max(us),min(vs),max(vs)
 h,z0=G['h'],G['z0'];W=lambda q:[ux*(u0+q[0]*(u1-u0))+vx*(v0+q[1]*(v1-v0)),uy*(u0+q[0]*(u1-u0))+vy*(v0+q[1]*(v1-v0)),z0+q[2]*h]
 G['b']=[];G['f']=[[c_,*map(W,t)] for c_,*t in TB[n]['tris']]
 # name boards were hung on the old canopy: pull them back onto the wall
 for s_ in signs:
  if s_[0]==n:dd=hypot(s_[1]-s_[5],s_[2]-s_[6]) or 1;s_[1]=s_[5]+(s_[1]-s_[5])*.35/dd;s_[2]=s_[6]+(s_[2]-s_[6])*.35/dd
 TBUSED.append(n)
for _G in groups:
 if 'door' in _G and _G['n'][4:] in TB:_fit(_G)
[print('ORI',*o) for o in ORI];json.dump({g['n'][4:]:[list(g['_dbg'][0].exterior.coords) if g['_dbg'][0].geom_type=='Polygon' else [list(q.exterior.coords) for q in g['_dbg'][0].geoms],g['_dbg'][1],g['_dbg'][2],g['p'],g['door']] for g in groups if '_dbg' in g},open('scratch/ori_dbg.json','w'),ensure_ascii=False);[g.pop('_dbg') for g in groups if '_dbg' in g];print('tb3d meshes',len(TBUSED),'missing',[k for k in TB if k not in TBUSED and k!='聽松台'])
group('03 林蔭與街道家具')
# Trees: pine belt along the campus edge and pine walks, camphor rows on main roads, a thinned scatter inside.
# Kinds follow the campus guide map; individual positions are not surveyed.
random.seed(29)
hard=unary_union([q.buffer(4) for q in P]+[l.buffer(r['width']/2+1.6) for l,r in zip(roads,d['roads'])]+[Polygon(s['points']).buffer(2) for s in d['surfaces'] if s['tags'].get('natural')=='water' or s['tags'].get('leisure') or s['tags'].get('name')=='大草坪']+[CH.buffer(1.2)]+APR+[Polygon(l.coords).buffer(-2) for l,r in zip(roads,d['roads']) if r['id']==23241807 and l.is_closed])
hard=hard.union(Polygon([(351,35),(361,35),(361,69),(351,69)]))  # 聽松台 canopy (group 13)
treefree=land.buffer(-1.5).difference(hard);cell={};trees=[]
def plant(x,y,kind,gap):
 k=(int(x//6),int(y//6))
 if any(hypot(x-a,y-b)<gap for i in (-1,0,1) for j in (-1,0,1) for a,b in cell.get((k[0]+i,k[1]+j),[])):return
 if not treefree.contains(Point(x,y)):return
 cell.setdefault(k,[]).append((x,y));trees.append((x,y,kind))
for l,r in zip(roads,d['roads']):
 pine=r['width']==3;step=7 if pine else 9;off=r['width']/2+2.2
 for k in range(3,int(l.length)-2,step):
  q=l.interpolate(k);v=l.interpolate(k+1);a=atan2(v.y-q.y,v.x-q.x)
  for s in (-1,1):plant(q.x+sin(a)*off*s,q.y-cos(a)*off*s,'pine' if pine else 'camphor',5)
band=land.difference(land.buffer(-28));bx0,by0,bx1,by1=band.bounds
for gx in range(int(bx0),int(bx1),6):
 for gy in range(int(by0),int(by1),6):
  x,y=gx+random.uniform(-2,2),gy+random.uniform(-2,2)
  if band.contains(Point(x,y)):plant(x,y,'pine' if random.random()<.75 else 'broad',5)
for x,y,_,_ in d['trees']:
 if random.random()<.45:plant(x,y,random.choice(['pine','broad','camphor']),6)
# 大草坪 trees from Google satellite (pipeline/lawn_sat.jpg, z19 centred 24.96929,121.19218, 0.2706 m/px; home plate checks within 1 m).
# pipeline/lawn_mask.png = dark canopy pixels: north and south belts, the N-S row splitting the lawn, the west edge. OSM marks the lawn tree-free, so plant here directly.
from PIL import Image as _I
_m=np.asarray(_I.open('pipeline/lawn_mask.png'))>127;_S=.2706
_ok=land.buffer(-1.5).difference(unary_union([q.buffer(4) for q in P]+[l.buffer(r['width']/2+1.6) for l,r in zip(roads,d['roads'])]))
_n=len(trees)
for gx in range(-75,190,4):
 for gy in range(30,250,4):
  x,y=gx+random.uniform(-1.2,1.2),gy+random.uniform(-1.2,1.2);px,py=int(335+(x-18.2)/_S),int(359-(y-142.6)/_S)
  if not (8<=px<_m.shape[1]-8 and 8<=py<_m.shape[0]-8) or _m[py-7:py+8,px-7:px+8].mean()<.6:continue
  k=(int(x//6),int(y//6))
  if not _ok.contains(Point(x,y)) or any(hypot(x-a,y-b)<4 for i in (-1,0,1) for j in (-1,0,1) for a,b in cell.get((k[0]+i,k[1]+j),[])):continue
  cell.setdefault(k,[]).append((x,y));trees.append((x,y,random.choice(['camphor','broad','broad','pine'])))
print('lawn trees',len(trees)-_n)
for x,y,kind in trees:
 g=H(x,y)
 if kind=='pine':
  h=random.uniform(11,16);r=random.uniform(2.4,3.4)
  box('5b4232',x,y,g+h*.36,.42,.42,h*.72)
  for dx,dy,zz,s in [(0,0,.82,1),(r*.45,-r*.3,.7,.7),(-r*.4,r*.35,.93,.62)]:ball(random.choice(['2f5a3c','36613f','3f6b45']),x+dx,y+dy,g+h*zz,r*s,r*s*.9,h*.11*s+.6)
 elif kind=='camphor':
  h=random.uniform(8,12);r=random.uniform(3.4,4.8)
  box('6b4f3a',x,y,g+h*.2,.5,.5,h*.4)
  ball(random.choice(['4c8151','5d9054','6a9a52']),x,y,g+h*.66,r,r*.95,h*.36)
  ball(random.choice(['5d9054','719a59']),x+r*.3,y-r*.2,g+h*.8,r*.62,r*.6,h*.25)
 else:
  h=random.uniform(7,11);r=random.uniform(3,4.6)
  box('74523b',x,y,g+h*.26,.54,.54,h*.52)
  ball(random.choice(['376c4a','4c8151','649358','457457']),x,y,g+h*.79,r*.91,r*.91,h*.40)
  ball(random.choice(['5d9054','719a59','4f8050']),x+r*.34,y-r*.19,g+h*.91,r*.61,r*.65,h*.33)
 posts.append([x,y,.33])
for l,r in zip(roads,d['roads']):
 if l.length<34:continue
 for j in range(12,int(l.length)-3,32):
  q=l.interpolate(j);v=l.interpolate(j+1);a=atan2(v.y-q.y,v.x-q.x)
  f=r['width']/2+.82;x=q.x+sin(a)*f;y=q.y-cos(a)*f
  if blocked.distance(Point(x,y))<2 or not land.contains(Point(x,y)) or asphalt.contains(Point(x,y)):continue
  g=H(x,y);box('344a46',x,y,g+2.13,.14,.14,4.26);box('fff0c2',x,y,g+4.34,.48,.48,.36);box('2b443f',x,y,g+4.57,.64,.64,.12);posts.append([x,y,.16])
  if j%96==12:
   x+=cos(a)*2.4;y+=sin(a)*2.4;g=H(x,y)
   for k in [-.21,0,.21]:box('a06639',x+k*sin(a),y-k*cos(a),g+.49,2.1,.18,.1,a)
   for k in [-.8,.8]:box('384945',x+k*cos(a),y+k*sin(a),g+.24,.14,.61,.48,a)
   for k in [.76,1.0]:box('9c5c36',x+.31*sin(a),y-.31*cos(a),g+k,2.1,.1,.18,a)
   posts.append([x,y,1.05])
group('04 正門牌樓與紀念碑')
# Main gate 正門牌坊 spans 中大路 at the Google Maps position (prepare_data GATE); obelisk from OSM man_made=obelisk.
gx=d['gate'][0];cut=LineString([(gx,d['gate'][1]-40),(gx,d['gate'][1]+40)]).intersection(asphalt)
ya,yb=(cut.bounds[1],cut.bounds[3]) if not cut.is_empty else (d['gate'][1]-8,d['gate'][1]+8)
gy=(ya+yb)/2;half=(yb-ya)/2+2;g=min(H(gx,gy-half),H(gx,gy+half))
for s in (-1,1):box('d8d3c6',gx,gy+s*half,g+3.6,1.5,1.5,7.2);box('bfb8a8',gx,gy+s*half,g+.3,2,2,.6);posts.append([gx,gy+s*half,1.0])
box('e6e1d4',gx,gy,g+7.6,1.6,half*2+2.4,1.6);box('8b3a2e',gx,gy,g+8.55,1.9,half*2+3,.3);gb=g
ox,oy=364,-1;g=H(ox,oy)
box('cfcabd',ox,oy,g+.5,3.4,3.4,1);box('ece8dc',ox,oy,g+6.5,1.5,1.5,11);box('ece8dc',ox,oy,g+12.4,.9,.9,.8);posts.append([ox,oy,2.0])
# User: one face reads 國立中央大學 (vertical), on the east face toward the gate.
from PIL import Image,ImageDraw,ImageFont
_f=ImageFont.truetype('C:/Windows/Fonts/msjhbd.ttc',200);CS=.07;NC=15
# User photo: the opposite (west) face reads 中大在臺建校紀念塔. side=+1 east face, -1 west face (mirrored so it reads left-to-right from outside).
for text,side,step in [('國立中央大學',1,1.25),('中大在臺建校紀念塔',-1,1.1)]:
 for k,ch in enumerate(text):
  im=Image.new('L',(220,220),0);ImageDraw.Draw(im).text((110,110),ch,font=_f,fill=255,anchor='mm');im=im.resize((NC,NC),Image.BILINEAR);px=im.load()
  ztop=g+11.2-k*step
  for j in range(NC):
   i=0
   while i<NC:
    if px[i,j]<100:i+=1;continue
    e=i
    while e<NC and px[e,j]>=100:e+=1
    yy=oy+side*((i+e)/2-NC/2)*CS;box('3c3a36',ox+side*.765,yy,ztop-(j+.5)*CS,.03,(e-i)*CS,CS);i=e
group('14 女一至四舍圍牆')
import dormwall;_b,_p=dormwall.build(H);G['b']+=_b;posts+=_p
group('12 後門東側圍牆')
# Street View (2023-01) + user: walking out of the back gate, a ~1.5 m grey stone wall runs along the left (east) side, on the campus edge with a pedestrian opening and bollards.
gq=Point(-91,-263);me=min(roads,key=lambda l:l.distance(gq))
edge=land.boundary.intersection(gq.buffer(50)).difference(me.buffer(4.5))
for seg in getattr(edge,'geoms',[edge]):
 if seg.is_empty or seg.length<2 or seg.centroid.y>gq.y-5:continue
 near=seg.project(nearest_points(seg,gq)[0])
 for k in range(0,int(seg.length*2)):
  t=k/2
  if abs(abs(t-near)-8.8)<.8:continue
  A,B=seg.interpolate(t),seg.interpolate(min(seg.length,t+.5));mx,my=(A.x+B.x)/2,(A.y+B.y)/2;g=H(mx,my)
  if A.distance(B)<.05:continue
  ang=atan2(B.y-A.y,B.x-A.x);box('9c9b95',mx,my,g+.75,A.distance(B)+.02,.35,1.5,ang);box('b8b7b0',mx,my,g+1.53,A.distance(B)+.02,.42,.08,ang);posts.append([mx,my,.3])
 for dt in (8.4,9.2):
  for sg in (1,-1):
   if 0<near+sg*dt<seg.length:q=seg.interpolate(near+sg*dt);box('b5b8ba',q.x,q.y,H(q.x,q.y)+.45,.14,.14,.9)
group('10 網球場南側擋牆')
# Street View (2017): solid green-painted wall ~3 m with chain-link ~2 m above, between the tennis courts / 體育器材室 and the track.
# It stops at the north-south footway at x=-162.
for x in range(-217,-164,2):
 mx=x+1;g=H(mx,137.5)
 box('2f6b4f',mx,137.5,g+1.5,2.02,.25,3.0);box('f2f2ec',mx,137.6,g+.75,2.02,.06,.08)
 box('5e6466',x,137.5,g+4.0,.07,.07,2.0);box('8a9093',mx,137.5,g+4.0,2.0,.02,1.9);posts.append([mx,137.5,.6])
box('5e6466',-164,137.5,H(-164,137.5)+4.0,.07,.07,2.0)
group('11 棒球場圍籬')
# Google satellite: home plate at the SW corner of the OSM pitch (995169632); chain-link runs along both foul lines, taller backstop behind home.
# The outfield arc opens onto 大草坪 with no fence.
fl=LineString([(-66,174),(-66,96),(26,95)])
for k in range(0,int(fl.length),3):
 A,B=fl.interpolate(k),fl.interpolate(min(fl.length,k+3));mx,my=(A.x+B.x)/2,(A.y+B.y)/2;g=H(mx,my)
 tall=Point(-66,96).distance(A)<12;ht=6 if tall else 3;ang=atan2(B.y-A.y,B.x-A.x)
 box('4f5557',A.x,A.y,H(A.x,A.y)+ht/2,.08,.08,ht);box('8a9093',mx,my,g+ht/2+.05,A.distance(B),.02,ht-.1,ang);box('4f5557',mx,my,g+ht,A.distance(B),.06,.06,ang);posts.append([mx,my,.4])
# User + Google satellite: the whole infield is red clay (no infield grass), ending in an arc toward the outfield.
# Standard layout: home 5 m inside the backstop corner, bases 27.43 m apart, mound 18.44 m out, clay to 29 m around the mound.
hx,hy=-61,101;d2=27.43;mdx,mdy=hx+18.44/sqrt(2),hy+18.44/sqrt(2)
fair=Polygon([(hx-1.5,hy-1.5),(hx+60,hy-1.5),(hx+60,hy+60),(hx-1.5,hy+60)])
plane(Point(mdx,mdy).buffer(29,quad_segs=24).intersection(fair).union(Point(hx,hy).buffer(4)),.048,'b8714a')
plane(Point(mdx,mdy).buffer(2.7),.06,'c27c55')
for a,b in [((hx,hy),(hx+90,hy)),((hx,hy),(hx,hy+90))]:strip(LineString([a,b]).intersection(fair.buffer(-.1).union(Point(hx,hy).buffer(1))),.1,.066,'fbf8ef')
for bx_,by_ in [(hx+d2,hy),(hx+d2,hy+d2),(hx,hy+d2)]:box('f7f5ee',bx_,by_,H(bx_,by_)+.1,.4,.4,.1,pi/4)
box('f7f5ee',hx,hy,H(hx,hy)+.08,.45,.45,.05,pi/4)
group('09 正門圓環中央大學字樣')
# Google satellite: hedge letters 中 央 [white triangle emblem] 大 學 run north to south on the oval lawn (OSM roundabout 23241807, centre 415,30),
# each about 15 m, tops to the WEST (upright when walking in from the gate; user + satellite); the triangle points east toward the gate.
from PIL import Image,ImageDraw,ImageFont
FONT=ImageFont.truetype('C:/Windows/Fonts/msjhbd.ttc',200)
CELL=.6;SZ=15
for ch,cx,cy in (('中',418,82),('央',419,56),('大',418,5),('學',418,-20)):
 im=Image.new('L',(220,220),0);ImageDraw.Draw(im).text((110,110),ch,font=FONT,fill=255,anchor='mm')
 n=int(SZ/CELL);im=im.resize((n,n),Image.BILINEAR);px=im.load()
 for j in range(n):
  i=0
  while i<n:
   if px[i,j]<110:i+=1;continue
   k=i
   while k<n and px[k,j]>=110:k+=1
   x=cx+(j+.5-n/2)*CELL;y=cy+((i+k)/2-n/2)*CELL
   box('2f5a2c',x,y,H(x,y)+.3,CELL,(k-i)*CELL,.6);i=k
tx,ty=418,31;g=H(tx,ty)
for t in range(0,12):
 # stack thin slabs to form a triangle 12 m wide (east-west) and 12 m tall (north-south), apex to the east
 w=12*(1-t/12);x=tx-6+t+.5
 box('f2f0ea',x,ty,g+.12,1.0,w,.18)
# User: the NCU emblem sits inside the white triangle. Google satellite (z22): emblem top to the west like the letters;
# 4 dark stripes toward the apex, a dark band and a rounded arch motif in the middle, a row of small dots along the base. Approximate pattern, not the official artwork.
E='6f6c66';hw=lambda x:6*(1-(x-(tx-6))/12)
for dx in (8.0,8.9,9.7,10.4):box(E,tx-6+dx,ty,g+.23,.32,2*hw(tx-6+dx)-.5,.05)
box(E,tx-6+3.0,ty,g+.23,.7,2*hw(tx-3)-1.2,.05)
for k in range(13):
 a_=-pi/2+k*pi/12;box(E,tx-6+6.2-1.7*cos(a_),ty+1.7*sin(a_),g+.23,.45,.45,.05,a_)
for sy in (-1,1):box(E,tx-6+6.2+.9,ty+sy*1.7,g+.23,1.8,.3,.05)
for k in range(-4,5):box(E,tx-6+1.3,ty+k*1.2,g+.23,.3,.3,.05)
group('13 聽松台街側長棚')
# User: behind the roundabout (campus side), next to the gate guardhouse. OSM: covered motorcycle_parking 566188313 (x 360-381, y 38-66)
# with steps up east at y 67 = 聽松台 (parking below, deck above; NCU news 2020-06). Street View 2020-07 "中央大學觀景台" deck sits there,
# old brick guardhouse to its south. The canopy lines the parking's west edge facing road 1062215362 (x 348):
# photos 1090624-002/003 put the brick bay + stair at the north end, the ATM toward the guardhouse (south).
# Model (220 mm long, -Y = street face): uniform scale to 30 m; -Y -> west, -X -> north (a rotation, not a mirror).
TS=TB.get('聽松台')
if TS:
 _L=30.0;_mx,_my,_mz=TS['mm'];_cx,_cy=355.6,52.0;_g=H(_cx,_cy);_D=_my*_L/_mx
 for c_,*t in TS['tris']:
  G['f'].append([c_,*[[_cx-(.5-q[1])*_D,_cy+(.5-q[0])*_L,_g+q[2]*_mz*_L/_mx] for q in t]])
group('08 曦望居／男十二舍穿越通道')
for bid,pc in PIL:
 f=FACTS.get(str(bid),{});wall=f.get('wall','d8d4c8')
 for q in getattr(pc,'geoms',[pc]):
  if q.is_empty or q.area<1:continue
  z0=max(H(*c) for c in dense(q.exterior,2));h=f.get('h') or f['floors']*3.7+.6;zb=4.2
  ring=list(orient(q).exterior.coords)
  for A,B in zip(ring,ring[1:]):face(wall,[[A[0],A[1],z0+zb],[B[0],B[1],z0+zb],[B[0],B[1],z0+h],[A[0],A[1],z0+h]])
  flat_ring=[[x,y,z0+h] for x,y in ring[:-1]];face('9a9890',flat_ring)
  face('cfccc4',[[x,y,z0+zb] for x,y in ring[:-1]][::-1])
  for x,y in ring[:-1]:box('cfccc4',x,y,z0+zb/2-.5,.5,.5,zb+1)
group('07 烏龜池烏龜與中大湖鴨子')
rnd=random.Random(7)
for sf in d['surfaces']:
 nm=sf['tags'].get('name')
 if nm not in ('烏龜池','中大湖'):continue
 w=Polygon(sf['points']);wl=min(H(*c) for c in w.exterior.coords)-.35
 inner=w.buffer(-1.2 if nm=='烏龜池' else -4)
 x0,y0,x1,y1=inner.bounds;spots=[]
 while len(spots)<(14 if nm=='烏龜池' else 18):
  q=Point(rnd.uniform(x0,x1),rnd.uniform(y0,y1))
  if inner.contains(q) and not any(q.distance(o)<1.2 for o in spots):spots.append(q)
 for q in spots:
  a=rnd.uniform(0,2*pi);ca,sa=cos(a),sin(a)
  if nm=='烏龜池':
   # red-eared sliders: dark olive shell just breaking the surface, head poking out
   r=rnd.uniform(.14,.22);ball('4b5a33',q.x,q.y,wl+.02,r*1.1,r*.85,r*.4);ball('5d6b3a',q.x+ca*r*1.15,q.y+sa*r*1.15,wl+.05,r*.3,r*.3,r*.28)
  else:
   brown=rnd.random()<.6;body='7a5a3a' if brown else 'f2f0ea';head='2f5d3a' if brown else 'f2f0ea'
   ball(body,q.x,q.y,wl+.1,.2,.13,.12);ball(body,q.x-ca*.16,q.y-sa*.16,wl+.16,.1,.07,.06)
   ball(head,q.x+ca*.17,q.y+sa*.17,wl+.32,.08,.08,.09);ball('e09a2a',q.x+ca*.27,q.y+sa*.27,wl+.31,.05,.03,.025)
group('05 宿舍區紅磚長廊')
# Google Street View: brick-pillar pergola with concrete beams on the south side of the dorm walkway (OSM footway 202690231)
pl=LineString([(259,-234),(270,-234),(319,-234),(341,-235),(348,-235)])
rows=[pl.offset_curve(-o) for o in (1.9,4.6)]
for row in rows:
 for k in range(0,int(row.length)+1,4):
  q=row.interpolate(k)
  if blocked.buffer(.4).contains(q):continue
  g=H(q.x,q.y);box('a24f3e',q.x,q.y,g+1.6,.6,.6,3.2);box('8f8d86',q.x,q.y,g+.08,.75,.75,.16);posts.append([q.x,q.y,.42])
 pts=[row.interpolate(k) for k in range(0,int(row.length)+1,2)]
 for A,B in zip(pts,pts[1:]):
  mx,my=(A.x+B.x)/2,(A.y+B.y)/2;box('a9a8a2',mx,my,H(mx,my)+3.38,A.distance(B)+.02,.42,.34,atan2(B.y-A.y,B.x-A.x))
for k in range(0,int(pl.length)*10+1,8):
 A,B=rows[0].interpolate(k/10),rows[1].interpolate(k/10);mx,my=(A.x+B.x)/2,(A.y+B.y)/2
 box('bcbab3',mx,my,H(mx,my)+3.64,A.distance(B)+.8,.14,.18,atan2(B.y-A.y,B.x-A.x))
# Entrance positions, ground-level camera stops and collision polygons
free=land.buffer(-.55).difference(blocked.buffer(.65))
for s,z0 in zip(signs,sz):
 n,x,y,a,w,tx,ty=s
 for dist in [13,9,6,3,1]:
  q=Point(x+sin(a)*dist,y-cos(a)*dist)
  if free.contains(q) and all(hypot(q.x-i,q.y-j)>r+.5 for i,j,r in posts):break
 else:q=nearest_points(free,Point(x,y))[0]
 s.extend([q.x,q.y,z0])
g=gb+4.07
signs.append(['正門牌樓',gx-.85,gy,-pi/2,6,gx,gy,gx-14,gy,g])
signs.append(['國立中央大學',gx+.85,gy,pi/2,6,gx,gy,gx-14,gy,g,1])
group('06 出入口警衛室與柵欄')
# Front: booth on the median between the two entrance lanes (Google satellite; OSM lift_gate at 368,29).
# Back gate: 中央路 entering campus by 7-Eleven 學央門市; 五興路 exit: 宵夜街 leaving campus. Both from OSM road/boundary crossings.
def booth(x,y,a):
 g=H(x,y)
 box('dcd9d0',x,y,g+.5,3.2,2.4,1.0,a);box('5f7f8c',x,y,g+1.65,3.1,2.3,1.3,a)
 box('dcd9d0',x,y,g+2.5,3.2,2.4,.4,a);box('8c8a84',x,y,g+2.82,3.9,3.1,.22,a);posts.append([x,y,1.9])
def liftgate(x,y,a,L,up=False):
 g=H(x,y);box('e8c33a',x,y,g+.55,.45,.35,1.1,a);posts.append([x,y,.35])
 for k in range(int(L/.6)):
  t=.4+k*.6;c='d8352a' if k%2==0 else 'f4f4f0'
  if up:box(c,x+cos(a)*.3,y+sin(a)*.3,g+.95+t,.09,.09,.6,a)  # raised arm stands up from the pivot
  else:box(c,x+cos(a)*t,y+sin(a)*t,g+.95,.6,.09,.09,a)
booth(372,29.5,0);liftgate(368,28.6,-pi/2,6,True);liftgate(366,30.4,pi/2,6,True)  # user: front gate arms open
signs.append(['前門警衛室',372,31.2,pi,3,372,29.5,372,39,H(372,29.5)-.71])
def road_at(x,y):
 l=min(roads,key=lambda l:l.distance(Point(x,y)));t=l.project(Point(x,y))
 A,B=l.interpolate(max(0,t-1)),l.interpolate(min(l.length,t+1));a=atan2(B.y-A.y,B.x-A.x)
 # step 4 m into campus along the road
 for s in (1,-1):
  q=Point(x+cos(a)*4*s,y+sin(a)*4*s)
  if land.buffer(-.5).contains(q):return q.x,q.y,a
 return x,y,a
for name,(x,y),hut in [('後門警衛室',(-91,-263),True),('五興路出口',(161,-273),False)]:
 x,y,a=road_at(x,y);px,py=-sin(a),cos(a)
 side=1 if not blocked.contains(Point(x+px*5.5,y+py*5.5)) else -1
 if hut:
  bx_,by_=x+px*5.5*side,y+py*5.5*side;booth(bx_,by_,a)
  fa=a if side==1 else a+pi
  signs.append([name,bx_-px*side*1.6,by_-py*side*1.6,fa,3,bx_,by_,x-px*side*1.5,y-py*side*1.5,H(bx_,by_)-.71])
  liftgate(x-px*3.9*side,y-py*3.9*side,atan2(py*side,px*side),6.4)
  # Street View: grey concrete wall with railing runs on from both ends of the gate line
  me=min(roads,key=lambda l:l.distance(Point(x,y)))
  stop=unary_union([blocked.buffer(.6)]+[l.buffer(3) for l in roads if l is not me])
  for d0,sg in ((6.9,side),(4.3,-side)):
   pts=[]
   for k in range(0,60):
    t=d0+k*.5;q=Point(x+px*sg*t,y+py*sg*t)
    if stop.contains(q) or not land.buffer(2).contains(q):break
    pts.append(q)
   for A,B in zip(pts,pts[1:]):
    mx,my=(A.x+B.x)/2,(A.y+B.y)/2;g=H(mx,my);ang=atan2(B.y-A.y,B.x-A.x)
    box('a7a6a0',mx,my,g+.6,.52,.3,1.2,ang);box('c2c1bb',mx,my,g+1.24,.52,.38,.08,ang);box('4a4d4f',mx,my,g+1.7,.52,.04,.04,ang);posts.append([mx,my,.25])
   for q in pts[::5]:box('4a4d4f',q.x,q.y,H(q.x,q.y)+1.5,.06,.06,.5)
 else:
  # Street View (2022): a row of grey steel inverted-U (ㄇ) barriers across the lane, gaps left for walkers
  a2=atan2(py,px)
  for t in (-3.3,-1.1,1.1,3.3):
   cx,cy=x+px*t,y+py*t;g=H(cx,cy)
   for e in (-.5,.5):box('8d9396',cx+px*e,cy+py*e,g+.42,.07,.07,.84);posts.append([cx+px*e,cy+py*e,.12])
   box('8d9396',cx,cy,g+.86,1.07,.07,.07,a2);box('e0b02c',cx,cy,g+.62,1.0,.05,.08,a2)
def compact(x):
 if isinstance(x,float):return round(x,4)
 if isinstance(x,list) or isinstance(x,tuple):return [compact(v) for v in x]
 if isinstance(x,dict):return {k:compact(v) for k,v in x.items()}
 return x
Ww=unary_union([WU.difference(unary_union(bridges)) if bridges else WU,CH])
water=[[list(q.exterior.coords),*[list(r.coords) for r in q.interiors]] for q in polys(Ww)]
print('raised doors',[x for x in DZ if x[1]]);print('short canopies',len(SHORT));import collections;print('doors',collections.Counter(k for _,k,_ in ENTLOG));Path('scratch/entrances.txt').write_text('\n'.join('%s\t%s'%(n,(t if t.startswith('推估') else t+'x%d'%k if t else '步道端點x%d'%k if k else '推估')) for n,k,t in ENTLOG),encoding='utf8')
data=dict(groups=groups,signs=signs,posts=posts,boundary=d['boundary'],water=water,paths=[r['points'] for r in d['roads']],dem=dem)
Path('pipeline/walk.json').write_text(json.dumps(compact(data),ensure_ascii=False,separators=(',',':')),encoding='utf8')
print('signs',len(signs),'boxes',sum(len(g['b']) for g in groups),'faces',sum(len(g['f']) for g in groups),'trees',len(trees),'bridges',len(bridges),signs[17][0],sum(1 for s in signs if blocked.contains(Point(*s[7:9]))))
