# 1. 刪除「工程五館 B 棟增建翼」（群組、招牌、碰撞、模型），並拿掉只配合增建翼使用的工程五館穿堂版模型。
# 2. 不再「前往某些館舍時自動隱藏全部樹木」：改成直接刪掉這些館舍出發點視線內的樹
#    （出發點到建築外框的凸包，樹冠碰到它的樹；連同樹冠球和碰撞柱）。
import json, os
from pathlib import Path
from shapely.geometry import Polygon, Point, MultiPoint
P = 'data/walk114.json'; M = 'data/models.json'
w = json.load(open(P, encoding='utf8')); L = json.load(open(M, encoding='utf8'))

WING = 'engineering5-b-extension'
g = next((g for g in w['groups'] if g.get('model') == WING), None)
if g:
    name = g['n'][4:]
    w['collision'] = [c for c in w['collision'] if c['p'] != g['p']]
    w['groups'].remove(g)
    w['signs'] = [s for s in w['signs'] if s[0] != name]
    w['refined'].pop(name, None)
    L['models'] = [e for e in L['models'] if e['model'] != WING]
    L.setdefault('removed', []).append(WING)
    Path(f'data/models/{WING}.bin').unlink(missing_ok=True)
e5 = next(e for e in L['models'] if e['model'] == 'engineering5-complex')
if e5.pop('passage', None): Path('data/models/engineering5-complex.passage.bin').unlink(missing_ok=True)

trees = next(g for g in w['groups'] if g['n'].startswith('03 '))
VIEWS = ['科學二館(理學院大樓)', '女十四舍', '管理學院二館', '綜教館(語言中心)', '大講堂', '科三館']
trunk = lambda b: b[6] > 1.8 and b[4] > .3; cones = []
for n in VIEWS:
    s = next(s for s in w['signs'] if s[0] == n)
    foot = Polygon(next(g for g in w['groups'] if g['n'][4:] == n)['p'])
    cone = MultiPoint([(s[7], s[8]), *foot.exterior.coords]).convex_hull.difference(foot)
    n0 = len(trees['s']); cones.append(cone.buffer(6))
    trees['s'] = [q for q in trees['s'] if not cone.intersects(Point(q[1], q[2]).buffer(q[4]))]  # 樹冠球碰到視線範圍
    print(n, '刪樹冠球', n0 - len(trees['s']))
# 樹冠全被刪光的樹幹（3 m 內沒有樹冠球）和它的碰撞柱也刪掉
S = [(q[1], q[2]) for q in trees['s']]
bare = [b for b in trees['b'] if trunk(b) and any(c.contains(Point(b[1], b[2])) for c in cones) and not any(abs(b[1] - x) <= 3 and abs(b[2] - y) <= 3 for x, y in S)]
trees['b'] = [b for b in trees['b'] if b not in bare]
T = {(b[1], b[2]) for b in bare}
w['posts'] = [p for p in w['posts'] if not any(abs(p[0] - a) <= .3 and abs(p[1] - b) <= .3 for a, b in T)]
print('刪樹幹', len(bare))
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
open(M + '.tmp', 'w', encoding='utf8').write(json.dumps(L, ensure_ascii=False, indent=1)); os.replace(M + '.tmp', M)
