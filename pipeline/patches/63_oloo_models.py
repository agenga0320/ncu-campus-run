"""oloo 站點的 3D：站牌立柱（接在 62 號的看板下）、停車格、電動滑板車。
外型依 oloo 白色車身＋青綠色飾條的站立式滑板車，尺寸與停放數量為示意（試營運 54 台 ÷ 10 處 ≈ 5 台）。
停放位置是在遊戲裡逐站找的可走、不擋視線的空地。
"""
from pathlib import Path
import os, json
import numpy as np
from math import sin, cos, pi
p = Path(__file__).resolve().parents[2] / 'data/walk114.json'
w = json.loads(p.read_bytes())
if isinstance(w.get('oloo'), dict): raise SystemExit()
parts = {}
def start(n):
    global F
    F = []; parts[n] = F
def face(c, *pts): F.append([c, *[[round(float(v), 5) for v in pt] for pt in pts]])
def prism(c, a, b):
    face(c, *a[::-1]); face(c, *b)
    for i in range(len(a)): face(c, a[i - 1], a[i], b[i], b[i - 1])
def box(c, x, y, z, X, Y, Z):
    prism(c, *[[(x + i * X / 2, y + j * Y / 2, z + k * Z / 2) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]] for k in [-1, 1]])
def tube(c, a, b, r, n=8):
    a, b = np.array(a, float), np.array(b, float); t = b - a; t = t / np.linalg.norm(t)
    u = np.cross(t, [0, 0, 1] if abs(t[2]) < .95 else [1, 0, 0]); u = u / np.linalg.norm(u) * r; v = np.cross(t, u)
    prism(c, *[[q + u * cos(j * 2 * pi / n) + v * sin(j * 2 * pi / n) for j in range(n)] for q in [a, b]])
def wheel(x, r):
    tube('1E2224', (x, -.028, r), (x, .028, r), r, 14)
    tube('A3A9AA', (x, -.032, r), (x, .032, r), r * .45, 10)
white, teal, dark, grey = 'E9ECE8', '14A08C', '2A2D2F', 'B8BEBC'
# 滑板車：+x 朝前，長約 1.1 m、把手高 1.1 m
start('scooter')
wheel(.42, .11); wheel(-.40, .1)
box(white, -.02, 0, .13, .66, .16, .055)            # 踏板
box(teal, -.02, 0, .108, .665, .163, .016)          # 青綠飾條
box(dark, -.04, 0, .159, .52, .13, .006)            # 止滑墊
box(white, -.36, 0, .215, .22, .11, .025)           # 後擋泥板
tube(white, (.3, 0, .13), (.42, 0, .13), .03)
tube(teal, (.42, 0, .12), (.37, 0, .56), .036)       # 前叉外殼
tube(grey, (.37, 0, .56), (.33, 0, 1.06), .022)      # 立管
tube(dark, (.33, -.25, 1.06), (.33, .25, 1.06), .015)
for k in (-1, 1): tube(dark, (.33, .17 * k, 1.06), (.33, .27 * k, 1.06), .021)
box(dark, .335, 0, 1.085, .08, .1, .03); box(teal, .337, 0, 1.101, .06, .08, .004)   # 儀表
box('FFF8DC', .4, 0, .52, .02, .06, .04)            # 前燈
tube(dark, (-.05, .08, .105), (-.05, .2, .012), .01)  # 側柱
# 站牌立柱：頂端接 62 號的浮空看板（看板底約離地 3.26 m），中段一面 oloo 牌
start('post')
box('9A9C94', 0, 0, .04, .32, .32, .08)
tube('7C8584', (0, 0, 0), (0, 0, 3.32), .05)
box(teal, 0, 0, 1.75, .05, .52, .52)
def letters(x, s):
    # o l o o：環與直條，畫在牌面 x 處，s=+1/-1 決定字序（兩面都由左往右讀）
    for k, ch in enumerate('oloo'):
        y = s * (-.165 + .11 * k); z = 1.75
        if ch == 'l':
            box('FFFFFF', x, y, z + .015, .006, .026, .15); continue
        for j in range(16):
            a0, a1 = j * pi / 8, (j + 1) * pi / 8
            pts = [(x, y + r * cos(a), z - .02 + r * sin(a)) for r, a in [(.026, a0), (.048, a0), (.048, a1), (.026, a1)]]
            face('FFFFFF', *(pts if x > 0 else pts[::-1]))
letters(.0265, 1); letters(-.0265, -1)
# 每站：名稱, 車頭朝向(rad), [x, y, 地面高]…
rows = {'男九舍池塘西': (1.5708, [[314.4, 279.4, 19.058], [313.7, 279.4, 19.046], [313, 279.4, 19.034]]),
        '男九舍池塘東': (0, [[350.2, 280.3, 19.162], [350.2, 281, 19.162], [350.2, 281.7, 19.162]]),
        '圖書館前': (0, [[248.2, 29.9, 21.612], [248.2, 30.6, 21.604], [248.2, 31.3, 21.596], [248.2, 32, 21.588], [248.2, 32.7, 21.581]]),
        '松果餐廳': (0, [[347.3, -253.2, 24.541], [347.3, -252.5, 24.576], [347.3, -251.8, 24.61], [347.3, -251.1, 24.647], [347.3, -250.4, 24.686]]),
        '宵夜街口': (1.1781, [[160.56, -271.34, 26.417], [159.91, -271.08, 26.428], [159.26, -270.81, 26.437], [158.62, -270.54, 26.447], [157.97, -270.27, 26.457]]),
        '女1-4舍': (0, [[40.3, -168.4, 23.847], [40.3, -167.7, 23.825], [40.3, -167, 23.805], [40.3, -166.3, 23.784], [40.3, -165.6, 23.764]]),
        '松苑餐廳': (1.1781, [[-126.37, -104.73, 21.448], [-127.02, -104.46, 21.436], [-127.67, -104.19, 21.424], [-128.31, -103.92, 21.412], [-128.96, -103.66, 21.399]]),
        '工程五館': (0, [[-473.9, -109.4, 20.108], [-473.9, -108.7, 20.112], [-473.9, -108, 20.117], [-473.9, -107.3, 20.121], [-473.9, -106.6, 20.126]]),
        '依仁堂': (0, [[-96.6, 17, 19.933], [-96.6, 17.7, 19.926], [-96.6, 18.4, 19.92], [-96.6, 19.1, 19.913], [-96.6, 19.8, 19.906]]),
        '中大湖': (0, [[-43, 257.8, 16.773], [-43, 257.1, 16.72], [-43, 256.4, 16.72], [-43, 255.7, 16.72], [-43, 255, 16.72]]),
        '綜教館': (0, [[87.6, 243.1, 18.202], [87.6, 242.4, 18.211], [87.6, 241.7, 18.22], [87.6, 241, 18.229], [87.6, 240.3, 18.238]])}
for n in (3, 5):
    start('pad%d' % n)   # 停車格：x 沿車身 1.4 m，y 沿整排
    L = .7 * n
    box('8FA7A1', 0, 0, -.22, 1.4, L, .46)
    for y in (-L / 2 + .02, L / 2 - .02): box('F4F2EA', 0, y, .011, 1.4, .04, .004)
    box('F4F2EA', -.68, 0, .011, .04, L, .004)
stations = []
for st in w['oloo']:
    name, (cx, cy) = st['name'], st['center']
    a, pos = rows[name]
    sg = next(s for s in w['signs'] if s[0] == 'oloo｜' + name)
    items = [['post', cx, cy, sg[9], 0]]
    w['posts'].append([cx, cy, .12])
    xs, ys, zs = zip(*pos)
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    ra = np.arctan2(ys[-1] - ys[0], xs[-1] - xs[0])          # 排的方向
    items.append(['pad%d' % len(pos), mx, my, max(zs) + .002, float(ra) - pi / 2])
    for k, (x, y, z) in enumerate(pos):
        items.append(['scooter', x, y, z + .016, a + (.05 if k % 2 else -.04)])
    # 整排一個碰撞框
    hx, hy = cos(a), sin(a); half = .35 * len(pos) + .05
    ux, uy = cos(ra), sin(ra)
    ring = [[mx + ux * s * half + hx * t * .62, my + uy * s * half + hy * t * .62] for s, t in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    w['collision'].append(dict(p=[[round(v, 3) for v in q] for q in ring + ring[:1]], holes=[]))
    stations.append(dict(name=name, center=[cx, cy], items=[[k, round(x, 4), round(y, 4), round(z, 4), round(r, 5)] for k, x, y, z, r in items]))
assert len(stations) == 11
w['oloo'] = dict(parts=parts, stations=stations)
tmp = p.with_suffix('.tmp')
tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
os.replace(tmp, p)
