# 運動場依種類畫球場線（白色細長方塊，貼著場地地面）。
# 場地來自 OSM 的 leisure=pitch（網球、籃球、排球、溜冰場），依場地大小排出能放下的球場數，標準尺寸畫線；
# 田徑場內的草地畫一座足球場。棒球場原本就有內野與跑壘線，不動。
import json, math, os
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon, Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
t = ET.parse('pipeline/osm_map.xml').getroot()
ND = {n.get('id'): ((float(n.get('lon')) - 121.192) * 100940, (float(n.get('lat')) - 24.968) * 110574) for n in t.iter('node')}
WAYS = {x.get('id'): x for x in t.iter('way')}
PITCH = {'202690901': 'tennis', '202691084': 'tennis', '202805077': 'volleyball', '202811159': 'volleyball',
         '202811158': 'basketball', '202811160': 'basketball', '202811161': 'basketball', '268851918': 'skating'}

# 地面高度：取場地所在的地面面片（01 群組）平面內插
faces = [f for g in w['groups'] if g['n'].startswith('01 ') for f in g['f'] if len(f) > 3]
polys = [Polygon([p[:2] for p in f[1:]]) for f in faces]; tree = STRtree(polys)
def zat(x, y):
    best = None
    for i in tree.query(Point(x, y)):
        if not polys[i].buffer(.01).contains(Point(x, y)): continue
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = faces[i][1][:3], faces[i][2][:3], faces[i][3][:3]
        d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        if abs(d) < 1e-9: continue
        a = ((y2 - y3) * (x - x3) + (x3 - x2) * (y - y3)) / d; b = ((y3 - y1) * (x - x3) + (x1 - x3) * (y - y3)) / d
        z = a * z1 + b * z2 + (1 - a - b) * z3; best = z if best is None else max(best, z)
    return best

out = []
def seg(p, q, wd=.1):  # 一段線，2 m 一節貼地
    n = max(1, math.ceil(math.dist(p, q) / 2)); a = math.atan2(q[1] - p[1], q[0] - p[0])
    for k in range(n):
        x0, y0 = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n
        x1, y1 = p[0] + (q[0] - p[0]) * (k + 1) / n, p[1] + (q[1] - p[1]) * (k + 1) / n
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; z = zat(mx, my)
        if z is None: continue
        out.append(['f4f4ee', round(mx, 3), round(my, 3), round(z + .025, 3), round(math.dist((x0, y0), (x1, y1)) + wd, 3), wd, .02, round(a, 4)])

class Frame:  # 球場本地座標：s 沿球場長邊、t 沿短邊
    def __init__(s, c, u): s.c, s.u = c, u
    def p(s, a, b): return (s.c[0] + a * s.u[0] - b * s.u[1], s.c[1] + a * s.u[1] + b * s.u[0])
    def line(s, a0, b0, a1, b1): seg(s.p(a0, b0), s.p(a1, b1))
    def rect(s, L, W):
        for a0, b0, a1, b1 in ((-L/2, -W/2, L/2, -W/2), (L/2, -W/2, L/2, W/2), (L/2, W/2, -L/2, W/2), (-L/2, W/2, -L/2, -W/2)): s.line(a0, b0, a1, b1)
    def arc(s, ca, cb, r, t0, t1, n=None):
        n = n or max(6, int(abs(t1 - t0) * r / 1.0))
        pts = [s.p(ca + r * math.cos(t0 + (t1 - t0) * k / n), cb + r * math.sin(t0 + (t1 - t0) * k / n)) for k in range(n + 1)]
        for a, b in zip(pts, pts[1:]): seg(a, b)

def tennis(F):
    F.rect(23.77, 10.97); F.line(-11.885, -4.115, 11.885, -4.115); F.line(-11.885, 4.115, 11.885, 4.115)
    F.line(-6.4, -4.115, -6.4, 4.115); F.line(6.4, -4.115, 6.4, 4.115); F.line(-6.4, 0, 6.4, 0); F.line(0, -5.9, 0, 5.9)
    F.line(-11.885, 0, -11.6, 0); F.line(11.885, 0, 11.6, 0)
def volleyball(F):
    F.rect(18, 9); F.line(0, -4.5, 0, 4.5); F.line(-3, -4.5, -3, 4.5); F.line(3, -4.5, 3, 4.5)
def basketball(F):
    F.rect(28, 15); F.line(0, -7.5, 0, 7.5); F.arc(0, 0, 1.8, 0, 2 * math.pi)
    for sg in (-1, 1):
        e = sg * 14; ft = sg * (14 - 5.8)
        F.line(e, -2.45, ft, -2.45); F.line(e, 2.45, ft, 2.45); F.line(ft, -2.45, ft, 2.45)
        F.arc(ft, 0, 1.8, -math.pi / 2, math.pi / 2) if sg > 0 else F.arc(ft, 0, 1.8, math.pi / 2, 3 * math.pi / 2)
        hb = sg * (14 - 1.575); k = math.asin(6.6 / 6.75); sb = hb - sg * 6.75 * math.cos(k)
        F.line(e, -6.6, sb, -6.6); F.line(e, 6.6, sb, 6.6)
        F.arc(hb, 0, 6.75, math.pi - k, math.pi + k) if sg > 0 else F.arc(hb, 0, 6.75, -k, k)
def skating(F, L, W):
    for ins in (1.0, 4.5):
        l, r = L / 2 - ins, W / 2 - ins
        F.line(-(l - r), -r, l - r, -r); F.line(-(l - r), r, l - r, r)
        F.arc(l - r, 0, r, -math.pi / 2, math.pi / 2); F.arc(-(l - r), 0, r, math.pi / 2, 3 * math.pi / 2)
def soccer(F, L, W):
    F.rect(L, W); F.line(0, -W / 2, 0, W / 2); F.arc(0, 0, 9.15, 0, 2 * math.pi)
    for sg in (-1, 1):
        e = sg * L / 2
        for d, h in ((16.5, 20.16), (5.5, 9.16)):
            F.line(e, -h, e - sg * d, -h); F.line(e - sg * d, -h, e - sg * d, h); F.line(e - sg * d, h, e, h)
        k = math.acos(5.5 / 9.15); c = e - sg * 11
        F.arc(c, 0, 9.15, math.pi - k, math.pi + k) if sg > 0 else F.arc(c, 0, 9.15, -k, k)

NEED = {'tennis': (30, 16, 23.77), 'basketball': (29, 16, 28), 'volleyball': (19, 12, 18)}  # 每座球場需要的長、寬（含緩衝）
report = []
for wid, sport in PITCH.items():
    poly = Polygon([ND[r.get('ref')] for r in WAYS[wid].findall('nd')])
    R = list(poly.minimum_rotated_rectangle.exterior.coords); c = poly.centroid.coords[0]
    e = [(R[1][0] - R[0][0], R[1][1] - R[0][1]), (R[2][0] - R[1][0], R[2][1] - R[1][1])]
    if sport == 'skating':
        i = 0 if math.hypot(*e[0]) >= math.hypot(*e[1]) else 1; L, W = math.hypot(*e[i]), math.hypot(*e[1 - i])
        skating(Frame(c, (e[i][0] / L, e[i][1] / L)), L, W); report.append((sport, 1)); continue
    Ln, Wn, _ = NEED[sport]; best = None
    for i in (0, 1):  # i：球場長邊沿哪一邊
        B, A = math.hypot(*e[i]), math.hypot(*e[1 - i]); nb, na = int(B // Ln), int(A // Wn)
        if nb * na and (best is None or nb * na > best[0]): best = (nb * na, i, nb, na, B, A)
    if best is None: best = (1, 0, 1, 1, math.hypot(*e[0]), math.hypot(*e[1]))
    _, i, nb, na, B, A = best; u = (e[i][0] / B, e[i][1] / B)
    for ib in range(nb):
        for ia in range(na):
            F0 = Frame(c, u); cc = F0.p(-B / 2 + B / nb * (ib + .5), -A / 2 + A / na * (ia + .5))
            {'tennis': tennis, 'basketball': basketball, 'volleyball': volleyball}[sport](Frame(cc, u))
    report.append((sport, nb * na))

# 田徑場內草地：跑道（5483a4）圍起來的內圈，取直道部分放一座足球場
track = unary_union([Polygon([p[:2] for p in f[1:]]).buffer(.05) for g in w['groups'] for f in g['f'] if f[0] == '5483a4' and len(f) > 3])
track = max(getattr(track, 'geoms', [track]), key=lambda q: q.area)
inner = Polygon(max(track.interiors, key=lambda r: Polygon(r).area))
R = list(inner.minimum_rotated_rectangle.exterior.coords); c = inner.centroid.coords[0]
e = [(R[1][0] - R[0][0], R[1][1] - R[0][1]), (R[2][0] - R[1][0], R[2][1] - R[1][1])]
i = 0 if math.hypot(*e[0]) >= math.hypot(*e[1]) else 1; IL, IW = math.hypot(*e[i]), math.hypot(*e[1 - i])
k = min(1, (IW - 6) / 68, (IL - 6) / 105); soccer(Frame(c, (e[i][0] / IL, e[i][1] / IL)), 105 * k, 68 * k)
report.append(('soccer', 1))

w['groups'] = [g for g in w['groups'] if not g['n'].startswith('29 ')]
w['groups'].append({'n': '29 運動場球場線', 'b': out, 's': [], 'f': []})
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('court lines', len(out), report, 'infield', round(IL), round(IW))
