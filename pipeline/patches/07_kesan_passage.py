# 兩棟只有 OSM 編號的連通棟取名，並讓科三館穿堂下面可以走過去（文學館穿堂原本就可以，見 04_passage.py）。
#   OSM 268846333 → 科三館穿堂：models.json 設 floor=3.2（一樓壓成架空），拿掉它的碰撞外框
#   OSM 268845987 → 文學館穿堂：只改名
# 名字加進 originalNames，不在牆外另掛招牌（穿堂沒有掛招牌的牆面）；鳥瞰標籤和下拉選單會用新名字。
# 改完要跑 python tools/sync_models.py 重新產生科三館穿堂的模型。
import json, os
from shapely.geometry import Polygon
P = 'data/walk114.json'; M = 'data/models.json'
w = json.load(open(P, encoding='utf8')); L = json.load(open(M, encoding='utf8'))
for osm, name, floor in (('268846333', '科三館穿堂', 3.2), ('268845987', '文學館穿堂', None)):
    old = '建築 ' + osm
    g = next(g for g in w['groups'] if g['n'].endswith(' ' + old))
    gid = g['n'].split()[0]; g['n'] = f'{gid} {name}'
    s = next(s for s in w['signs'] if s[0] == old); s[0] = name
    if name not in w['originalNames']: w['originalNames'].append(name)
    e = next(e for e in L['models'] if e['model'] == 'osm-' + osm); e['group'] = g['n']
    if floor:
        e['floor'] = floor; g['passage'] = 1
        fp = Polygon(g['p']).buffer(0); n0 = len(w['collision'])
        w['collision'] = [c for c in w['collision'] if not Polygon(c['p']).buffer(0).within(fp.buffer(0.5))]
        assert n0 - len(w['collision']) == 1, (n0, len(w['collision']))
for path, obj, kw in ((P, w, dict(separators=(',', ':'))), (M, L, dict(indent=1))):
    open(path + '.tmp', 'w', encoding='utf8').write(json.dumps(obj, ensure_ascii=False, **kw)); os.replace(path + '.tmp', path)
print('done')
