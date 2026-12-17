# Keep the fitted terrain, lake cut-outs, canal retaining faces and curb shoulders.
for col,*pts in G['01']['f']:
 if col in ('fffae1','e7efed','639c92','5483a4'):continue
 key={'97b87a':'lawn','8eb46e':'meadow','7eac68':'meadow','449ea7':'pool','4f8f86':'pool','8f8b73':'block','9d998c':'wall','a4a497':'asphalt','c9c4b6':'edge','b7b59b':'edge'}[col]
 section='water' if key=='pool' else 'terrain'
 x,y=pts[0][:2];d=.971+.021*sin(x*.107+y*.187)+.007*cos(.29*x-.39*y)
 c=('%02x'%round(255*d))*3 if key in ['lawn','meadow'] else W
 face(key,pts,c)
section='paving'
# Road classes come from the same OSM linework as the game. The tree-lined cycle axes have their own paving.
lines=[LineString(r['points'])for r in q['roads']]
net=STRtree(lines)
veh=[l for l,r in zip(lines,q['roads'])if r['width']==7 and r['kind']!='cycleway']
peds=[l for l,r in zip(lines,q['roads'])if r['width']==3]
asphalt=union_all([l.buffer(3.51,quad_segs=3)for l in veh])
allroad=union_all([l.buffer(3.5,quad_segs=3)for l,r in zip(lines,q['roads']) if r['width']==7])
foot=union_all([l.buffer(1.5,quad_segs=3)for l in peds])
structures=union_all([Polygon(c['p']).buffer(.18,quad_segs=2)for c in w['collision'] if len(c['p'])>=4])
wet=union_all([Polygon(j[0],j[1:]).buffer(.35) for j in w['water']])
sport=union_all([Polygon(s['points']).buffer(.12)for s in q['surfaces']if s['tags'].get('sport')])
def paving(x,y):
 if 113<x<213 and -134<y<206:return 'promenade'
 if 203<x<355 and -17<y<209:return 'pale'
 if y<-127 and -121<x<363:return 'pavers'
 if y>214 and x<74:return 'redwalk'
 if x<-145:return 'side'
 return 'piazza'
for col,*pts in G['02']['f']:
 x=sum(t[0]for t in pts)/len(pts);y=sum(t[1]for t in pts)/len(pts)
 if col=='eadfba':
  face(solid,pts,'E9DEB1');continue
 if col=='676e70':face('asphalt',pts);continue
 if col=='d4ceba':face('edge',pts,'EBE8DC');continue
 face(paving(x,y),pts)
# Paver inlays and stone edging follow the road outline. Intersections stay flush.
cycle=union_all([l.buffer(3.49,quad_segs=3)for l,r in zip(lines,q['roads'])if r['kind']=='cycleway']).difference(asphalt)
for rect,key in [(box(-95,-10,352,-1),'pale'),(box(-95,64,352,85),'promenade'),(box(116,-142,215,205),'promenade'),(box(6,-143,18,0),'pavers')]:
 part=cycle & rect
 fill(part,key,lift=.084)
 cycle=cycle-rect
fill(cycle,'piazza',lift=.084)
# Broader pedestrian margins around the academic ring, west road and main drive.
major=union_all([l.buffer(5.1,quad_segs=3)for l,r in zip(lines,q['roads'])if r['kind'] in ('tertiary','unclassified')and -470<l.centroid.x<464 and l.length>39])
obstacles=union_all([structures,wet,sport,foot.buffer(.04),allroad.buffer(.445)])
sidewalk=major.difference(obstacles)
fill(sidewalk,'side',lift=.077)
brim=allroad.buffer(.458)-allroad.buffer(.266)
fill(brim.difference(foot),'granite','DDDBCD',.086)
# Library, engineering forecourts and the dorm arcade. Retain building pads and keep paths clear.
for a,b,c,d,k in [(132,-4,251,19,'piazza'),(255,-3,326,13,'pale'),(216,-234,263,-211,'pavers'),(284,291,314,302.6,'tiles'),(310,113,332,121,'promenade'),(-348,23,-321,40,'redwalk'),(-424,-103,-406,-80,'piazza'),(260,-246,275,-231,'pavers')]:
 if w.get('guestCloud') and k=='tiles' and a==284:continue
 fill(box(a,b,c,d).difference(union_all([structures,wet,allroad,sport])),k,lift=.067)
# Broad stone bands on the central lawn promenade; the related avenues have brick margins.
for a,b in [((-88,-4.8),(348,-7.5)),((122,-130),(125,198)),((202,-131),(205,198))]:
 l=LineString([a,b])
 lane=min([s for s,r in zip(lines,q['roads'])if r['kind']=='cycleway'],key=lambda z:z.distance(l.interpolate(.5,normalized=True)))
 for s in [-1,1]:
  fill((lane.buffer(3.24)-lane.buffer(3.06)).difference(asphalt) if s==1 else (lane.buffer(2.97)-lane.buffer(2.89)).difference(asphalt),'clay',lift=.092)
# Small, recurring drains next to pavement and white zebra markings at the front traffic island.
for l in veh:
 if l.length<60:continue
 for j in np.arange(18,l.length-3,32):
  a=l.interpolate(j);b=l.interpolate(j+.2);t=atan2(b.y-a.y,b.x-a.x)
  x=a.x-3.24*sin(t);y=a.y+3.24*cos(t)
  if not asphalt.contains(Point(x,y)):continue
  fill(rotate(box(x-.37,y-.17,x+.37,y+.17),t,use_radians=True),'plain','4F5350',.079)
  for dx in np.arange(-.30,.34,.105):
   fill(rotate(box(x+dx-.014,y-.16,x+dx+.014,y+.16),t,origin=(x,y),use_radians=True),'plain','888985',.082)
for cx,cy in [(121,-135),(204,-133),(160,-134),(355,72),(384,30),(267,199),(12,-135),(-89,72),(-89,-5)]:
 L=min(veh,key=lambda l:l.distance(Point(cx,cy)))
 j=L.project(Point(cx,cy));a=L.interpolate(max(0,j-.2));b=L.interpolate(min(L.length,j+.2))
 if hypot(a.x-cx,a.y-cy)>5:continue
 t=atan2(b.y-a.y,b.x-a.x)
 for i in range(-4,5):
  shape=rotate(box(a.x-1.23,a.y+i*.70-.19,a.x+1.23,a.y+i*.7+.19),t,origin=(a.x,a.y),use_radians=True)
  fill(shape & asphalt,solid,'EFECDD',.097)
# Parking stall stripes clipped to mapped parking polygons, omitting shared road areas.
for s in q['surfaces']:
 if not s['tags'].get('amenity','').endswith('parking'):continue
 area=Polygon(s['points']).buffer(-.44).difference(allroad)
 x,y,X,Y=area.bounds
 if area.is_empty:continue
 trans=(X-x)>(Y-y)
 if trans:x,y,X,Y=y,x,Y,X
 for i in np.arange(x+.25,X-2,6.4):
  for j in np.arange(y+.3,Y,.985):
   line=box(j,i,j+.052,i+2) if trans else box(i,j,i+2,j+.052)
   if area.contains(line):fill(line,solid,'E7E4D7',.043)
section='timber'
for col,*pts in G['02b']['f']:face('boards',pts)
for col,x,y,z,l,b,h,a in G['02b']['b']:cube('boards',x,y,z,l,b,h,'CEB898',a)
print('paving',round(sidewalk.area),'m2,',sum(map(len,mesh.values()))//3,'triangles',flush=True)


if w.get('guestCloud'):
 # G02 was reshaped by patch 71. Align its additional procedural verges.
 from guest_lane import adjust
 for (group,key),pts in mesh.items():
  if group!='paving' or key not in ('side','granite','plain'):continue
  verts=np.array(pts)
  if key=='plain':
   idx=np.all(verts[:,6:]==[233,222,177],axis=1)
   tmp=verts[~idx].copy();adjust(tmp,key,H);verts[~idx]=tmp
  else:adjust(verts,key,H)
  pts[:]=verts.tolist()
 section='paving'
 fill(box(284,296.86,320,302.85),'tiles',lift=.087)

 # Recut the displaced road triangles at DEM cell boundaries so neither grass
 # nor the old shoulder can come through the new bends.
 for (group,key),verts in list(mesh.items()):
  if group!='paving' or key not in ('asphalt','edge','side','granite','plain'):continue
  arr=np.asarray(verts).reshape(-1,3,9)
  centre=arr.mean(1)
  select=(centre[:,0]>265)&(centre[:,0]<335)&(centre[:,1]>285)&(centre[:,1]<308)
  mesh[group,key]=list(arr[~select].reshape(-1,9))
  for tri in arr[select]:
   a=Polygon(tri[:,:2])
   if a.area<1e-9:continue
   z=np.mean([r[2]-H(*r[:2])for r in tri])
   fill(a,key,bytes(np.uint8(tri[0,6:])).hex(),max(.05,z))
 

if w.get('turtlePond'):
 run('turtle_pond.py')
