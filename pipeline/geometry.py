import json,random,math
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import triangulate,unary_union
D=json.load(open('pipeline/model-data.json',encoding='utf8'))
def shape_mesh(p,z=0):
 vs=[];fs=[]
 for t in triangulate(p):
  if p.covers(t.representative_point()):
   n=len(vs);vs.extend([[x,y,z] for x,y in list(t.exterior.coords)[:3]]);fs.append([n,n+1,n+2])
 return {'v':vs,'f':fs}
for b in D['buildings']:
 p=Polygon(b['points'],b['holes']).buffer(0); b['mesh']=shape_mesh(p);b['center']=list(p.representative_point().coords)[0]
 if b['id']==202806571:b['name']='中正圖書館（舊圖）'
for s in D['surfaces']:s['mesh']=shape_mesh(Polygon(s['points'],s['holes']).buffer(0))
for r in D['roads']:
 r['width']=3 if r['kind'] in ['footway','path','steps','pedestrian'] else 7
 r['mesh']=shape_mesh(LineString(r['points']).buffer(r['width']/2,cap_style=2,join_style=2))
D['ground']=[shape_mesh(Polygon(p)) for p in D['boundary']]
# Scatter illustrative trees only in unbuilt, non-sport areas; individual positions are not surveyed.
cam=unary_union([Polygon(p) for p in D['boundary']])
exclude=unary_union([Polygon(b['points']).buffer(6) for b in D['buildings']]+[LineString(r['points']).buffer(r['width']/2+4) for r in D['roads']]+[Polygon(s['points']).buffer(4) for s in D['surfaces'] if s['tags'].get('natural')=='water' or s['tags'].get('leisure') in ['pitch','track','swimming_pool'] or s['tags'].get('name')=='大草坪'])
free=cam.buffer(-5).difference(exclude); random.seed(411);trees=[]
a,b,c,d=cam.bounds
for i in range(12000):
 x=random.uniform(a,c); y=random.uniform(b,d)
 if free.contains(Point(x,y)) and all((x-t[0])**2+(y-t[1])**2>70 for t in trees):trees.append([x,y,random.uniform(7,12),random.uniform(3.4,5.6)])
 if len(trees)>=950:break
D['trees']=trees
Path('pipeline/geometry.json').write_text(json.dumps(D,ensure_ascii=False),encoding='utf8')
print('Prepared',len(trees),'trees and',len(D['buildings']),'footprints')
