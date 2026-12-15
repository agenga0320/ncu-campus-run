# 文學館穿堂、科三館穿堂架空後，模型底部是 3D 列印的底座顏色（遊戲裡平常不畫），從下面看是空的。
# 在 models.json 給這兩棟設 recolor：底座顏色改畫成淺色天花板，把底封起來。
import json, os
M = 'data/models.json'; L = json.load(open(M, encoding='utf8'))
for model in ('osm-268845987', 'osm-268846333'):
    e = next(e for e in L['models'] if e['model'] == model)
    e['recolor'] = {'52616A': 'D9D4C6', 'B5BDA6': 'D9D4C6'}
open(M + '.tmp', 'w', encoding='utf8').write(json.dumps(L, ensure_ascii=False, indent=1)); os.replace(M + '.tmp', M)
print('ceiling set')
