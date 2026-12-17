"""Keep the approach clear of the projecting corner and of the adjacent bench."""
import json,math,os
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
d=w['judeDeck']
if d.get('edgeFit'):raise SystemExit()
g=next(g for g in w['groups'] if g.get('id')==268840858)
poly=next(c for c in w['collision'] if c['p']==g['p'])
g['p'][g['p'].index([405.31,-146.982])]=[404.28,-146.982]
poly['p']=g['p']
def barrier(p,q):
 x,y=p;X,Y=q;u=X-x;v=Y-y;r=math.hypot(u,v)
 a=v*.13/r;b=-u*.13/r
 return dict(p=[[x-a,y-b],[X-a,Y-b],[X+a,Y+b],[x+a,y+b],[x-a,y-b]],holes=[])
land=d['landings'][1]
assert land[6]==[394.89,-158.42]
for i in [5,7]:
 old=barrier(land[min(i,6)],land[max(i,6)])
 w['collision'].remove(old)
land[6]=[394.82,-158.20]
for i in [5,6]:w['collision'].append(barrier(land[i],land[i+1]))
D=w['dem']
def H(x,y):
 u=(x-D['x0'])/D['step'];v=(y-D['y0'])/D['step'];i=int(u);j=int(v);u-=i;v-=j
 h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
 return h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v)
seat=next(b for b in w['posts']if b==[382.7519,-160.1893,1.05])
seat[1]+=.50
z=H(*seat[:2])+.48
pieces=[b for b in next(g for g in w['groups']if g['n'].startswith('03 '))['b'] if 381.6<b[1]<383.6 and -160.7<b[2]<-159.5 and b[-1]==3.0805]
assert len(pieces)==7
for b in pieces:
 b[2]+=.5
 if b[0]=='384945':
  bottom=H(b[1],b[2])-.065
  b[3]=(z+bottom)/2;b[6]=z-bottom
 elif b[0]=='a06639':b[3]=z
 else:b[3]=z+(.53 if b[3]>23.9 else .29)
d['edgeFit']=True
tmp=p.with_suffix('.jude67.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)

