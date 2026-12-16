from pathlib import Path
from shapely.geometry import Polygon,box
import json,os
root=Path(__file__).resolve().parents[2]
p=root/'data/walk114.json';w=json.loads(p.read_bytes())
if w.get('xiArcade'):raise SystemExit(0)
w['xiArcade']=True
g=next(g for g in w['groups']if g['n'].startswith('33 曦'))
g['f']=g['f'][:-10];g['b']=[b for b in g['b'] if b[2]>330]
def keep(c):
 q=Polygon(c['p'])
 return not (box(222,295,265,326.4).contains(q) and q.area<500)
w['collision']=[c for c in w['collision'] if keep(c)]
target=next(c for c in w['collision']if c['p'][0]==[252.0691,340.5458])
q=Polygon(target['p']).difference(box(225,278,265,302)).difference(box(254.5,300,265,315))
target['p']=list(q.exterior.coords)
def block(x,y,X,Y):w['collision'].append(dict(p=list(box(x,y,X,Y).exterior.coords),holes=[]))
info=json.loads((root.parent/'taiwan-buildings-3d/ncu-refined/ncu-osm-202805969/info.json').read_bytes())
for x,y in info['columns_m']:block(x-.33,y-.33,x+.33,y+.33)
for x,y,L,D in [(226.6,310.8,4.32,17.2),(238.9,321.2,13.84,2.1),(251.9,320.7,4.3,2.6)]+[(i,318.84,3.56,.89)for i in [233.7,240.3,247]]:
 block(x-L/2,y-D/2,x+L/2,y+D/2)
t=next(g for g in w['groups']if g['n'].startswith('15 地'))
def old(f):
 x,y,z=map(lambda a:sum(a)/len(a),zip(*f[1:]))
 return 224.9<x<264 and 281<y<302.1 or 254<x<264 and 302<y<315.1
t['f']=[f for f in t['f']if not old(f)]
# Paved aprons ease the two grade changes into the arcade.
w['xiPlatforms']=w['xiPlatforms'][:1]
for k in range(2):
 for j in range(14):
  a,b=(225+j*2.75,225+(j+1)*2.75) if k==0 else (282.5+j*2.32,282.5+(j+1)*2.32)
  points=[[a,279.4,19.97],[b,279.4,19.97],[b,282.57,20.155],[a,282.57,20.155]] if not k else [[263.52,a,20.155],[264.9,a,19.85],[264.9,b,19.85],[263.52,b,20.155]]
  g['f'].append(['B39881' if j%3==0 else 'C9B9A8',*points])
s=next(s for s in w['signs'] if s[0]=='曦望居中庭');s[5:9]=[246,318,246,301];w['refined'][s[0]]=.125
w['signs'].append(['曦望居南側騎樓',244,282.4,0,5,243,293,242.3,277,19.9]);w['originalNames'].append('曦望居南側騎樓');w['refined']['曦望居南側騎樓']=.089
tmp=p.with_suffix('.arc.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
