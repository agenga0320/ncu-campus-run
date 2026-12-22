"""工程區 15 棟。一樓剖面由新版 3MF 取樣，獨立柱腳各有碰撞。
新增入口鋪面與既有道路相接；不重排原 paths 索引，不改 DEM 或 grounds.glb。
"""
import json
import math
import os
from pathlib import Path

here = Path(__file__)
file = here.resolve().parents[2] / 'data/walk114.json'
raw = file.read_bytes()
w = json.loads(raw)
if w.get('engineering99'):
    raise SystemExit()
spec = json.loads(here.with_suffix('.json').read_bytes())
groups = {g['model']:g for g in w['groups'] if 'model' in g}
def group(prefix):
    return next(g for g in w['groups'] if g['n'].startswith(prefix+' '))

def height(x,y):
    d = w['dem']
    u,v = (x-d['x0'])/d['step'],(y-d['y0'])/d['step']
    i,j = int(u),int(v)
    u,v = u-i,v-j
    def h(a,b):
        return d['h'][(j+b)*d['nx']+i+a]
    if u+v<=1:
        return h(0,0)*(1-u-v)+h(1,0)*u+h(0,1)*v
    return h(1,1)*(u+v-1)+h(0,1)*(1-u)+h(1,0)*(1-v)

# 依 98 完成時的各棟舊外框定位，剔除客院舊柱、廊基與重複的接地薄片。
old = w['collision']
retire = set(range(142,149)) | set(range(198,211))
assert all(all(-188<x<-126 and 296<y<344 for x,y in old[i]['p']) for i in retire)
extras = []
skirts = group('15')
for key,s in spec.items():
    g = groups[key]
    i = next(i for i,c in enumerate(old) if c['p']==g['p'])
    assert i not in retire
    old[i] = s['rings'][0]
    extras.extend(s['rings'][1:])
    x,y = s['center']
    def obsolete(face):
        return abs(max(p[2] for p in face[1:])-g['z0']) < .0001 and math.dist(face[1][:2],(x,y)) < 80
    skirts['f'] = [f for f in skirts['f'] if not obsolete(f)]
    name = g['n'].split(' ',1)[1]
    label = s['name']
    g.update(n=g['n'].split()[0]+' '+label,door=s['door'],h=s['h'],**old[i])
    w['terrainFit'][key] = s['lift']
    if name in w['refined']:
        w['refined'][label] = w['refined'].pop(name)
    w['originalNames'] = [label if a==name else a for a in w['originalNames']]
    for t in w['signs']:
        if t[0] != name and not (key=='osm-268841452' and t[0]=='建築 268841452'):
            continue
        tx,ty = s['door']
        a,b = s['stand']
        t[:10] = [label,tx,ty,round(math.atan2(a-tx,ty-b),5),t[4],tx,ty,a,b,s['z']]

w['collision'] = [c for i,c in enumerate(old) if i not in retire]+extras
# 保留 patch 09 已核對的中棟連接段與原碰撞，統一新舊牆頂顏色。
connector = groups['osm-268841452']['b']
assert len(connector)==8 and connector[0][1:3]==[68.25,-88.05]
connector[0][0],connector[1][0]='D7D6CE','555D61'
w['hakkaDeck'] = None
group('21').update(b=[],f=[],s=[])
# 門口舊校界直線橫跨側門的斜向鋪面，沿原路口外緣補一小段。
gate = w['boundary'][0]
assert gate[50:52]==[[-200.8742,349.5797],[-180.4083,365.0048]]
gate[51:51] = [[-194.3,354.536],[-193.44,356.7],[-191.62,357.8],[-190.39,357.48]]
assert gate[35:37]==[[-449.2901,-187.9758],[-462.2881,-187.3787]]
gate[36:36]=[[-456.1,-187.66],[-456.82,-188.63],[-459.3,-188.52],[-459.95,-187.49]]
for t in w['signs']:
    if t[0]=='前瞻中心側門':
        t[7:9] = [-457.53,-185.6]
    if t[0]=='客家學院側門':
        t[7:9] = [-191.4,355.38]

# 湖邊燈柱與前瞻側門長椅連同全部構件及碰撞一起平移。
def move(index,first,count,x,y):
    post = w['posts'][index]
    a,b = post[:2]
    for p in group('03')['b'][first:first+count]:
        assert math.dist(p[1:3],(a,b))<1.1
        p[3] += height(x,y)-height(a,b)
        p[1] += x-a
        p[2] += y-b
    post[:2] = [x,y]
# 松苑北路口及工二東南路口的完整兩側通行帶。
move(3041,3863,3,-130.84,-70.32)
move(3039,3853,3,-162.44,-70.4)
move(3040,3856,7,-158.23,-70.36)
move(3055,3921,7,7.02,-113.82)
move(3098,4094,3,-122.68,309.15)
move(3183,4448,7,-424.56,-176.02)

# 22 群提供行走三角，99 群提供實機材質。既有 GLB 不包含這些新鋪面。
walk = group('22')['f']
faces = []
def lay(points,color='B3A99D',visible=True):
    walk.append(['C6BBAB',*points])
    if visible:
        faces.append([color,*points])

def ramp(a,b,width,za=None,zb=None,color='B3A99D'):
    x,y = a
    u,v = b
    n = math.hypot(u-x,v-y)
    dx,dy = (y-v)*width/(2*n),(u-x)*width/(2*n)
    count = math.ceil(n/1.35)
    def pair(i):
        t = i/count
        out = []
        for sign in [-1,1]:
            X,Y = x+t*(u-x)+sign*dx,y+t*(v-y)+sign*dy
            z = height(X,Y)+.048 if za is None else za+(zb-za)*t
            out.append([round(X,5),round(Y,5),round(z,5)])
        return out
    for i in range(count):
        lay(pair(i)+pair(i+1)[::-1],color)

for route,width in [
    ([[-126.9,317.25],[-138.8,317.25]],2.45),
    ([[-447.17,86],[-447.17,70.55]],3.6),
    ([[-298.02,116.78],[-309,116.12],[-309,132],[-319.6,132]],2.5),
    ([[-347.55,115.55],[-347.55,118.55]],3.2),
    ([[-358,115.4],[-358,118.65]],2.1),
    ([[-112.6,-111],[-117.15,-111]],3.5),
    ([[-112.45,-91.48],[-123.96,-91.48]],2.6),
    ([[-410.38,-87],[-417,-87],[-422.88,-89.9]],2.6),
    ([[-417.6,-160.7],[-423.35,-160.7]],2.5),
    ([[68.3,-134.77],[68.3,-107.08]],4.4),
    ([[120.7,-64],[113.95,-64]],2.45),
    ([[11.8,-81.3],[18,-81.3],[23,-79.75],[53,-79.75],[53,-50],[86,-50],[86,-72],[80.7,-72]],2.42),
    ([[11.8,-68.5],[-1.48,-68.5]],4.65),
    ([[-89.24,-57.7],[-74.78,-57.7]],2.7),
    ([[-28.5,-4.5],[-28.64,-10.42]],2.7),
    ([[-296.91,-3.73],[-290.04,-3.73]],3.3),
    ([[-296.85,-9],[-290.04,-9]],2.2),
    ([[443.26,-74.89],[459.46,-74.8]],2.4),
]:
    w['paths'].append(route)
    for a,b in zip(route,route[1:]):
        ramp(a,b,width)
    # 在轉角補上兩段窄鋪面間的三角缺口。中心線與左右通行帶一併保留。
    for x,y in route[1:-1]:
        r = width*.49
        ramp([x-r,y],[x+r,y],width)
    a,b = route[-2:]
    length = math.dist(a,b)
    if b[0] not in (-138.8,-1.48,-422.88):
        ramp(b,[b[i]+.96*(b[i]-a[i])/length for i in range(2)],width)
# 松苑棚下與店前鋪面，風洞與大力館門前、南側山牆前的接地。
ramp([-122.8,-100.34],[-122.8,-86.28],4.45,color='B4B0A8')
ramp([-117.06,-117.28],[-117.06,-103.42],2.08,color='B4B0A8')
ramp([-124.04,-105.41],[-124.04,-102.89],12.16,color='B4B0A8')
ramp([-373.24,115.36],[-373.24,113.31],7.45)
ramp([-179.4,296.51],[-179.4,293.05],4.42)
ramp([-179.4,294.2],[-141.23,294.2],2.22)
ramp([-141.6,293.1],[-141.6,298.96],2.68)
ramp([-134,299.48],[-134,296.25],4.16)

# 湖側廊下、中庭西側、南廊；六階和模型採同一組踏面。
for i in range(8):
    x = -171.95+i*2.07
    ramp([x+1.035,305.4],[x+1.035,326.1],2.07,color='ACA9A2')
ramp([-150,297],[-150,307.6],19,color='B7ADA2')
ramp([-142.2,307.6],[-142.2,312],4.1,color='B7ADA2')
ramp([-144,312],[-144,329],1.43,color='B7ADA2')
ramp([-135.63,307.35],[-141.1,333.2],8.87,color='B7ADA2')
for i in range(6):
    y = 307.6+i*3.48
    z = 16.66+i*.15
    lay([[-155,y,z],[-144.75,y,z],[-144.75,y+3.48,z],[-155,y+3.48,z]],visible=False)
# 末階至斜向牆面留平台，兩端接矮牆，避免側向落差。
lay([[-155,328.48,17.41],[-144.75,328.48,17.41],[-144.75,332.18,17.41],[-155,330,17.41]],'AF5747')
for x,y in [(-155.16,330),(-144.59,332.18)]:
    ring=[[x-.18,328.95],[x+.18,328.95],[x+.18,y],[x-.18,y],[x-.18,328.95]]
    w['collision'].append(dict(p=ring,holes=[]))
    for a,b in zip(ring,ring[1:]):
        layface = [[*a,16.33],[*b,16.33],[*b,17.78],[*a,17.78]]
        faces.append(['B7AA9B',*layface])
    faces.append(['B7AA9B',*[[*a,17.78] for a in ring[:-1]]])

# 中大湖木橋西端銜接板，維持 107 號原線位與橋面標高。
ramp([-124.22,311.208],[-121.55,311.482],2.62,16.789,17.004,'977357')
# 107 是湖上盡端。增設 0.78 m 寬的木質收邊，水面碰撞只沿新板外緣退讓。
shore = w['water'][3][0]
assert shore[53:55]==[[-105.5967,311.7198],[-105.8838,314.505]]
a,b = shore[53:55]
c,d = [[p[0]+.78,p[1]+.0804] for p in (a,b)]
shore[54:54] = [c,d]
lay([[*p,17.004] for p in (a,c,d,b)],'A8875E')
for p,q in [(a,c),(c,d),(d,b)]:
    faces.append(['805F43',[*p,16.71],[*q,16.71],[*q,17.004],[*p,17.004]])
# 工二東面玻璃門廳前六階，沿原建物座標系旋回。
def east(x,y,z):
    a = math.radians(-1.019654)
    dx,dy = x+29.376299,y+67.720949
    return [-29.376299+dx*math.cos(a)-dy*math.sin(a),-67.720949+dx*math.sin(a)+dy*math.cos(a),z]
for i in range(6):
    x = 1.1-.57*i
    u = x-.57 if i<5 else -2.46
    z = 22.42032-.59+.14*i
    lay([east(u,-73.95,z),east(x,-73.95,z),east(x,-62.05,z),east(u,-62.05,z)],visible=False)
w['groups'].append(dict(n='99 工程區入口及客院中庭',b=[],s=[],f=faces))
w['engineering99'] = True
if file.read_bytes()!=raw:
    raise RuntimeError('walk114.json changed')
tmp = file.with_suffix('.p99.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,file)

