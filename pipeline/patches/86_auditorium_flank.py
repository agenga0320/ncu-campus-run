"""校正大講堂靠男十三舍的側牆，保持前廊、原路與人行道。"""
import json, math, os
from pathlib import Path

p = Path(__file__).resolve().parents[2] / 'data/walk114.json'
raw = p.read_bytes()
w = json.loads(raw)
hall = next(g for g in w['groups'] if g.get('model') == 'osm-268824890')
body, = [o for o in w['collision'] if o['p'] == hall['p']]
deck = w['auditoriumDeck']
a = deck['angle']
ox, oy = deck['origin']

def world(x, y):
    return [round(ox + x*math.cos(a) - y*math.sin(a), 6),
            round(oy + x*math.sin(a) + y*math.cos(a), 6)]

for y in (19.18, 38.56):
    target = world(11.65, y)
    if target in hall['p']:
        continue
    i = hall['p'].index(world(7.75, y))
    body['p'][i] = hall['p'][i] = target
if raw != p.read_bytes():
    raise RuntimeError('walk114.json changed while patching')
tmp = p.with_suffix('.a86.tmp')
tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
os.replace(tmp, p)
