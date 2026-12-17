"""Connect the west steps with the paved forecourt shown in the NLSC orthophoto."""
from pathlib import Path
import os,json,math
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w['judeDeck'].get('plaza'):raise SystemExit()
D=w['dem']
def H(x,y):
 u=(x-D['x0'])/D['step'];v=(y-D['y0'])/D['step'];i=int(u);j=int(v);u-=i;v-=j
 h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
 return h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v)
g=next(g for g in w['groups']if g['n'].startswith('03 '))
for x,y,dx,dy in [(370.2354,-140.4247,3.94,5.26),(369.8753,-146.5378,3.48,-1.48),(362.4753,-139.5378,0,22.1)]:
 for b in g['b']+g['s']:
  if abs(b[1]-x)<1.61 and abs(b[2]-y)<1.15:
   b[1]+=dx;b[2]+=dy;b[3]+=H(x+dx,y+dy)-H(x,y)
 for b in w['posts']:
  if b[:2]==[x,y]:b[0]+=dx;b[1]+=dy
for s in w['signs']:
 if s[0]=='男13舍':s[7:9]=[401.9,-156.98];w['refined'][s[0]]=.478
 if s[0]=='據德樓':s[7:9]=[365.73,-144.79];w['refined'][s[0]]=.193
f=[]
def point(x,y):return [round(x,4),round(y,4),round(H(x,y)+.109,5)]
for i in range(20):
 for j in range(35):
  x=357.6+.75*i;y=-146.04+.75*j
  if j==0 and i<6:continue
  c=['CBBEAB','D2C5B5','D4C9B8','CDC1AF','CFC2B1'][(i*73+j*11+i*j)%5]
  X=x+.75;Y=y+.75
  for a,A,b,B,col in [(x,x+.024,y,Y,'A29281'),(x+.024,X,y,y+.024,'A29281'),(x+.024,X,y+.024,Y,c)]:
   f.append([col,point(a,b),point(A,b),point(A,B),point(a,B)])
  for a,b,u,v in [(x,y,X,y),(X,y,X,Y),(X,Y,x,Y),(x,Y,x,y)]:
   if a==u and (a==357.6 or a==372.6) or b==v and (j==0 or j==34 or j==1 and i<6):
    m=point(a,b);n=point(u,v)
    f.append(['AEA491',m[:2]+[m[2]-.22],n[:2]+[n[2]-.22],n,m])
w['groups'].append(dict(n='64 據德樓西廣場',f=f,b=[],s=[]))
w['judeDeck']['plaza']=True
tmp=p.with_suffix('.jude.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)

