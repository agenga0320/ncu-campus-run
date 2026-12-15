# 工程一館的中棟（OSM 268841452，原「044 建築 268841452」）實際上和工程一館南翼連在一起，是同一棟。
# 在中棟南面（y -84.3）和南翼北面（y -91.8）之間補一段連接量體：牆色、屋頂、三層窗帶照兩邊模型的顏色和高度，
# 加碰撞外框；中棟改名為工程一館（中棟），不再單獨出現在下拉選單（招牌 hide）。
import json, os
P = 'data/walk114.json'; M = 'data/models.json'
w = json.load(open(P, encoding='utf8')); L = json.load(open(M, encoding='utf8'))
g = next(g for g in w['groups'] if g['n'] == '044 建築 268841452')
g['n'] = '044 工程一館（中棟）'
e = next(e for e in L['models'] if e['model'] == 'osm-268841452'); e['group'] = g['n']
s = next(s for s in w['signs'] if s[0] == '建築 268841452')
s += [0] * (10 - len(s)) if len(s) < 10 else []
s[10:] = [1]  # hide
x0, x1, y0, y1 = 57.4, 79.1, -92.1, -84.0   # 中棟寬度，從南翼北牆接到中棟南牆
bot, roof = 24.9, 36.9                        # 地面（埋一點進地裡）到中棟屋頂
cx, cy, W, Lg = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
B = [['D7C49A', cx, cy, (bot + roof - .1) / 2, W, Lg, roof - .1 - bot, 0],   # 牆
     ['9EA8A7', cx, cy, roof - .05, W, Lg, .12, 0]]                            # 屋頂
for zc in (27.9, 31.5, 35.1):                                                  # 東西兩面各三層窗帶
    for x in (x0 - .05, x1 + .05):
        B.append(['3A5863', x, cy, zc, .08, Lg - 1.6, 1.5, 0])
g['b'] = B
w['collision'].append({'p': [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]], 'holes': []})
for path, obj, kw in ((P, w, dict(separators=(',', ':'))), (M, L, dict(indent=1))):
    open(path + '.tmp', 'w', encoding='utf8').write(json.dumps(obj, ensure_ascii=False, **kw)); os.replace(path + '.tmp', path)
print('connector added')
