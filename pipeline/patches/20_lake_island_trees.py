# 中大湖的小島（湖心亭那座和西南邊那座）種樹，湖心亭周圍一圈也種樹。
# 島 = 湖水外框的凸包扣掉湖水，取包含湖心亭的那塊；離岸 1.5 m、步道 2 m、亭子 6 m 內不種，亭子外 9.5 m 種一圈。
# 樹照 03 林蔭的樣子：樹幹方柱 + 兩顆樹冠球，放進 03 群組，「隱藏樹木」照樣有效。
import json, math, os, random
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
d = w['dem']; H = d['h']
def ground(x, y):  # 同 core.js ground()（三角形內插）
    fx, fy = (x - d['x0']) / d['step'], (y - d['y0']) / d['step']
    i = min(max(math.floor(fx), 0), d['nx'] - 2); j = min(max(math.floor(fy), 0), d['ny'] - 2); fx -= i; fy -= j
    h = lambda a, b: H[(j + b) * d['nx'] + i + a]
    if fx + fy <= 1: return h(0, 0) + (h(1, 0) - h(0, 0)) * fx + (h(0, 1) - h(0, 0)) * fy
    return h(1, 1) + (h(0, 1) - h(1, 1)) * (1 - fx) + (h(1, 0) - h(1, 1)) * (1 - fy)
PAV = Point(-36.7, 301.5)
lake = next(Polygon(x[0], x[1:]) for x in w['water'] if Polygon(x[0], x[1:]).buffer(30).contains(PAV))
island = next(g for g in getattr(lake.convex_hull.difference(lake), 'geoms', []) if g.contains(PAV))
pav = Polygon(next(g for g in w['groups'] if g['n'].startswith('132'))['p'])
# 島上的步道（灰黃色的地面面片）和 paths
walk = [Polygon([p[:2] for p in f[1:]]) for g in w['groups'] for f in g.get('f', [])
        if g['n'].startswith('02 ') and len(f) > 3 and island.intersects(Polygon([p[:2] for p in f[1:]]))]
walk += [LineString(p) for p in w['paths'] if len(p) > 1 and island.intersects(LineString(p))]
block = unary_union([x.buffer(2.0) for x in walk] + [pav.buffer(6.0)])  # 樹冠半徑約 4 m，離亭子 6 m 才不會從上面蓋住屋頂
ok = island.buffer(-1.5).difference(block)
rnd = random.Random(20); pts = []
ring = [Point(PAV.x + 9.5 * math.cos(a), PAV.y + 9.5 * math.sin(a)) for a in [k * math.pi / 4 + 0.2 for k in range(8)]]
cands = ring + [Point(rnd.uniform(*ok.bounds[0::2]), rnd.uniform(*ok.bounds[1::2])) for _ in range(4000)]
for c in cands:
    if ok.contains(c) and all(c.distance(q) > 4.5 for q in pts): pts.append(c)
g = next(g for g in w['groups'] if g['n'].startswith('03 '))
GREENS = ['5d9054', '4f8549', '6a9a5c']
for c in pts:
    z, th = ground(c.x, c.y), rnd.uniform(3.0, 4.2); r = rnd.uniform(3.6, 4.8); col = rnd.choice(GREENS)
    g['b'].append(['6b4f3a', round(c.x, 4), round(c.y, 4), round(z + th / 2 - 0.2, 4), 0.5, 0.5, round(th, 4), 0])
    g['s'].append([col, round(c.x, 4), round(c.y, 4), round(z + th + r * 0.4, 4), round(r, 4), round(r * 0.95, 4), round(r * 0.7, 4)])
    ox, oy = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
    g['s'].append([col, round(c.x + ox, 4), round(c.y + oy, 4), round(z + th + r * 0.7, 4), round(r * 0.62, 4), round(r * 0.6, 4), round(r * 0.48, 4)])
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('island trees', len(pts), 'walk pieces', len(walk))
