"""國際學生宿舍南側兩個下沉中庭；拿掉 patch 43 的南面立面覆層與男五舍東牆外的舊步道 68 鋪面。
依據：NLSC TOPO01K_H27 青色擋土牆外框與高程點 135.93／135.95（周邊廣場 137.4，遊戲高程差 110.0）。
中庭不開放進入（未見對外階梯），以矮牆圍住。牆高、窗帶、地坪材質為推估。之後要重產 site/build.py。
另外：國際學生宿舍依 Google 地圖實景照片重做外觀（層高 3.3 m），東翼接到男五舍北翼（正射影像兩棟相接，沒有通道），
北面中央加玻璃門廳與 8 階大石階（intlSteps.walk 可走）。碰撞換成新模型外框（取代 patch 83 的國際外框）。
"""
import json, os
from pathlib import Path
from shapely import box, Polygon, constrained_delaunay_triangles

p = Path(__file__).resolve().parents[2] / 'data/walk114.json'
w = json.loads(p.read_bytes())
if w.get('intlCourts'): raise SystemExit()
D = w['dem']
def H(x, y):
    a = (x-D['x0'])/8; b = (y-D['y0'])/8; i = int(a); j = int(b); a -= i; b -= j
    z = lambda u, v: D['h'][(j+v)*D['nx']+i+u]
    if a+b <= 1: return z(0,0)*(1-a-b)+z(1,0)*a+z(0,1)*b
    return z(1,1)*(a+b-1)+z(1,0)*(1-b)+z(0,1)*(1-a)
G = {g['n'].split()[0]: g for g in w['groups'] if not g.get('id')}

# 1. patch 43 的南面覆層（10 開間 × 19 塊）已由新模型的立面取代，連同它的碰撞條。
g43 = G['43']; n = len(g43['b'])
g43['b'] = [b for b in g43['b'] if not (230 < b[1] < 270 and -210.6 < b[2] < -209 and b[3] > 25)]
assert n - len(g43['b']) == 190, n - len(g43['b'])
n = len(w['collision'])
w['collision'] = [c for c in w['collision'] if c['p'] != [[235,-210.4],[267.9,-210.4],[267.9,-209.2],[235,-209.2],[235,-210.4]]]
assert len(w['collision']) == n - 1

# 1b. patch 43 放在國際學舍南側的拱門（11 座＋2 座斜向）實際在女十四舍門前（住宿組官方照片；女十四舍模型已有），
# 國際學舍南面是榕樹林與直通門廳的步道（住宿組官方照片），拿掉拱門、柱位碰撞與名牌；樹、樹籬、鋪面保留。
ARCH = {'7B483A', '706E69', '96928D', 'A09C93', 'A14D37', '96948C'}
inb = lambda x, y: 214 < x < 283 and -226 < y < -214
n = len(g43['b']); g43['b'] = [b for b in g43['b'] if not (b[0] in ARCH and inb(b[1], b[2]))]
assert n - len(g43['b']) == 585, n - len(g43['b'])
def fc(f): return sum(q[0] for q in f[1:])/len(f[1:]), sum(q[1] for q in f[1:])/len(f[1:])
n = len(g43['f']); g43['f'] = [f for f in g43['f'] if not (f[0] in ('97938D', '75726F') and inb(*fc(f)))]
assert n - len(g43['f']) == 624, n - len(g43['f'])
n = len(w['posts']); w['posts'] = [q for q in w['posts'] if not (q[2] == .48 and inb(q[0], q[1]))]
assert n - len(w['posts']) == 26, n - len(w['posts'])
w['signs'] = [s for s in w['signs'] if s[0] != '國際學舍南側拱門']
w['originalNames'] = [s for s in w['originalNames'] if s != '國際學舍南側拱門']; w['refined'].pop('國際學舍南側拱門', None)

# 2. 步道 68 的舊鋪面條在男五舍東牆外的植栽坡上；保留兩端接道路的部分。
def cen(f): return sum(q[0] for q in f[1:])/len(f[1:]), sum(q[1] for q in f[1:])/len(f[1:])
n = len(G['02']['f'])
G['02']['f'] = [f for f in G['02']['f'] if not (339.5 < cen(f)[0] < 343.6 and -229.5 < cen(f)[1] < -192.5)]
assert n - len(G["02"]["f"]) == 21, n - len(G["02"]["f"])

# 3. 兩個下沉中庭：北邊貼主棟南牆，西庭東邊貼 1R 門廳。
FLOOR = 25.94; WALL = .2
COURTS = [(235.9, 246.3, -215.5, -209.2), (256.7, 266.6, -215.6, -209.2)]
cut = box(*COURTS[0][::2], *COURTS[0][1::2]).union(box(COURTS[1][0], COURTS[1][2], COURTS[1][1], COURTS[1][3]))
terrain = []
for f in G['01']['f']:
    part = Polygon([v[:2] for v in f[1:]])
    if not part.intersects(cut) or part.intersection(cut).area < 1e-6: terrain.append(f); continue
    for tri in constrained_delaunay_triangles(part - cut).geoms:
        pts = list(tri.exterior.coords)[:3]
        if not tri.exterior.is_ccw: pts.reverse()
        terrain.append([f[0], *[[x, y, H(x, y)] for x, y in pts]])
G['01']['f'] = terrain

g = dict(n='84 國際學舍南側下沉中庭', b=[], s=[], f=[]); w['groups'].append(g)
def face(c, *pts): g['f'].append([c, *[[round(a, 4) for a in q] for q in pts]])
def block(c, x, y, z, l, d, h): g['b'].append([c, round(x, 4), round(y, 4), round(z, 4), l, d, h, 0])
for x, X, y, Y in COURTS:
    face('A9A59C', [x, y, FLOOR], [X, y, FLOOR], [X, Y, FLOOR], [x, Y, FLOOR])
    for i in range(1, int((X-x)/1.2)):
        face('8E8A82', [x+i*(X-x)/int((X-x)/1.2)-.015, y, FLOOR+.004], [x+i*(X-x)/int((X-x)/1.2)+.015, y, FLOOR+.004],
             [x+i*(X-x)/int((X-x)/1.2)+.015, Y, FLOOR+.004], [x+i*(X-x)/int((X-x)/1.2)-.015, Y, FLOOR+.004])
    # 內側擋土牆，頂端跟著地形；北牆是主棟的半地下層外牆。
    ring = [(x, y), (X, y), (X, Y-.03), (x, Y-.03)]  # 北牆退 3 cm，避免和模型牆面重疊閃爍
    for k in range(4):
        a, b = ring[k], ring[(k+1) % 4]
        top = lambda q: H(*q) + .05
        for s in range(8):
            q0 = [a[0]+(b[0]-a[0])*s/8, a[1]+(b[1]-a[1])*s/8]; q1 = [a[0]+(b[0]-a[0])*(s+1)/8, a[1]+(b[1]-a[1])*(s+1)/8]
            face('D9D4C8' if k == 2 else 'B8B2A6', [*q0, FLOOR], [*q1, FLOOR], [*q1, top(q1)], [*q0, top(q0)])
    # 北牆半地下層窗帶（推估）。
    for i in range(int((X-x)/3.3)):
        u = x + (X-x)*(i+.5)/int((X-x)/3.3)
        block('52656B', u, Y-.03, FLOOR+.55, 1.6, .08, 1.0)
        block('F2EDDE', u, Y-.05, FLOOR+1.08, 1.7, .06, .06)
    # 外圍矮牆：南、西、東三面，北接主棟、西庭東側接門廳。
    for (a, b) in [((x, y), (X, y)), ((x, y), (x, Y)), ((X, y), (X, Y))]:
        if (a, b) == ((X, y), (X, Y)) and X == 246.3:
            b = (X, -212.4)  # 門廳以南才需要矮牆
        cx, cy = (a[0]+b[0])/2, (a[1]+b[1])/2; L = abs(b[0]-a[0]) + abs(b[1]-a[1])
        horiz = a[1] == b[1]
        off = (0, -WALL/2) if horiz else ((-WALL/2, 0) if a[0] == x else (WALL/2, 0))
        z0 = min(H(*a), H(*b)) - .05
        block('C9C6BC', cx+off[0], cy+off[1], z0 + .5, L + (WALL*2 if horiz else 0) if horiz else WALL, WALL if horiz else L, 1.0)
        block('E4E1D8', cx+off[0], cy+off[1], z0 + 1.03, (L+WALL*2+.06) if horiz else WALL+.06, WALL+.06 if horiz else L, .07)
    w['collision'].append(dict(p=[[x-WALL, y-WALL], [X+WALL, y-WALL], [X+WALL, Y], [x-WALL, Y], [x-WALL, y-WALL]], holes=[]))
# 4. 國際學生宿舍新外框（build_dorm5_intl.py 的 deck.json）取代 patch 83 的外框。
DECK = {"osm-268840857": {"rings": [[[300.6, -194.4], [300.6, -206.6], [329.0, -206.6], [329.0, -207.9], [326.0, -207.9], [326.0, -214.3], [329.0, -214.3], [329.0, -215.4], [324.5, -215.4], [324.5, -227.4], [322.6, -227.4], [322.6, -231.5], [341.3, -231.5], [341.3, -227.4], [341.6, -227.4], [341.6, -215.4], [336.6, -215.4], [336.6, -214.4], [339.3, -214.4], [339.3, -213.2], [350.1, -213.2], [350.1, -212.95], [339.3, -212.95], [339.3, -209.25], [350.1, -209.25], [350.1, -209.0], [339.3, -209.0], [339.3, -207.8], [336.6, -207.8], [336.6, -204.3], [337.2, -204.3], [337.2, -206.8], [341.6, -206.8], [341.6, -204.3], [341.8, -204.3], [341.8, -201.3], [340.6, -201.3], [340.6, -200.0], [341.8, -200.0], [341.8, -194.4], [334.6, -194.4], [334.6, -194.1], [334.579, -193.834], [334.517, -193.575], [334.415, -193.328], [334.275, -193.101], [334.102, -192.898], [333.899, -192.725], [333.672, -192.585], [333.425, -192.483], [333.166, -192.421], [332.9, -192.4], [332.634, -192.421], [332.375, -192.483], [332.128, -192.585], [331.901, -192.725], [331.698, -192.898], [331.525, -193.101], [331.385, -193.328], [331.283, -193.575], [331.221, -193.834], [331.2, -194.1], [331.2, -194.4], [329.0, -194.4], [300.6, -194.4]]], "holes": [], "datum": 24.63, "top": 40.5, "center": [324.7505, -212.51], "scale": 3.4403669724770665}, "osm-268840856": {"rings": [[[196.0, -200.0], [196.0, -205.0], [202.3, -205.0], [202.3, -214.0], [214.2, -214.0], [214.2, -214.3], [230.7, -214.3], [230.7, -210.6], [235.0, -210.6], [235.0, -209.0], [235.4, -209.0], [235.4, -209.2], [246.3, -209.2], [246.3, -212.4], [255.4, -212.4], [255.4, -209.2], [266.7, -209.2], [271.6, -209.2], [271.6, -213.95], [300.5, -213.95], [300.5, -206.7], [300.5, -200.3], [284.1, -200.3], [284.1, -200.6], [280.4, -200.6], [280.4, -200.4], [276.2, -200.4], [276.2, -200.2], [271.6, -200.2], [271.6, -194.8], [266.7, -194.8], [266.7, -194.3], [254.5, -194.3], [254.5, -190.9], [254.25, -190.9], [254.25, -194.3], [247.75, -194.3], [247.75, -190.9], [247.5, -190.9], [247.5, -194.3], [235.4, -194.3], [230.7, -194.3], [230.7, -199.8], [226.0, -199.8], [226.0, -200.0], [222.5, -200.0], [218.0, -200.0], [214.2, -200.0], [214.2, -199.6], [202.3, -199.6], [202.3, -200.0], [196.0, -200.0]], [[247.91, -190.9], [247.91, -193.4], [247.99, -193.4], [247.99, -190.9], [247.91, -190.9]], [[250.96, -190.9], [250.96, -193.4], [251.04, -193.4], [251.04, -190.9], [250.96, -190.9]], [[254.01, -190.9], [254.01, -193.4], [254.09, -193.4], [254.09, -190.9], [254.01, -190.9]], [[266.85, -211.0], [266.85, -211.3], [267.15, -211.3], [267.15, -211.0], [266.85, -211.0]], [[271.15, -211.0], [271.15, -211.3], [271.45, -211.3], [271.45, -211.0], [271.15, -211.0]]], "holes": [], "datum": 25.66, "top": 41.5, "center": [248.25, -203.1995], "scale": 1.4031805425631434}}
src = (Path(__file__).parent / '83_dorm5_intl_rebuild.py').read_text('utf8')
OLD83 = json.loads(src[src.index('DECK = ') + 7:src.index('\n', src.index('DECK = '))])['osm-268840856']
n = len(w['collision'])
w['collision'] = [c for c in w['collision'] if c['p'] not in OLD83['rings']]
assert n - len(w['collision']) == len(OLD83['rings']), (n - len(w['collision']), len(OLD83['rings']))
d = DECK['osm-268840856']
for r in d['rings']:
    w['collision'].append(dict(p=r, holes=[h for h in d['holes'] if all(min(x for x, _ in r) <= x <= max(x for x, _ in r) for x, _ in h)]))
gi = next(g for g in w['groups'] if g.get('model') == 'osm-268840856')
gi['p'] = max(d['rings'], key=len); gi['z0'] = d['datum']; gi['h'] = round(d['top'] - d['datum'], 3)
# 北側石階：平台 PL 27.3，8 階降到門前步道（與模型同一算法）
PL = 27.3; sx0, sx1, LANDN, sy1, NSN = 247.5, 254.5, -193.4, -190.9, 8
riseN = (PL - H(251.0, sy1)) / NSN; runN = (sy1 - LANDN) / NSN
q = lambda y, Y, z: [[sx0 + .25, y, z], [sx1 - .25, y, z], [sx1 - .25, Y, z], [sx0 + .25, Y, z]]
w['intlSteps'] = dict(walk=[q(-194.3, LANDN, PL)] + [q(LANDN + i * runN, LANDN + (i + 1) * runN, round(PL - (i + 1) * riseN, 4)) for i in range(NSN)])
w["paths"].append([[249.5, -189.4], [249.5, -193.75]])
w['intlCourts'] = True
tmp = p.with_suffix('.i84.tmp'); tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8'); os.replace(tmp, p)
print('courts', len(g['f']), len(g['b']), 'terrain', len(terrain))
