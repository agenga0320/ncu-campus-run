"""教學研究綜合大樓。依北翼、南翼、圓形講堂、外梯與電梯分開設定碰撞，保留中庭通道。"""
import json,os,math
from pathlib import Path
from shapely.geometry import Polygon,box,Point
from shapely.ops import unary_union
root=Path(__file__).resolve().parents[2]
def read(path):return json.loads(path.read_bytes())
def save(path,data,**kw):
 tmp=path.with_suffix('.tr.tmp')
 tmp.write_text(json.dumps(data,ensure_ascii=False,**kw),encoding='utf8')
 os.replace(tmp,path)
path=root/'data/walk114.json';models=root/'data/models.json'
w=read(path);lst=read(models);key='teaching-research'
model=next(e for e in lst['models'] if e['model']==key)
g=next(e for e in w['groups'] if e.get('model')==key)
name=g['n'][4:];sign=next(s for s in w['signs']if s[0]==name)
config=read(root.parent/'taiwan-buildings-3d/ncu-refined/ncu-teaching-research/info.json')
placement=[*config['center_m'],config['ground_m'],config['angle_deg'],1/config['scale_mm_per_m'],config['base_mm']]
if model['placement']!=placement:
 model['placement']=placement;model['sha256']=''
model.pop('shift',None)
# Only the ground plan obstructs walking. The elevated bridge is open below.
north=unary_union([box(-50,45,-15,66.79),Point(-11.5,49.48).buffer(8.5),Point(-11.5,49.48).buffer(11.14).intersection(box(-23,37,-11.45,49.48))])
south=unary_union([box(-50,8.2,-15,21.25),box(-37.91,21,-27,26.65),Point(-37.89,24.64).buffer(2.12)])
def ring(p):return [[round(x,5),round(y,5)]for x,y in p.exterior.coords]
new=[dict(p=ring(p),holes=[])for p in [north,south]]
if not all(q in w['collision'] for q in new):
 old=Polygon(g['p']).buffer(.15)
 hits=[c for c in w['collision']if old.contains(Polygon(c['p']))and Polygon(c['p']).area>500]
 assert len(hits)==1
 w['collision'].remove(hits[0]);w['collision'].extend(new)
terrain=next(q for q in w['groups'] if q['n'].startswith('15 地形接合'))
def old_wall(face):
 return all(-54<x<-5 and 16<y<56 for x,y,z in face[1:])and any(abs(z-22.0992)<.001 for x,y,z in face[1:])
terrain['f']=[f for f in terrain['f']if not old_wall(f)]
g.update(p=ring(box(-50,8.5,-15,66.5).union(Point(-11.5,49.48).buffer(8.5))),holes=[],z0=config['ground_m'],h=26.083,door=[-50,33],passage=1)
sign[1:10]=[-50,33,-math.pi/2,6,-32,35,-81,33,20.77];w['refined'][name]=.282
save(path,w,separators=(',',':'));save(models,lst,indent=1)
