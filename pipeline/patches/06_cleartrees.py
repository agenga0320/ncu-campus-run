# 把擋住館舍入口的樹拿掉：每個館舍「入口點 (tx,ty) → 站立點 (q,r)」兩側 4 m、入口周圍 6 m 內的樹，
# 加上工程五館入口前（路口那排行道樹、往入口那條步道兩旁）使用者指定的區域。只跑一次（treeClear 旗標）。
import json, math, os, time
P = 'data/walk114.json'
D = json.load(open(P, encoding='utf8'))
assert not D.get('treeClear'), 'already cleared'
g = next(g for g in D['groups'] if g['n'].startswith('03 '))

def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

def blocked(x, y):
    if -438 < x < -403 and -70.5 < y < -64: return True      # 工程五館：路口南側那排行道樹
    if -417 < x < -403 and -111 < y < -64: return True       # 工程五館：入口旁步道兩側
    for s in D['signs']:
        tx, ty, q, r = s[5], s[6], s[7], s[8]
        if math.hypot(x - tx, y - ty) < 6 or seg_d(x, y, tx, ty, q, r) < 4: return True
    return False

gone = [t for t in g['s'] if blocked(t[1], t[2])]
g['s'] = [t for t in g['s'] if not blocked(t[1], t[2])]
brown = lambda c: int(c[0:2], 16) > int(c[2:4], 16) > int(c[4:6], 16) and int(c[0:2], 16) < 0x90
nb = len(g['b'])
g['b'] = [b for b in g['b'] if not (brown(b[0]) and b[4] < 1 and any(math.hypot(b[1] - t[1], b[2] - t[2]) < 2.5 for t in gone))]
print('canopy spheres removed', len(gone), 'trunks removed', nb - len(g['b']))
D['treeClear'] = 1
tmp = P + '.tmp'
json.dump(D, open(tmp, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
for i in range(20):
    try: os.replace(tmp, P); break
    except PermissionError: time.sleep(.5)
