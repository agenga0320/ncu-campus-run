# 客家學院模型方向不對：順時針轉 90°（旋轉角 97° → 7°，繞模型中心）。
# 碰撞範圍、建築外框、門口、招牌和出發點跟著一起轉，牆和看到的模型才對得上。
import json, math, os
P = 'data/walk114.json'; M = 'data/models.json'
w = json.load(open(P, encoding='utf8')); L = json.load(open(M, encoding='utf8'))
e = next(e for e in L['models'] if e['model'] == 'hakka-college')
assert e['placement'][3] == 97
e['placement'][3] = 7; e['sha256'] = ''
cx, cy = e['placement'][:2]
def rot(x, y):  # 順時針 90°：(dx, dy) → (dy, -dx)
    return [round(cx + (y - cy), 4), round(cy - (x - cx), 4)]
g = next(g for g in w['groups'] if g.get('model') == 'hakka-college')
old = [list(p) for p in g['p']]
for c in w['collision']:
    if [list(p) for p in c['p']] == old: c['p'] = [rot(*p) for p in c['p']]
g['p'] = [rot(*p) for p in g['p']]; g['door'] = rot(*g['door'])
s = next(s for s in w['signs'] if s[0] == '客家學院')
s[1:3] = rot(s[1], s[2]); s[3] = round(s[3] - math.pi / 2, 4); s[5:7] = rot(s[5], s[6]); s[7:9] = rot(s[7], s[8])
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
open(M + '.tmp', 'w', encoding='utf8').write(json.dumps(L, ensure_ascii=False, indent=1)); os.replace(M + '.tmp', M)
print('hakka angle 7')
