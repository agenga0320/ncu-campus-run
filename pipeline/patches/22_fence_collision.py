# 棒球場圍籬、網球場（羽球場）旁擋牆原本只有外觀，人可以直接穿過去。
# 把 10、11 群組裡的網片／牆板（薄而長、高 1.5 m 以上的方塊）照實際位置和角度加成碰撞外框；網片之間原本的缺口（出入口）保留。
import json, math, os
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
added = 0
for g in w['groups']:
    if not g['n'].startswith(('10 ', '11 ')): continue
    for c, x, y, z, bw, bl, h, a in g['b']:
        if h < 1.5 or min(bw, bl) > 0.3 or max(bw, bl) < 1.5: continue
        ux, uy, vx, vy = math.cos(a) * bw / 2, math.sin(a) * bw / 2, math.sin(a) * bl / 2, -math.cos(a) * bl / 2  # 寬沿 (cos a, sin a)
        p = [[round(x + sx * ux + sy * vx, 4), round(y + sx * uy + sy * vy, 4)] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
        if not any(q['p'] == p for q in w['collision']): w['collision'].append({'p': p, 'holes': []}); added += 1
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('fence panels', added)
