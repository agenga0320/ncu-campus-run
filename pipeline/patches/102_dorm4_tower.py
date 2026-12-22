"""女四舍東端改為一座獨立圓塔（patch 100 誤作兩座半圓凸出），同步碰撞外框與高度。"""
from pathlib import Path
import json, os

file = Path(__file__).resolve().parents[2]/'data/walk114.json'
w = json.loads(file.read_bytes())
if w.get('dorm4Tower'):
    raise SystemExit()
main = [[-50.7, -202.0], [-50.7, -197.4], [-48.4, -197.4], [-48.4, -193.0], [-3.38, -193.0], [-3.38, -206.0], [-48.4, -206.0], [-48.4, -202.0], [-50.7, -202.0]]
tower = [[1.72, -196.9], [1.648, -197.449], [1.436, -197.96], [1.099, -198.399], [0.66, -198.736], [0.149, -198.948], [-0.4, -199.02], [-0.949, -198.948], [-1.46, -198.736], [-1.899, -198.399], [-2.236, -197.96], [-2.448, -197.449], [-2.52, -196.9], [-2.448, -196.351], [-2.236, -195.84], [-1.899, -195.401], [-1.46, -195.064], [-0.949, -194.852], [-0.4, -194.78], [0.149, -194.852], [0.66, -195.064], [1.099, -195.401], [1.436, -195.84], [1.648, -196.351], [1.72, -196.9]]
g = next(g for g in w['groups'] if g.get('model') == 'osm-268843080')
c = next(c for c in w['collision'] if c['p'] == g['p'])
c.update(p=main, holes=[])
w['collision'].append(dict(p=tower, holes=[]))
g.update(p=main, holes=[], h=28.0)
w['dorm4Tower'] = True
tmp = file.with_suffix('.i102.tmp'); tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
os.replace(tmp, file)
