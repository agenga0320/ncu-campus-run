# 刪掉 08 號修補移除的小建築（正門路南側 x 562～598、y -1.5～16）留下的那塊地：
# 校地外框改成沿路邊直接接過去，並刪掉那塊範圍裡的地面、步道、地形接合面和樹。
import json, os
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
ring = w['boundary'][0]
a, b = ring[61], ring[152]
assert abs(a[0] - 586.55) < .1 and abs(b[0] - 598.23) < .1, (a, b)   # 凸塊兩端都在路邊（y≈16.2）
w['boundary'][0] = ring[62:152] + [ring[62]]
inside = lambda q: 561 < q[0] < 598.4 and -2 < q[1] < 16.1
removed = 0
for g in w['groups']:
    if g['n'].split()[0] not in ('01', '02', '03', '15'): continue
    n = len(g['f']) + len(g['b']) + len(g['s'])
    g['f'] = [f for f in g['f'] if not all(inside(q) for q in f[1:] if isinstance(q, list))]
    g['b'] = [x for x in g['b'] if not inside(x[1:3])]
    g['s'] = [x for x in g['s'] if not inside(x[1:3])]
    removed += n - len(g['f']) - len(g['b']) - len(g['s'])
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('removed pieces', removed)
