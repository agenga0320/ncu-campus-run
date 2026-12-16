"""Re-register the hilltop doorway and elevated north footbridge of Dorm 13.
All walls, rails and deck geometry are in the 3MF. Group 46 carries only
the approach paving, also used to sample the walking height.
"""
from pathlib import Path
import os,json,math
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if 'dorm13Deck' in w:raise SystemExit()
key='male-dorm13'
g=next(o for o in w['groups'] if o.get('model')==key)
skirt=next(o for o in w['groups'] if o['n'].startswith('15 '))
site=next(o for o in w['groups'] if o['n'].startswith('46 '))
def obsolete(f):
 return f[0]=='A76650' and 409<f[1][0]<480 and -199<f[1][1]<-116
assert sum(map(obsolete,skirt['f']))==76
skirt['f']=[f for f in skirt['f'] if not obsolete(f)]
assert len(site['f'])==40
site['f']=F=[]
c=next(c for c in w['collision'] if c['p']==g['p'])
outline=[[410.75,-145.86],[409.42,-145.19],[408.75,-143.59],[409.24,-141.99],[410.95,-141.03],[412.54,-141.42],[413.4,-142.59],[414.73,-142.59],[414.73,-139.05],[428.27,-139.05],[428.27,-139.54],[434.89,-139.54],[434.89,-135.08],[444.66,-135.08],[444.66,-139.34],[458.16,-139.34],[458.16,-120.01],[473.5,-120.01],[474.85,-118.96],[476.58,-119.6],[476.58,-160.3],[477.44,-160.3],[477.44,-181.19],[473.93,-181.19],[473.93,-184.56],[472.39,-185.74],[470.89,-184.65],[460.01,-184.65],[459.99,-160.3],[462.28,-160.3],[462.28,-157.19],[444.58,-157.19],[444.58,-160.9],[448.18,-160.9],[448.18,-191.9],[445.11,-191.9],[445.11,-195.64],[443.55,-197.15],[442.13,-196.47],[432.27,-196.47],[432.27,-160.9],[435.02,-160.9],[435.02,-157.33],[410.75,-157.39],[410.75,-145.86]]
c['p']=g['p']=outline
g.update(door=[410.75,-150.42],z0=6.35,h=30.02)
w['terrainFit'][key]=2.485
s=next(s for s in w['signs'] if s[0]=='男13舍')
s[1:]=[407.68,-150.42,-1.5708,6,410.75,-150.42,398.85,-151.65,20.852]
w['refined'][s[0]]=.252
w['dorm13Deck']=[437.82,441.61,-135.08,-130.35,-120.361,17.524,14.368]
def rect(x,X,y,Y):w['collision'].append(dict(p=[[x,y],[x,Y],[X,Y],[X,y],[x,y]],holes=[]))
for x in [437.82,441.34]:rect(x,x+.27,-134.99,-120.32)
rect(405.92,410.75,-157.43,-156.98)
for y in [-156.573,-145.28]:w['posts'].append([407.935,y,.066])
d=w['dem']
def ground(x,y):
 u=(x-d['x0'])/8;v=(y-d['y0'])/8;i=math.floor(u);j=math.floor(v);u-=i;v-=j
 h=lambda a,b:d['h'][(j+b)*d['nx']+i+a]
 return h(0,0)*(1-u-v)+h(1,0)*u+h(0,1)*v if u+v<=1 else h(1,1)*(u+v-1)+h(0,1)*(1-u)+h(1,0)*(1-v)
def grid(xs,ys,z):
 for i,(x,X) in enumerate(zip(xs,xs[1:])):
  for j,(y,Y) in enumerate(zip(ys,ys[1:])):
   pts=[[a,b,round(z(a,b),6)] for a,b in [(x,y),(X,y),(X,Y),(x,Y)]]
   F.append(['A49B8C' if (i+j)%2 else 'A69C8B',*pts])
   for k,outer in enumerate([j==0,i==len(xs)-2,j==len(ys)-2,i==0]):
    if outer:
     a,b=pts[k],pts[(k+1)%4]
     F.append(['8F8273',a,b,b[:2]+[b[2]-.7],a[:2]+[a[2]-.7]])
# Smooth the last metres of both approaches; the mesh covers the landing.
grid([402.8,403.8,404.8,405.8,406.86],[-157,-155,-153,-151,-149,-147,-145,-144.01],lambda x,y:max(ground(x,y)+.045,20.852+(406.86-x)*.024))
grid([437.82,439.71,441.61],[-120.361,-119.4,-118.4,-117.4],lambda x,y:14.368+(ground(x,-117.4)+.065-14.368)*(y+120.361)/2.961)
tmp=p.with_suffix('.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)

