# 隱形牆：posts（樹幹、路燈等的碰撞圓柱）有些對應的物件已被前面的修補刪掉，人卻還會被擋住。
# 1 m 內沒有任何方塊、1.5 m 內沒有任何球體、也不在有模型的建築外框裡的 post 就刪掉。
import json, os
import numpy as np
from shapely.geometry import Polygon, Point
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
B = np.array([b[1:3] for g in w['groups'] for b in g.get('b', [])]); S = np.array([s[1:3] for g in w['groups'] for s in g.get('s', [])])
G = [Polygon(g['p']).buffer(1) for g in w['groups'] if 'p' in g]
def orphan(p):
    return (np.sqrt(((B - p[:2]) ** 2).sum(1)).min() > 1.0 and np.sqrt(((S - p[:2]) ** 2).sum(1)).min() > 1.5
            and not any(q.contains(Point(p[:2])) for q in G))
n0 = len(w['posts']); w['posts'] = [p for p in w['posts'] if not orphan(np.array(p[:2]))]
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('removed posts', n0 - len(w['posts']))
