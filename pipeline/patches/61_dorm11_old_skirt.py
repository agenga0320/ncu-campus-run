"""男十一舍重建（續）：拿掉沿舊 OSM 外框的地形接合牆（頂在舊一樓 28.27），
廣場東緣原本靠著舊樓，現在露出約 1 m 落差，補一段和西側同款的欄杆與碰撞。
"""
from pathlib import Path
import os, json
p = Path(__file__).resolve().parents[2] / 'data/walk114.json'
w = json.loads(p.read_bytes())
if w.get('dorm11OldSkirt'): raise SystemExit()
skirt = next(o for o in w['groups'] if o['n'].startswith('15 '))
def old(f):
    pts = f[1:]
    return all(273.5 < x < 317.1 and -274.4 < y < -240.8 for x, y, _ in pts) and abs(max(z for *_, z in pts) - 28.27) < .01
n = sum(map(old, skirt['f']))
assert n == 68, n
skirt['f'] = [f for f in skirt['f'] if not old(f)]
plaza = next(o for o in w['groups'] if o['n'] == '40 男十一舍前廣場')
f = plaza['f']
a, b, za, zb = -243.2, -247.8, 27.645, 28.025      # 廣場東緣 x 301.86 的鋪面高
for top, wd, h, col in [(.62, .32, .72, 'B4AA9E'), (.67, .39, .09, 'DFD5C6')]:
    l, r = 301.69 - wd / 2, 301.69 + wd / 2
    v = [[l, a, za + top], [l, b, zb + top], [r, b, zb + top], [r, a, za + top]]
    u = [[x, y, t - h] for x, y, t in v]
    f.extend([[col, *v], [col, *u[::-1]]])
    for i in range(4): f.append([col, v[i - 1], u[i - 1], u[i], v[i]])
w['collision'].append(dict(p=[[301.54, a], [301.54, b], [301.84, b], [301.84, a], [301.54, a]], holes=[]))
w['dorm11OldSkirt'] = True
tmp = p.with_suffix('.tmp')
tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
os.replace(tmp, p)
