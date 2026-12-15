"""理學院北附樓、科三館、鴻經館及穿堂。模型以校園公尺座標繪製。"""
from pathlib import Path
from shapely.geometry import box,Polygon
from shapely.ops import unary_union
import json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if any(g['n'].startswith('22 理學院') for g in w['groups']):raise SystemExit(0)
groups={g['n'][:3]:g for g in w['groups']}
terrain=next(g for g in w['groups']if g['n'].startswith('15 地形'))
old=[f for f in terrain['f']if -7<f[1][0]<114 and 269<f[1][1]<334 and min(abs(f[1][2]-i) for i in [15.6283,16.5668,16.1865])<.001]
assert len(old)==113,len(old)
terrain['f']=[f for f in terrain['f']if f not in old]
tree=next(g for g in w['groups']if g['n'].startswith('03 林蔭'))
for t in ('b','s'):tree[t]=[b for b in tree[t]if not(3<b[1]<22 and 227<b[2]<252)]
faces=[];boxes=[]
def coords(q):return [[round(x,5),round(y,5)]for x,y in q.exterior.coords]
def add(q,z,block=True):
 pts=coords(q)
 if block:w['collision'].append(dict(p=pts,holes=[]))
 for a,b in zip(pts,pts[1:]):
  faces.append(['87827B',a+[z+.003],b+[z+.003],b+[z-3],a+[z-3]])
for k in ['012','057']:
 q=Polygon(groups[k]['p'])
 old=[c for c in w['collision']if Polygon(c['p']).equals(q) or k=='057' and box(3,302,4.6,303.3).contains(Polygon(c['p']))]
 assert len(old)==(1 if k=='012'else 2),(k,len(old))
 for c in old:w['collision'].remove(c)
def group(k,h,door,*rects):
 g=groups[k];q=unary_union([box(*r)for r in rects]);g.update(p=coords(q),holes=[],door=door,h=h)
 add(q,g['z0'])
group('012',28.12,[61.7,302.5],(29,315.85,52.6,326.55),(36.2,313.43,52.58,316.02),(52.4,311.1,66.66,326.72),(52.47,303.34,66.37,313.2),(66.23,303.39,87.1,317.39),(87,305.89,111.05,317.36),(94,317.2,111.05,320.55))
group('057',16.78,[17.65,288.65],(4.35,270.6,17.65,298.16),(9.24,298,17.65,308.8),(4.46,308.6,17.65,323.75),(17.52,314.6,20.6,323.05),(8.58,323.62,14.25,331.79),(17.56,292.09,23.32,314.81),(17.56,270.6,23.32,278.23),(17.52,278.11,21.97,285.11))
for y in [278.04,285,291.7]:add(box(22.66,y-.025,23.34,y+.605),16.5668)
groups['058'].update(h=7.95,p=coords(box(20.55,316.8,29.05,321.39)))
for x in [20.57,28.52]:
 for y in [316.8,320.86]:add(box(x,y,x+.51,y+.53),15.6283)
s2=groups['004']
q=unary_union([box(2.4,226.85,16.78,246.8),box(11.43,246.71,21.13,251.64)])
add(q,s2['z0'])
s2['p']=coords(Polygon(s2['p']).union(q).union(box(16,227,21.13,247)))
for j in range(6):
 y=228.58+j*3.566;add(box(20.17,y-.35,20.98,y+.35),20.4189)
def terrain_z(x,y):
 d=w['dem'];i=(x-d['x0'])/d['step'];j=(y-d['y0'])/d['step'];a,b=int(i),int(j);u,v=i-a,j-b
 def t(s,r):return d['h'][(b+r)*d['nx']+a+s]
 return (t(0,0)*(1-u-v)+u*t(1,0)+v*t(0,1) if u+v<=1 else t(1,1)*(u+v-1)+(1-u)*t(0,1)+(1-v)*t(1,0))
def path(x,X,y,Y):
 for j in range(y,Y):
  pt=lambda a,b:[a,b,round(terrain_z(a,b)+.065,5)]
  faces.append(['C6BBAB' if j%4 else 'BEB5A7',pt(x,j),pt(X,j),pt(X,j+1),pt(x,j+1)])
path(23.73,27.83,299,337);path(16.8,21.2,228,247)
w['paths'].append([[25.78,299],[25.78,319],[25.78,337]])
for x,y,width,z in [(61.7,302.53,8.8,16.19)]:
 for j in range(5):boxes.append(['A59887',x,y-.18-j*.36,z-.64-.17*j,width+.4*j,.37,1.26,0])
w['groups'].append(dict(n='22 理學院附樓及穿堂地坪',f=faces,b=boxes,s=[]))
for n,x,y,a,width,tx,ty,q,r,z in [('鴻經館',61.7,302.18,0,6,63,305,51,275,16.1865),('科三館',23.59,288.6,1.5708,5,20,290,50,284,16.5668),('科三館穿堂',24.85,321.7,3.14159,5,24.95,319,25.6,335,15.6283)]:
 s=next(o for o in w['signs']if o[0]==n);s[1:10]=[x,y,a,width,tx,ty,q,r,z];w['refined'][n]={'鴻經館':.295,'科三館':.213,'科三館穿堂':.139}[n]
s=next(o for o in w['signs']if o[0].startswith('科學二館'));s[5:9]=[18,236,46,257];w['refined'][s[0]]=.249
tmp=p.with_suffix('.sc.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
