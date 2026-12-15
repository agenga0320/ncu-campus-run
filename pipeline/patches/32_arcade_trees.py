# 男七、男十一舍前的紅磚拱廊（group 05）裡面不可能有樹：刪掉兩排磚柱之間的樹幹、樹冠和樹的碰撞柱。
import json, os
from shapely.geometry import Point, Polygon

P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
arc = next(g for g in w['groups'] if g['n'].startswith('05 '))
pil = [b for b in arc['b'] if b[0] == 'a24f3e']  # 磚柱
north = sorted([(b[1], b[2]) for b in pil if b[2] > -237.5])
south = sorted([(b[1], b[2]) for b in pil if b[2] <= -237.5])
inside = Polygon(north + south[::-1])
trees = next(g for g in w['groups'] if g['n'].startswith('03 '))
trunks = [b for b in trees['b'] if b[0] == '5b4232' and inside.buffer(.3).contains(Point(b[1], b[2]))]
tp = [Point(b[1], b[2]) for b in trunks]
crowns = [s for s in trees['s'] if any(p.distance(Point(s[1], s[2])) < 1.5 for p in tp)]
trees['b'] = [b for b in trees['b'] if b not in trunks]
trees['s'] = [s for s in trees['s'] if s not in crowns]
n0 = len(w['posts'])
w['posts'] = [p for p in w['posts'] if not (abs(p[2] - .33) < 1e-6 and any(q.distance(Point(p[0], p[1])) < .1 for q in tp))]
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('arcade trees: trunks', len(trunks), 'crowns', len(crowns), 'posts', n0 - len(w['posts']))
