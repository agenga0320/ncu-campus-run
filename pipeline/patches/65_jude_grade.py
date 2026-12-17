"""Carry the south steps to the downhill path and taper the lip by dorm 13."""
import json,os
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w['judeDeck'].get('grade'):raise SystemExit()
D=w['dem']
def H(x,y):
 u=(x-D['x0'])/D['step'];v=(y-D['y0'])/D['step'];i=int(u);j=int(v);u-=i;v-=j
 h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
 return h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v)
f=next(g for g in w['groups'] if g['n'].startswith('64 '))['f']
def slab(q,c):
 f.append([c,*q])
 for a,b in zip(q,q[1:]+q[:1]):f.append(['898982',a[:2]+[a[2]-.68],b[:2]+[b[2]-.68],b,a])
for i,z in enumerate([22.416,22.585]):
 y=-163.596+.318*i
 slab([[393,y,z],[396.55,y,z],[396.55,y+.318,z],[393,y+.318,z]],'B9B7AF')
xs=[(402.8,20.987248),(403.8,20.92544),(404.8,20.90144),(405.8,20.87744),(406.86,20.852),(407.96,20.852),(408.88,20.852)]
def pt(pair,i):
 x,z=pair;y=-144.01+i*.89
 return [x,y,round((1-i/4)*z+i/4*(H(x,y)+.051),5)]
for i in range(4):
 for j,(a,b) in enumerate(zip(xs,xs[1:])):slab([pt(a,i),pt(b,i),pt(b,i+1),pt(a,i+1)],'B1AA9C' if (i+j)%2 else 'B5AA97')
w['judeDeck']['grade']=True
tmp=p.with_suffix('.jude.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)

