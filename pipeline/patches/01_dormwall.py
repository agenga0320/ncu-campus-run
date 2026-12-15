# 女一~女四舍外圍圍牆（使用者：外圍有圍牆）。OSM 無資料、衛星看不出牆線：四棟外框凸包外推 6 m，避開幼兒園，北、東各留一門。
import json
from math import atan2
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
GATES=[(7.5,-162,3),(69,-187,3)]  # (x,y,半寬)
def build(H):
 d=json.load(open('pipeline/geometry.json',encoding='utf8'));f=json.load(open('pipeline/buildings.json',encoding='utf8'))
 nm=lambda b:f.get(str(b['id']),{}).get('name',b['name'])
 dorm=[Polygon(b['points']) for b in d['buildings'] if nm(b) in('女一舍','女二舍','女三舍','女四舍')]
 kid=[Polygon(b['points']).buffer(1.5) for b in d['buildings'] if nm(b)=='中大幼稚園']
 ring=unary_union(dorm).convex_hull.buffer(6,join_style=2).difference(unary_union(kid))
 ex=ring.exterior;boxes=[];posts=[];n=int(ex.length/1.0)
 for k in range(n):
  A,B=ex.interpolate(k*ex.length/n),ex.interpolate((k+1)*ex.length/n);mx,my=(A.x+B.x)/2,(A.y+B.y)/2
  if any(Point(mx,my).distance(Point(x,y))<r for x,y,r in GATES):continue
  g=H(mx,my);a=atan2(B.y-A.y,B.x-A.x);L=A.distance(B)+.03
  boxes+=[['c9c3b6',mx,my,g+.9,L,.25,1.8,a],['8f8a80',mx,my,g+1.84,L,.32,.08,a]];posts.append([mx,my,.25])
 for x,y,r in GATES:  # 門柱
  for s in(-1,1):
   q=ex.interpolate(ex.project(Point(x,y))+s*r)
   boxes.append(['8f8a80',q.x,q.y,H(q.x,q.y)+1.1,.45,.45,2.2,0]);posts.append([q.x,q.y,.35])
 return boxes,posts
if __name__=='__main__':  # 直接套用到網頁資料 walk114.json
 w=json.load(open('data/walk114.json',encoding='utf8'));D=w['dem']
 def H(x,y):
  fx=(x-D['x0'])/D['step'];fy=(y-D['y0'])/D['step'];i=min(max(int(fx),0),D['nx']-2);j=min(max(int(fy),0),D['ny']-2);fx-=i;fy-=j
  h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
  return h(0,0)+(h(1,0)-h(0,0))*fx+(h(0,1)-h(0,0))*fy if fx+fy<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-fx)+(h(1,0)-h(1,1))*(1-fy)
 assert all(g['n']!='14 女一至四舍圍牆' for g in w['groups']),'已套用過'
 b,p=build(H)
 w['groups'].append(dict(n='14 女一至四舍圍牆',b=b,f=[],s=[]));w['posts']+=p
 json.dump(w,open('data/walk114.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print('wall boxes',len(b),'posts',len(p))
