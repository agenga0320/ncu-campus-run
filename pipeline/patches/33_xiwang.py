"""曦望居 A 棟平台與北側穿堂。保留男十二舍部分，移除重疊的舊入口封板。"""
from pathlib import Path
import json,os
from shapely.geometry import box,Polygon
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('xiPlatforms'):raise SystemExit(0)
old=next(g for g in w['groups']if g['n'].startswith('08 曦望'))
old['b']=old['b'][4:8];old['f']=old['f'][6:12]
t=next(g for g in w['groups']if g['n'].startswith('03 林'))
pts=[(233.7586,342.4097),(239.6052,341.8038)]
def near(x,y,r):return any((x-a)**2+(y-b)**2<r*r for a,b in pts)
for k in ('b','s'):t[k]=[b for b in t[k] if not near(*b[1:3],2)]
w['posts']=[v for v in w['posts']if not near(*v[:2],.12)]
terrain=next(g for g in w['groups']if g['n'].startswith('15 地'))
def inside(f):
 x,y,z=map(lambda a:sum(a)/len(a),zip(*f[1:]))
 return (250<x<264.4 and 340.47<y<348.5) or (255.6<x<264 and 308.85<y<315.18)
terrain['f']=[f for f in terrain['f']if not inside(f)]
def block(x,y,X,Y):
 w['collision'].append(dict(p=[list(q)for q in box(x,y,X,Y).exterior.coords],holes=[]))
block(222.6,296,237.94,326.3)
for j in range(7):
 y=300.4+j*3.83;block(240,y-.26,240.52,y+.26)
for y in (304.66,319.35):block(243.3,y-1.79,252.1,y+1.79)
B=[];F=[]
def rect(c,x,X,y,Y,z,H):B.append([c,(x+X)/2,(y+Y)/2,z-H/2,X-x,Y-y,H,0])
for X,Y,L,W in [(257.7,344.5,11.35,7.8),(259.81,312,7.48,6)]:
 for side in (-1,1):
  a=Y+side*W/2;block(X-L/2,a-.26,X+L/2,a+.26)
  rect('796E61',X-L/2,X+L/2,a-.13,a+.13,20.135,1.67)
 for j in range(4):
  x=X+(j/3-.5)*(L-.44)
  for side in [-1,1]:
   y=Y+side*W/2;rect('8D8275',x-.26,x+.26,y-.32,y+.32,20.14,1.68)
# Ramped east approach and paved court; z is shared with ground().
w['xiPlatforms']=[[231,241,253,263.52,337.58,355.54,19.91,19.24,19.60],[237.77,238,257,264,299.23,325.1,20.181,20.15,19.80]]
for k,(a,b,c,d,y,Y,z,left,right) in enumerate(w['xiPlatforms']):
 for x,X,h,H in [(a,b,left,z),(b,c,z,z),(c,d,z,right)]:
  if k and X<=257:continue
  ys=[y,Y] if not k else [308.96,315.04]
  if not k:ys=[y,340.6,341.05,347.95,348.4,Y]
  for i,(v,V) in enumerate(zip(ys,ys[1:])):
   color='A06B52' if i in (1,3) else ('BEAF9C' if i%2 else 'CEC4B1')
   for j in range(8):
    l=x+(X-x)*j/8;r=x+(X-x)*(j+1)/8
    u=h+(H-h)*j/8;m=h+(H-h)*(j+1)/8
    F.append([color if j%2 else ('C9BFAC' if i not in (1,3) else 'A47660'),[l,v,u],[r,v,m],[r,V,m],[l,V,u]])
  for v in [ys[0],ys[-1]]:F.append(['927C69',[x,v,h],[X,v,H],[X,v,18.4],[x,v,18.4]])
# Benches and planting strips beside the north approach
for y in [339.43,349.31]:
 for x in [239.8,246.95]:
  rect('91725E',x-2.26,x+2.26,y-.54,y+.54,20.31,1.1)
  rect('CFB69B',x-2.31,x+2.31,y-.57,y+.57,20.4,.1)
  for j in range(7):rect('587D48' if j%2 else '648B55',x-2.15+j*.62,x-1.55+j*.62,y-.42,y+.42,20.72+.08*(j%3),.34+.08*(j%3))
  block(x-2.31,y-.57,x+2.31,y+.57)
w['groups'].append(dict(n='33 曦望居穿堂與平台',f=F,b=B,s=[]))
for n,a,b,x,y,X,Y,pitch in [('曦望居北側穿堂',252,344.5,243.6,344.56,257,344.5,.078),('曦望居中庭',256.4,312,251.5,311.97,240,312,.038)]:
 w['signs'].append([n,a,b,0,5,X,Y,x,y,20]);w['refined'][n]=pitch;w['originalNames'].append(n)
tmp=p.with_suffix('.xi.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
