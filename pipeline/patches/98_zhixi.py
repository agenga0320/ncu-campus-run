"""志希館依實景重建：碰撞、入口台階行走面、門前鋪面與西側樹木。
外框由 ncu-zhi-xi/build_zhixi.py 的 deck.json 產生。鋪面形狀依國土測繪中心 2024 正射影像。
"""
from pathlib import Path
import copy, json, math, os

file = Path(__file__).resolve().parents[2]/'data/walk114.json'
raw = file.read_bytes()
w = json.loads(raw)
if w.get('zhixiDeck'):
    raise SystemExit()
spec = json.loads('{"z":19.25,"lift":-2.5,"h":40.6,"main":[[138,237.3],[159.3,237.3],[159.3,232.8],[178.2,232.8],[178.2,237.3],[195.5,237.3],[195.5,235.9],[196.3,235.0],[197.35,234.85],[198.4,235.0],[199.2,235.9],[199.2,261.4],[177.8,261.4],[177.8,266.6],[159.3,266.6],[159.3,261.4],[138,261.4],[138,237.3]],"solid":[[[159.4,227.6],[161.82,227.6],[161.82,232.9],[159.4,232.9],[159.4,227.6]],[[177.18,227.6],[178.2,227.6],[178.2,232.9],[177.18,232.9],[177.18,227.6]],[[138,237.4],[138,235.9],[138.8,235.0],[139.85,234.85],[140.9,235.0],[141.72,235.9],[141.72,237.4],[138,237.4]]],"posts":[[142.2,232.0,0.13],[146.375,232.0,0.13],[150.55,232.0,0.13],[154.725,232.0,0.13],[158.9,232.0,0.13],[178.6,232.0,0.13],[182.7,232.0,0.13],[186.8,232.0,0.13],[190.9,232.0,0.13],[195.0,232.0,0.13],[164.6,228.1,0.05],[164.6,230.6,0.05],[174.4,228.1,0.05],[174.4,230.6,0.05]],"walk":[[[161.8,229.4,19.25],[177.2,229.4,19.25],[177.2,232.8,19.25],[161.8,232.8,19.25]],[[161.8,228.95,19.075],[177.2,228.95,19.075],[177.2,229.4,19.075],[161.8,229.4,19.075]],[[161.8,228.5,18.9],[177.2,228.5,18.9],[177.2,228.95,18.9],[161.8,228.95,18.9]],[[161.8,228.05,18.725],[177.2,228.05,18.725],[177.2,228.5,18.725],[161.8,228.5,18.725]]]}')
DEM = w['dem']
def H(x, y):
    u, v = (x-DEM['x0'])/DEM['step'], (y-DEM['y0'])/DEM['step']
    i, j = int(u), int(v); u -= i; v -= j
    h = lambda a, b: DEM['h'][(j+b)*DEM['nx']+i+a]
    if u+v <= 1: return h(0,0)*(1-u-v)+h(1,0)*u+h(0,1)*v
    return h(1,1)*(u+v-1)+h(0,1)*(1-u)+h(1,0)*(1-v)
group = lambda s: next(g for g in w['groups'] if g['n'].startswith(s))

g = group('020 ')
assert g['model'] == 'zhi-xi'
at = [i for i, c in enumerate(w['collision']) if c['p'] == g['p']]
assert len(at) == 1
skirt = group('15 '); n = len(skirt['f'])
skirt['f'] = [f for f in skirt['f'] if abs(max(p[2] for p in f[1:])-g['z0']) > .0001 or not all(137 < p[0] < 198 and 230 < p[1] < 263 for p in f[1:])]
assert n-len(skirt['f']) == 102, n-len(skirt['f'])
w['collision'][at[0]] = dict(p=spec['main'], holes=[])
w['collision'] += [dict(p=p, holes=[]) for p in spec['solid']]
g.update(p=spec['main'], holes=[], z0=spec['z'], h=spec['h'], door=[168.7, 232.8])
w['terrainFit']['zhi-xi'] = spec['lift']
w['zhixiDeck'] = dict(walk=spec['walk'])
w['refined']['志希館'] = .4
s = next(a for a in w['signs'] if a[0] == '志希館')
s[1:10] = [168.7, 232.8, 0, s[4], 168.7, 232.8, 168.7, 215, spec['z']]
w['posts'] += spec['posts']

# 車道口的兩棵行道樹移到西側樹林，並依空拍補幾棵
trees = group('03 林蔭')
def tree(x, y):
    near = lambda b: math.dist(b[1:3], (x, y)) < .05
    i = next(i for i, b in enumerate(trees['s']) if near(b))
    return next(b for b in trees['b'] if near(b)), trees['s'][i:i+2], next(p for p in w['posts'] if math.dist(p[:2], (x, y)) < .05)
def shift(items, a, X, Y):
    t, crown, p = items
    for b in [t, *crown]: b[1] += X-a[0]; b[2] += Y-a[1]; b[3] += H(X, Y)-H(*a)
    p[:2] = [X, Y]
A, B = (174.82, 205.69), (165.82, 205.66)
first, second = tree(*A), tree(*B)
A, B = tuple(first[0][1:3]), tuple(second[0][1:3])
extra = [(copy.deepcopy(first if i % 2 else second), A if i % 2 else B, p) for i, p in enumerate([(139.5, 222.5), (149.5, 214), (142, 213.5), (202.9, 249.5), (189.5, 224.5)])]
shift(first, A, 147.5, 224); shift(second, B, 141, 229.5)
for items, a, p in extra:
    shift(items, a, *p); trees['b'].append(items[0]); trees['s'] += items[1]; w['posts'].append(items[2])

visible, floor = [], []
def tile(x, X, y, Y, c):
    q = [[x, y, H(x, y)+.05], [X, y, H(X, y)+.05], [X, Y, H(X, Y)+.05], [x, Y, H(x, Y)+.05]]
    visible.append([c, *q]); floor.append(['C6BBAB', *q])
y = 203.95
while y < 227.4:
    Y = min(y+1, 227.45); m = (y+Y)/2
    half = 7.7 if m < 210.4 else max(8.9, 16.8*math.sqrt(max(0, 1-((m-218.6)/8.6)**2)))
    n = 18
    for i in range(n):
        a, b = 169-half+2*half*i/n, 169-half+2*half*(i+1)/n
        tile(a, b, y, Y, 'A27F72' if i in (4, 13) or int(y) % 5 == 0 else '95857A')
    y = Y
w['paths'].append([[169, 203.589], [169, 229.2]])
w['groups'].append(dict(n='98 志希館前鋪面', b=[], s=[], f=visible))
group('22 ')['f'] += floor
if file.read_bytes() != raw: raise RuntimeError('walk114.json changed')
tmp = file.with_suffix('.i98.tmp'); tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
os.replace(tmp, file)
