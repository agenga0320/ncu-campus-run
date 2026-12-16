"""Pave the setback between the male dormitory 12 facade and the driveway."""
from pathlib import Path
import json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('dorm12Apron'):raise SystemExit()
cx,cy,c,s,z=w['dorm12Steps']
F=next(o for o in w['groups']if o['n'].startswith('15 '))['f']
def point(u,v,h=0):
 return [round(cx+c*u-s*v,5),round(cy+s*u+c*v,5),round(z+.04-.005*(v+7.8)+h,5)]
panels=[(-24.67,20.50,-7.8,-6.76),(20.50,24.72,-7.8,-4.88)]
for a,b,j,k in panels:
 P=[(a,j),(b,j),(b,k),(a,k)]
 F.append(['93958F']+[point(x,y) for x,y in P])
 for (x,y),(u,v) in zip(P,P[1:]+P[:1]):
  F.append(['797971',point(x,y),point(x,y,-.26),point(u,v,-.26),point(u,v)])
w['dorm12Apron']=panels
tmp=p.with_suffix('.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)

