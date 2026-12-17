"""Recess the south stairs without moving the public walkway or its centreline."""
import json,math,os
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
d=w['judeDeck']
if d.get('southStair'):raise SystemExit()
# Same parameters as build_jude.py (metres, east/north).
stairs=[389.36, 392.1, -159.62, 17, 0.16, 0.269]
land=[[383.12, -144.89], [388.97, -155.49], [389.36, -155.92], [389.36, -155.2], [392.1, -155.2], [392.1, -158.42], [394.89, -158.42], [399, -154.3], [392, -142.82]]
def barrier(a,b,t=.13):
 x,y=a;X,Y=b;u=X-x;v=Y-y;r=math.hypot(u,v)
 a=v*t/r;b=-u*t/r
 return dict(p=[[x-a,y-b],[X-a,Y-b],[X+a,Y+b],[x+a,y+b],[x-a,y-b]],holes=[])
for x,y,X,Y in [(388.97,-155.49,391.02,-158.42),(391.02,-158.42,393,-158.42),(393,-158.42,393,-162.96),(396.55,-158.42,396.55,-162.96),(396.55,-158.42,399,-154.3)]:
 w['collision'].remove(barrier((x,y),(X,Y)))
d['landings'][1]=land+[land[0]]
d['southStair']=stairs
for i in (1,5,6):w['collision'].append(barrier(land[i],land[i+1]))
x,X,y,n,rise,run=stairs
for u in (x,X):w['collision'].append(barrier((u,y),(u,y+n*run)))
# Retire the two separate low treads, including their risers. All new treads
# now come from the building, with a tile apron over the remaining verge.
g=next(g for g in w['groups'] if g['n'].startswith('64 '))
f=g['f'];num=len(f)
f[:]=[a for a in f if not(a[0] in ('898982','B9B7AF') and -163.61<a[1][1]<-162.94 and 392.99<a[1][0]<396.56)]
assert num-len(f)==10
D=w['dem']
def H(x,y):
 u=(x-D['x0'])/D['step'];v=(y-D['y0'])/D['step'];i=int(u);j=int(v);u-=i;v-=j
 h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
 return h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v)
def pos(i,j):
 a=x-.077+(X-x+.154)*i/5
 b=y-.02+(j/3)*(-161.24+.495*(a-x)-y)
 return [a,b,round(H(a,b)+.098,6)]
for i in range(5):
 for j in range(3):
  q=[pos(i,j),pos(i,j+1),pos(i+1,j+1),pos(i+1,j)]
  f.append(['C2B6A7' if (i+j)%2 else 'CEBFAA',*q])
  for k in range(4):
   if (k==0 and i==0) or (k==1 and j==2) or (k==2 and i==4):
    u,v=q[k:k+2];f.append(['A09585',u[:2]+[u[2]-.18],v[:2]+[v[2]-.18],v,u])
tmp=p.with_suffix('.jude66.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)

