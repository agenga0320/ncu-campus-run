# OSM 268824431（原「034 建築 268824431」）是男六舍和男七舍之間的連通道，取名。
# 名字加進 originalNames，不另掛招牌；下拉選單和鳥瞰標籤用新名字。
import json, os
P = 'data/walk114.json'; M = 'data/models.json'
w = json.load(open(P, encoding='utf8')); L = json.load(open(M, encoding='utf8'))
old, name = '建築 268824431', '男六男七連通道'
g = next(g for g in w['groups'] if g['n'].endswith(' ' + old)); g['n'] = g['n'].split()[0] + ' ' + name
next(s for s in w['signs'] if s[0] == old)[0] = name
if name not in w['originalNames']: w['originalNames'].append(name)
next(e for e in L['models'] if e['model'] == 'osm-268824431')['group'] = g['n']
for path, obj, kw in ((P, w, dict(separators=(',', ':'))), (M, L, dict(indent=1))):
    open(path + '.tmp', 'w', encoding='utf8').write(json.dumps(obj, ensure_ascii=False, **kw)); os.replace(path + '.tmp', path)
print('renamed', g['n'])
