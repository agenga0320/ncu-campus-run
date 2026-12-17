"""Follow the exterior of dorm 13's round stair tower on the north continuation."""
from pathlib import Path
import math,json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w['judeDeck'].get('northLink'):raise SystemExit()
route=next(t for t in w['paths'] if [389.3962,-162.9197] in t)
i=route.index([413.8583,-138.9694])
assert route[i+1]==[407.0767,-144.4649]
route[i:i+1]=[[414.45,-136.0],[413.88,-137.76],[410.94,-138.63],[408.32,-139.37],[407.03,-140.79]]
# Fan out the paving from the previously sloped apron to the existing north walk.
# The turn is on crossfall. Do not level the terrain or raise dorm 13.
D=w['dem']
def H(x,y):
 u=(x-D['x0'])/D['step'];v=(y-D['y0'])/D['step'];i=int(u);j=int(v);u-=i;v-=j
 h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
 return (h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v))
f=next(g for g in w['groups'] if g['n'].startswith('64 '))['f']
# Ordered cross sections. Each row is interpolated in pairs to avoid overlap at the bend.
sections=[(405.69,-140.48,408.81,-140.48),(406.19,-139.02,409.06,-140.72),(407.74,-137.96,409.62,-140.48),(410.55,-137.17,411.42,-140.04),(412.72,-136.54,414.96,-139.04),(413.03,-135.76,415.93,-136.32)]
def at(a,b,t):return [i+t*(j-i) for i,j in zip(a,b)]
def pos(q,u):
 x,y=at(q[:2],q[2:],u)
 return [round(x,6),round(y,6),round(H(x,y)+.114,6)]
for j,(a,b) in enumerate(zip(sections,sections[1:])):
 n=math.ceil(max(math.dist(a[:2],b[:2]),math.dist(a[2:],b[2:]))/.64)
 for i in range(n):
  row=at(a,b,i/n);nxt=at(a,b,(i+1)/n)
  for k in range(6):
   tile=[pos(row,k/6),pos(row,(k+1)/6),pos(nxt,(k+1)/6),pos(nxt,k/6)]
   f.append([('A98A76' if k in (0,5) else ('CEBFAB' if (i+k)%2 else 'D7CAB7')),*tile])
   for edge in [0,1,2,3]:
    if edge==1 and k==5 or edge==3 and k==0 or edge==0 and i==0 and j==0 or edge==2 and j==len(sections)-2 and i==n-1:
     x,y=tile[edge],tile[(edge+1)%4]
     f.append(['A09585',x[:2]+[x[2]-.23],y[:2]+[y[2]-.23],y,x])
w['judeDeck']['northLink']=True
tmp=p.with_suffix('.jude68.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)

