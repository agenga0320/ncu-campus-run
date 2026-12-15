# 刪掉沒有樹幹的樹冠：06_cleartrees 和更早的處理拿掉了一些樹幹，但同一棵樹的其他樹冠球還在，變成浮在空中的葉子。
# 樹冠球 3 m 內沒有任何細長柱體（樹幹，粗細 1.2 m 以下）就刪掉。
import json, os
import numpy as np
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
g = next(g for g in w['groups'] if g['n'].startswith('03 '))
T = np.array([b[1:3] for b in g['b'] if b[4] <= 1.2 and b[5] <= 1.2])
S = np.array([s[1:3] for s in g['s']])
d = np.sqrt(((S[:, None, :] - T[None, :, :]) ** 2).sum(-1)).min(1)
n0 = len(g['s']); g['s'] = [s for s, k in zip(g['s'], d) if k <= 3]
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('removed canopies', n0 - len(g['s']))
