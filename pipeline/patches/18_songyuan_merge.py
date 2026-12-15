# 「松苑餐廳（打啵）」是松苑餐廳的一部分：刪掉它自己的招牌（下拉選單、招牌牌子、鳥瞰標籤都跟著消失），只留「松苑餐廳」。
import json, os
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
w['signs'] = [s for s in w['signs'] if s[0] != '松苑餐廳（打啵）']
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('songyuan signs', sum('松苑' in s[0] for s in w['signs']))
