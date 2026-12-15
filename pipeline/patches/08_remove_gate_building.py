# 刪除往正門長路上的小建築（OSM 1078713592，原「112 建築 1078713592」）：群組、招牌、碰撞外框、模型檔都拿掉。
# 模型名記在 models.json 的 removed，tools/sync_models.py 不會再把它當新模型加回來。
import json, os
from pathlib import Path
from shapely.geometry import Polygon
P = 'data/walk114.json'; M = 'data/models.json'
w = json.load(open(P, encoding='utf8')); L = json.load(open(M, encoding='utf8'))
osm = '1078713592'; model = 'osm-' + osm
g = next(g for g in w['groups'] if g['n'].endswith('建築 ' + osm))
fp = Polygon(g['p']).buffer(0)
w['groups'].remove(g)
w['signs'] = [s for s in w['signs'] if s[0] != '建築 ' + osm]
n0 = len(w['collision'])
w['collision'] = [c for c in w['collision'] if not Polygon(c['p']).buffer(0).within(fp.buffer(0.5))]
assert n0 - len(w['collision']) == 1, (n0, len(w['collision']))
e = next(e for e in L['models'] if e['model'] == model); L['models'].remove(e)
L.setdefault('removed', []).append(model)
Path('data/models', e['mesh']['file']).unlink(missing_ok=True)
for path, obj, kw in ((P, w, dict(separators=(',', ':'))), (M, L, dict(indent=1))):
    open(path + '.tmp', 'w', encoding='utf8').write(json.dumps(obj, ensure_ascii=False, **kw)); os.replace(path + '.tmp', path)
print('removed', g['n'])
