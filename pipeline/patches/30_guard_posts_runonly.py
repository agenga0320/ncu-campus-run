# 警衛只在路跑時出現：拿掉 28 號修補加進 posts 的警衛碰撞柱（改由 game/core.js 的 clear() 在路跑時才檢查 guards）。
import json, os
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
G = [[x, y, 0.3] for x, y, *_ in w.get('guards', [])]
n0 = len(w['posts']); w['posts'] = [p for p in w['posts'] if p not in G]
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('removed guard posts', n0 - len(w['posts']))
