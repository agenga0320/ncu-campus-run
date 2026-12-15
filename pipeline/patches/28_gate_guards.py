# 出入口：正門、後門、宵夜街側門、前瞻中心側門、環工所側門、客家學院側門各站一位警衛 NPC（其他出入口不算）。
# guards = [東, 北, 面向東, 面向北]：站在出入口內側、路邊，面向道路；加碰撞柱，人不能穿過。
# 鳥瞰標籤：新增出入口名稱的招牌資料（hide=1 不進下拉選單，名字加進 originalNames 不掛招牌牌子）；
# 正門已有「中大正門（正門牌樓）」標籤；「後門警衛室」改名「後門」。
import json, os
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
w['guards'] = [
    [1023.91, 15.36, 0.009, 1.0],      # A 正門
    [-82.15, -257.27, -0.998, -0.066],  # C 後門
    [164.94, -266.96, -1.0, -0.01],     # D 宵夜街側門
    [-455.1, -184.22, -0.967, 0.255],   # 2 前瞻中心側門
    [-422.32, 121.51, -0.881, -0.473],  # 3 環工所側門
    [-186.71, 357.41, -0.471, -0.882],  # 4 客家學院側門
]
for x, y, *_ in w['guards']:
    if [x, y, 0.3] not in w['posts']: w['posts'].append([x, y, 0.3])
for s in w['signs']:
    if s[0] == '後門警衛室': s[0] = '後門'
LABELS = [('宵夜街側門', 161, -273), ('前瞻中心側門', -458, -188), ('環工所側門', -428, 123), ('客家學院側門', -192, 356)]
for n, x, y in LABELS:
    if not any(s[0] == n for s in w['signs']):
        w['signs'].append([n, x, y, 0, 6, x, y, x, y, 0, 1])
    if n not in w['originalNames']: w['originalNames'].append(n)
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('guards', len(w['guards']))
