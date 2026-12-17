"""南側《坐雲飛想》已併入會館模型。依校方照片與空拍將車道移到階前，保留兩端路口。"""
from pathlib import Path
import json,math,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if w.get('guestCloud'):raise SystemExit()
g=next(g for g in w['groups']if g['n']=='44 坐雲飛想')
g.update(f=[],b=[],s=[])
a=math.radians(-.784)
def xy(i,j):
    return [round(299.255+i*math.cos(a)-(j-4.3)*math.sin(a),5),round(307.46+i*math.sin(a)+(j-4.3)*math.cos(a),5)]
def block(coords):
    v=[xy(*pt)for pt in coords]
    w['collision'].append(dict(p=v+[v[0]],holes=[]))
def rect(l,r,b,t):block([(l,b),(r,b),(r,t),(l,t)])
g=next(g for g in w['groups']if g['n'].startswith('37 '))
g['f']=g['f'][:4]
for l,r in [(-8.91,-4.4),(4.4,8.91)]:
    w['collision'].remove(dict(p=[xy(l,-5.64),xy(r,-5.64),xy(r,0),xy(l,0),xy(l,-5.64)],holes=[]))
# Keep the flared staircase and the gap behind the cloud wheel clear.
block([(-14.16,-5.52),(-11.47,-5.69),(-5.29,-5.69),(-4.43,-2.69),(-4.43,0),(-14.16,0)])
block([(4.43,-3.57),(5.32,-5.54),(5.41,-5.99),(7.45,-5.99),(7.45,-4.43),(7.08,-3.78),(7.08,-3.57)])
rect(4.36,6.51,-1.55,0)
rect(-.037,.037,-5.45,-2.65)
rect(7.05,18.748,-3.38,-3.18)
rect(9.77,20.68,-5.56,-5.44)
rect(20.6,20.71,-5.46,-.65)
rect(6.51,7.64,-.475,0)

# Survey line 19 ran beneath the former landing. Taper to original intersections.
route=w['paths'][19]
i=route.index([333.9527,298.0522]);assert route[i+1]==[265.6323,300.9493]
route[i+1:i+1]=[[322,293.079],[284,293.599]]
# Relocate the trees with the verge. Two earlier edits moved crowns but left posts behind.
furn=next(g for g in w['groups'] if g['n'].startswith('03 '))
D=w['dem']
def H(x,y):
    u=(x-D['x0'])/8;v=(y-D['y0'])/8;i=int(u);j=int(v);u-=i;v-=j
    h=lambda a,b:D['h'][(j+b)*D['nx']+i+a]
    if u+v<=1:return h(0,0)*(1-u-v)+h(1,0)*u+h(0,1)*v
    return h(1,1)*(u+v-1)+h(1,0)*(1-v)+h(0,1)*(1-u)
for ox,x,y,Y in [(278.2873,278.2873,294.7075,289.38),(287.2792,287.2792,294.3262,287.82),
                (296.2711,290.9711,293.9449,287.73),(305.263,310.563,293.5636,287.52),(314.255,314.255,293.1824,287.38)]:
    post=next(p for p in w['posts'] if p[:2]==[ox,y])
    post[:2]=[x,Y]
    trunk=next(t for t in furn['b'] if t[1:3]==[x,y])
    dz=H(x,Y)-trunk[3]+trunk[6]/2
    for q in furn['b']+furn['s']:
        if abs(q[1]-x)<1.7 and abs(q[2]-y)<1.3:
            q[2]+=Y-y;q[3]+=dz
# Match the untextured fallback to the same alignment as the site mesh.
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'site'))
from guest_lane import shift
roads=next(g for g in w['groups'] if g['n'].startswith('02 '))
for f in roads['f']:
    if f[0] not in ('d4ceba','676e70','eadfba'):continue
    for point in f[1:]:
        x,y,z=point;d=shift(x,y)
        if d:point[1:]=[y+d,z+H(x,y+d)-H(x,y)]
# The original east dorm stop landed inside the west gable of the Guest House.
next(s for s in w['signs']if s[0]=='曦望居')[7:9]=[267.16,311.83]
w['guestCloud']=True
tmp=p.with_suffix('.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)

