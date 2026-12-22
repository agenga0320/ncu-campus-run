"""大禮堂、聽松台、中大正門依實景重建：碰撞、行走面、步道與周邊物件。
外框與行走面在同名 json，由各棟 build_*.py 的 deck.json 產生。
聽松台原本誤放在停車場中間，依校方新聞照片、2017 年街景與正射影像移到停車場東緣。
"""
from pathlib import Path
import json, math, os

file = Path(__file__).resolve().parents[2]/'data/walk114.json'
raw = file.read_bytes()
w = json.loads(raw)
if w.get('landmarkDeck'):
    raise SystemExit()
spec = json.loads(Path(__file__).with_suffix('.json').read_text('utf8'))
DEM = w['dem']
def H(x, y):
    u, v = (x-DEM['x0'])/DEM['step'], (y-DEM['y0'])/DEM['step']
    i, j = int(u), int(v); u -= i; v -= j
    h = lambda a, b: DEM['h'][(j+b)*DEM['nx']+i+a]
    if u+v <= 1: return h(0,0)*(1-u-v)+h(1,0)*u+h(0,1)*v
    return h(1,1)*(u+v-1)+h(0,1)*(1-u)+h(1,0)*(1-v)
group = lambda s: next(g for g in w['groups'] if g['n'].startswith(s))
bygroup = {g['model']: g for g in w['groups'] if g.get('model')}
skirt = group('15 ')
def reset(key, box, drop, door, stand, name, pitch):
    """換掉外框、舊碰撞與舊接地片。drop：舊碰撞的預期數量。"""
    s, g = spec[key], bygroup[key]
    x, X, y, Y = box; inb = lambda p: x <= p[0] <= X and y <= p[1] <= Y
    old = [c for c in w['collision'] if all(inb(p) for p in c['p'])]
    assert len(old) == drop, (key, len(old))
    w['collision'] = [c for c in w['collision'] if c not in old]+[dict(p=p, holes=[]) for p in [s['main'], *s['solid']]]
    skirt['f'] = [f for f in skirt['f'] if abs(max(p[2] for p in f[1:])-g['z0']) > .0001 or not all(inb(p) for p in f[1:])]
    g.update(p=s['main'], holes=[], z0=s['z'], h=s['h'], door=door)
    w['terrainFit'][key] = s['lift']; w['refined'][name] = pitch
    w['posts'] += s['posts']
    sign = next(a for a in w['signs'] if a[0] == name)
    sign[1:10] = [*door, math.atan2(stand[0]-door[0], door[1]-stand[1]), sign[4], *door, *stand, s['z']]
trees = next(a for a in w['groups'] if a['n'] == '03 林蔭與街道家具')
def move(x, y, X, Y, r=.12, crown=2.8):
    """把柱位、同一點的方塊（樹幹、燈桿、長椅）與樹冠一起移動。"""
    p = next(p for p in w['posts'] if math.dist(p[:2], (x, y)) < r)
    a, b = p[:2]; dz = H(X, Y)-H(a, b); tree = abs(p[2]-.33) < .01
    items = [t for t in trees['b'] if math.dist(t[1:3], (a, b)) < (.06 if tree else p[2]+.35)]
    if tree:
        i = next(i for i, t in enumerate(trees['s']) if math.dist(t[1:3], (a, b)) < .06); n = i+1
        while n < len(trees['s']) and n < i+3 and math.dist(trees['s'][n][1:3], (a, b)) < crown: n += 1
        items += trees['s'][i:n]
    assert items, (x, y)
    for t in items: t[1] += X-a; t[2] += Y-b; t[3] += dz
    p[:2] = [X, Y]

# ---- 大禮堂 ----
reset('auditorium', (4, 68.5, 9, 58), 1, [-.9, 31.5], [-7.5, 29], '大禮堂', .3)
M = spec['auditorium']['main']
def nearest(x, y):
    best = (1e9, 0, 0)
    for (a, b), (c, d) in zip(M, M[1:]):
        t = max(0, min(1, ((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2+1e-12))); u, v = a+(c-a)*t, b+(d-b)*t
        best = min(best, (math.dist((x, y), (u, v)), u, v))
    return best
def inside(x, y, p):
    f = False
    for (a, b), (u, v) in zip(p, p[1:]):
        if (b > y) != (v > y) and x < (u-a)*(y-b)/(v-b)+a: f = not f
    return f
for x, y, r in [p[:3] for p in w['posts'] if -8 < p[0] < 74 and 3 < p[1] < 66]:
    d, u, v = nearest(x, y); within = inside(x, y, M)
    if within or d < 4.9:
        s = -1 if within else 1; k = max(d, .01); move(x, y, u+s*(x-u)/k*5.6, v+s*(y-v)/k*5.6)
visible, floor = [], []
def face(q, c, k=.05):
    pts = [[x, y, H(x, y)+k] for x, y in q]; visible.append([c, *pts]); floor.append(['C6BBAB', *pts])
for q in spec['auditorium']['path']: face(q, 'D9D7CF')

# 西南側步道，由南面大道接到西側入口
line = [(6.2, 2.4), (4.6, 9), (-.6, 19.5), (-3.6, 26), (-3.9, 31)]
for (x, y), (X, Y) in zip(line, line[1:]):
    n = max(1, round(math.dist((x, y), (X, Y))/1.8)); L = math.dist((x, y), (X, Y)); a, b = -(Y-y)/L*1.5, (X-x)/L*1.5
    for i in range(n):
        p, q = [(x+(X-x)*k/n, y+(Y-y)*k/n) for k in (i, i+1)]
        face([(p[0]-a, p[1]-b), (q[0]-a, q[1]-b), (q[0]+a, q[1]+b), (p[0]+a, p[1]+b)], 'CFC6B8', .046)
w['paths'].append([[6.5, 1.2], *map(list, line)])

# ---- 聽松台 ----
reset('ting-song-streetfront-canopy', (353.5, 358, 36, 68), 16, [361, 85.6], [356.6, 85.6], '聽松台', .3)
for a, b in (((361.4, 62.9), (375.5, 84)), ((361.4, 70.3), (375, 94.5)), ((367.0, 80.4), (366.5, 99.5))): move(*a, *b)

for i in range(17):                                                                 # 長棚前與馬路之間的人行鋪面
    y, Y = 62.6+i*34.8/17, 62.6+(i+1)*34.8/17
    for x, X in ((352.9, 355.6), (355.6, 358.25)): face([(x, y), (X, y), (X, Y), (x, Y)], 'C4C2BB' if i % 3 else 'B2B0AA')
w['paths'].append([[356.6, 63.5], [356.6, 96.5]])

# ---- 中大正門 ----
old = [p for p in w['posts'] if 1023 < p[0] < 1030.5 and 13 < p[1] < 32.5 and .45 < p[2] < 1.02]          # 舊階梯翼牆
assert len(old) == 8, old
w['posts'] = [p for p in w['posts'] if p not in old]
reset('main-gate', (1025, 1028.5, 12, 33), 0, [1028.7, 22.7], [1037.5, 22.7], '中大正門（正門牌樓）', .2)
move(1026.8, 30.2, 1014.6, 32.4); move(1024.4, 30.2, 1012.2, 32.4); move(1026.7, 15.2, 1014.6, 13.0)

w['landmarkDeck'] = dict(walk=spec['ting-song-streetfront-canopy']['walk'])
w['groups'].append(dict(n='110 大禮堂與聽松台鋪面', b=[], s=[], f=visible))
group('22 ')['f'] += floor
if file.read_bytes() != raw: raise RuntimeError('walk114.json changed')
tmp = file.with_suffix('.i110.tmp'); tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
os.replace(tmp, file)
