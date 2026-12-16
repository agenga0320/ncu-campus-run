from pathlib import Path
import json,os,math
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('dorm11Court'):raise SystemExit()
d=w['dem']
def terrain(x,y):
 fx=(x-d['x0'])/8;fy=(y-d['y0'])/8;i=int(fx);j=int(fy);u=fx-i;v=fy-j
 h=lambda a,b:d['h'][(j+b)*d['nx']+i+a]
 return h(0,0)+(h(1,0)-h(0,0))*u+(h(0,1)-h(0,0))*v if u+v<=1 else h(1,1)+(h(0,1)-h(1,1))*(1-u)+(h(1,0)-h(1,1))*(1-v)
F=[];B=[];S=[]
# North edge links to the red brick arcade. Positive t runs south.
def H(x,t,side):
 h=terrain(x,-239.2)+.065
 if t<=0:return terrain(x,t*-1-239.2)+.065
 if t>=11.8:return 26.025
 if side:return h+(26.025-h)*t/11.8
 return h+(25.275-h)*min(t/9.4,1)
def point(x,t,side,z=None):return [x,round(-239.2-t,5),round(H(x,t,side)if z is None else z,5)]
def quad(c,a,b,d,e):F.append([c,a,b,d,e])
def tile(l,r,a,b,c,side,z=None):
 v=[point(x,t,side,z)for x,t in [(l,a),(l,b),(r,b),(r,a)]]
 quad(c,*v)
def kerb(a,b):quad('998C7E',a,b,[*b[:2],23.65],[*a[:2],23.65])
# Grid of light slab panels, brick borders and transverse bands.
for l,r,side in [(274,284,True),(284,296,False),(296,301.86,True)]:
 xs=sorted(set([l,r]+[x for x in range(274,303,1)if l<x<r]+[x for x in [274.36,279.85,280.15,283.65,284.35,289.88,290.12,295.65,296.35,300.82,301.15]if l<x<r]))
 ts=sorted(set([-3.55,-2.8,-.8,0,1.5,1.8,3,4.5,5.7,6,7.5,9.1,9.4,10.6,11.8,12.1,13.5,15,16.2,16.5,18,18.95]))
 for i,(x,X) in enumerate(zip(xs,xs[1:])):
  for j,(t,T) in enumerate(zip(ts,ts[1:])):
   if not side and 9.4<=t<11.8:continue
   col=['D3C2AB','D9C8B1','D6C5AF'][(int(x)+j)%3]
   if X-x<=.37 or T-t<.35:col='B58470'
   if t<0:col='C2967E'
   tile(x,X,t,T,col,side)
   if x==274:kerb(point(x,t,side),point(x,T,side))
   if X==301.86:kerb(point(X,T,side),point(X,t,side))
   if T==18.95:kerb(point(x,T,side),point(X,T,side))
 for x in ([284]if l==274 else [296]if l==296 else []):
  for t,T in zip(ts,ts[1:]):
   if t>=0:kerb(point(x,t,True),point(x,T,True))
for i in range(6):
 t=9.4+.4*i;z=25.4+i*.125
 tile(284,296,t,t+.075,'E6DAC4',False,z)
 tile(284,296,t+.075,t+.4,'C4B6A1',False,z)
 quad('998D80',[284,-239.2-t,z],[296,-239.2-t,z],[296,-239.2-t,z-.125],[284,-239.2-t,z-.125])
def block(c,x,y,z,a,b,h):B.append([c,x,y,z,a,b,h,0])
# Paired low parapets with openings along the stairs.
for x in [284.13,295.87]:
 for k in range(7):
  t=9.35+k*.45;z=25.31+min(k,5)*.143
  block('ADAAA0',x,-239.2-t,z-.15,.29,.46,1.01)
  block('DFDBCB',x,-239.2-t,z+.68,.36,.46,.14)
  if k%2==0:block('C9C6BA',x,-239.2-t,z+.49,.3,.18,.39)
  w['posts'].append([x,-239.2-t,.2])
for x in [277.6,298.75]:
 y=-253.5
 block('B0A392',x,y,26.23,3.58,1.22,.43)
 block('E3D8C8',x,y,26.49,3.7,1.32,.13)
 block('685745',x,y,26.57,3.39,1.01,.06)
 for i in range(6):S.append([['50714A','65834C','597946'][i%3],x-1.37+.55*i,y,26.76,.48,.49,.39+.05*(i%3)])
 w['collision'].append(dict(p=[[x+a,y+b] for a,b in [(-1.85,-.66),(1.85,-.66),(1.85,.66),(-1.85,.66),(-1.85,-.66)]],holes=[]))
w['groups'].append(dict(n='40 男十一舍前廣場',b=B,f=F,s=S))
w['dorm11Court']=True
sg=next(s for s in w['signs']if s[0]=='男十一舍')
sg[7:9]=[281.1,-241.1]
w['refined']['男十一舍']=.255
tmp=p.with_suffix('.d11.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
print(len(F),len(B))
