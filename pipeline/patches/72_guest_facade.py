"""中大會館南立面。只補上突出的磚柱、牆面與空調罩，保留台階、車道及原有東側折返斜坡。"""
from pathlib import Path
import math,json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('guestFacade'):raise SystemExit()
assert w['guestCloud']
a=math.radians(-.784)
def xy(i,j):
    return [round(299.255+i*math.cos(a)-(j-4.3)*math.sin(a),5),round(307.46+i*math.sin(a)+(j-4.3)*math.cos(a),5)]
def cover(i,j,depth):
    w['collision'].append(dict(p=[xy(i,0),xy(i,-depth),xy(j,-depth),xy(j,0),xy(i,0)],holes=[]))
cover(6.51,7.54,1.55)
for sign in (1,-1):
    start=7.54 if sign>0 else 14.16
    cover(sign*start,sign*29.87,.185)
    for i in (1,3,5):
        m=7.64+3.626*i
        if m>start:cover(sign*(m-.207),sign*(m+.207),.469)
    for i in (0,2,4,6):
        m=7.64+3.626*i
        for d in ([1]if i==0 else [-1]if i==6 else [-1,1]):
            if m+d*1.25>=start:
                cover(sign*max(start,m+d*.12),sign*max(start,m+d*1.25),.891)
w['guestFacade']=True
tmp=p.with_suffix('.facade.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)
