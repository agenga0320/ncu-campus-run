"""Fit the two levels of 曦望居 to the slope without sealing the north passage."""
import json, os
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('xiFooting'):raise SystemExit()
xi=next(g for g in w['groups']if g.get('model')=='osm-202805969')
skirt=next(g for g in w['groups']if g['n'].startswith('15 '))
platform=next(g for g in w['groups']if g['n'].startswith('33 曦'))
z=xi['z0']
F=[];B=[]
def block(c,x,X,y,Y,b,t):
 B.append([c,(x+X)/2,(y+Y)/2,(b+t)/2,X-x,Y-y,t-b,0])
# Existing foundation outlines follow the actual model, including recesses.
# Northern skirt had inherited the deck offset, leaving its upper edge below the walls.
count=0
for f in skirt['f']:
 if not (199<f[1][0]<265 and 280<f[1][1]<373 and abs(f[1][2]-(z-2.78))<.001):continue
 assert len(f)==5 and abs(f[2][2]-f[1][2])<.001
 count+=1
 for v in f[1:3]:v[2]=z+.055
 for v in f[3:]:v[2]=min(v[2],14.8)
 f[0]='958879'
assert count==97,count
# Extend the slab down behind the courtyard edge and the open colonnade.
for x,X,y,Y in [(222.61,257.03,297.52,325.08),(224.85,263.55,282.515,300.165),(255.77,263.55,299.76,315.16)]:
 block('948675',x,X,y,Y,14.9,z-.006)
# South and north jambs are independent, leaving the entire usable opening clear.
for t in platform['b']:
 if t[0] in ['796E61','8D8275']:
  t[3]=(14.85+z+.075)/2;t[6]=z+.075-14.85
  t[0]='9A5844' if t[4]<1 else 'AD705C'
for y in [340.6,348.4]:
 block('E0CDAE',252.01,263.39,y-.174,y+.174,z-.18,z-.036)
 block('857668',252.015,263.385,y-.182,y+.182,15.23,16.57)
 for i in range(4):
  x=257.7+(i/3-.5)*10.91
  block('8D8275',x-.294,x+.294,y-.355,y+.355,15.15,16.67)
  block('CFBEA7',x-.305,x+.305,y-.362,y+.362,16.67,16.785)
# Side returns at the pass-through and capped east end of the raised paving.
block('958879',255.23,262.15,348.49,349.0,14.85,z+.03)
block('958879',254.46,263.46,337.68,340.49,14.85,z+.03)
# Match the west landing to the new DEM, keeping the paving slightly above ground.
a,b,c,d,j,k,h,l,r=w['xiPlatforms'][0]
for f in platform['f']:
 for v in f[1:]:
  x,y,t=v
  if y>330 and x<b and t>15:v[2]=round(t+(16.025-l)*(b-x)/(b-a),6)
w['xiPlatforms'][0][7]=16.025
for x,t in [(a,16.025)]:F.append(['928576',[x,j,t],[x,k,t],[x,k,14.8],[x,j,14.8]])
# Flared apron follows the road along the eastern side, all the way to the corner.
D=w['dem']
def H(x,y):
 u=(x-D['x0'])/8;v=(y-D['y0'])/8;i=int(u);j0=int(v);u-=i;v-=j0
 h=lambda a,b:D['h'][(j0+b)*D['nx']+i+a]
 return h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v)
for f in platform['f']:
 for v in f[1:]:
  x,y,t=v
  if abs(x-264.9)<.001 and y<316:v[2]=H(x,y)+.048
  if abs(y-279.4)<.001:v[2]=H(x,y)+.048
# Keep the deck level up to the last piers, then drape its apron to the road.
def east(x,y):
 return max(H(x,y)+.09,h+(H(d,y)+.09-h)*max(0,(x-259)/(d-259)))
for f in platform['f']:
 for v in f[1:]:
  x,y,t=v
  if y>330 and x>=c and t>15:v[2]=round(east(x,y),6)
 if f[2][0]==d and f[1][1]>330 and f[3][2]>15:
  u,v=f[2:4]
  F.append(['928576',u,v,[d,v[1],14.8],[d,u[1],14.8]])
for f in platform['f']:
 if abs(f[2][0]-264.9)<.001:
  _,A,B0,C,E=f
  F.append(['948675',B0,C,[C[0],C[1],14.8],[B0[0],B0[1],14.8]])
  if abs(C[1]-314.98)<.1:F.append(['948675',C,E,[E[0],E[1],14.8],[C[0],C[1],14.8]])
w['xiFooting']=True
w['groups'].append(dict(n='45 曦望居高差基座',b=B,f=F,s=[]))
tmp=p.with_suffix('.xi.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)
