from pathlib import Path
import math,json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('guestSteps'):raise SystemExit()
a=math.radians(-.784)
def xy(i,j):
 return [round(299.255+i*math.cos(a)-(j-4.3)*math.sin(a),5),round(307.46+i*math.sin(a)+(j-4.3)*math.cos(a),5)]
g=next(g for g in w['groups'] if g.get('model')=='osm-202805967')
g.update(z0=18.56,h=20.77,door=xy(0,0))
g=next(g for g in w['groups']if g['n'].startswith('15 地形'))
def old(f):return any(265<x<334 and 299<y<323 and abs(z-19.776)<.001 for x,y,z in f[1:])
assert sum(map(old,g['f']))==206
g['f']=[f for f in g['f']if not old(f)]
faces=[]
def rect(x,X,y,Y,block=False):
 pts=[xy(x,y),xy(X,y),xy(X,Y),xy(x,Y),xy(x,y)]
 if block:w['collision'].append(dict(p=pts,holes=[]))
 for u,v in zip(pts,pts[1:]):faces.append(['827E76',[*u,18.561],[*u,16],[*v,16],[*v,18.561]])
rect(-29.92,29.92,-.04,14.36)
rect(-8.91,-4.4,-5.64,0,True)
rect(4.4,8.91,-5.64,0,True)
rect(-4.4,4.4,-5.53,-.04)
w['groups'].append(dict(n='37 中大會館基座',f=faces,b=[],s=[]))
sign=next(s for s in w['signs'] if s[0]=='中大會館')
sign[1:10]=[*xy(0,-.4),0,6,*xy(0,-1),299,279,19.78]
w['refined']['中大會館']=.295
if sign[0] not in w['originalNames']:w['originalNames'].append(sign[0])
w['guestSteps']=True
tmp=p.with_suffix('.guest.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
