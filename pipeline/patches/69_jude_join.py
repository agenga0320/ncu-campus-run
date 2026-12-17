"""Finish the inner edge at the round stair tower, and match the apron grade."""
import json,os
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w['judeDeck'].get('towerEdge'):raise SystemExit()
f=next(g for g in w['groups']if g['n'].startswith('64 '))['f']
D=w['dem']
def H(x,y):
 u=(x-D['x0'])/D['step'];v=(y-D['y0'])/D['step'];i=int(u);j=int(v);u-=i;v-=j
 h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
 return h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v)
def patch(x,y):
 alpha=max(0,min(1,(y+140.48)*1.25+max(0,x-407.96)*.82))
 return [x,y,round(H(x,y)+.056+.058*alpha,6)]
for i,face in enumerate(f):
 if face[0] not in ('A98A76','CEBFAB','D7CAB7','A09585') or face[1][0]<405:continue
 for v in face[1:]:
  x,y,z=v
  if y<-139.5:v[2]=patch(x,y)[2]-(.23 if z<H(x,y) else 0.)
# Carry the neutral stone edging to the tower plinth. Stop below the doorway.
rows=[(408.81,-140.48,408.78,-142.34),(409.06,-140.72,409.28,-141.91),(409.62,-140.48,410.11,-141.49),(411.42,-140.04,411.53,-141.19),(414.96,-139.04,414.46,-141.15)]
for a,b in zip(rows,rows[1:]):
 def point(row,t):return patch(row[0]*(1-t)+row[2]*t,row[1]*(1-t)+row[3]*t)
 for j in range(3):
  t=j/3;u=(j+1)/3
  f.append(['BFB5A6' if j%2 else 'C5BAA9',point(a,t),point(a,u),point(b,u),point(b,t)])
w['judeDeck']['towerEdge']=True
tmp=p.with_suffix('.jude69.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
