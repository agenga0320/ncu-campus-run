"""國鼎圖書資料館西側石階、頂階平臺與普化館新門框的接地範圍。"""
import json, os
from pathlib import Path

file = Path(__file__).resolve().parents[2] / 'data/walk114.json'
raw = file.read_bytes()
w = json.loads(raw)
if w.get('science94'):
    raise SystemExit()

# 3MF 已繪出花崗岩踏面，由 22 組提供對應取高。
floor = next(g for g in w['groups'] if g['n'].startswith('22 '))
x = [234.21675, 234.56676, 234.91675, 235.26675, 237.55]
for i, z in enumerate((19.225, 19.4, 19.575, 19.75)):
    floor['f'].append(['C6BBAB', [x[i],218.39,z], [x[i+1],218.39,z],
                       [x[i+1],236.39,z], [x[i],236.39,z]])

# 樓梯南北端以緩坡銜接草地，沿每階寬度分段，使用同一組頂點繪製並取高。
surface = next(g for g in w['groups'] if g['n'].startswith('93 '))
for y, end, h in [(218.39,215.31,19.19), (236.39,239.47,19.13)]:
    for i,z in enumerate((19.225, 19.4, 19.575, 19.75)):
        quad = [[x[i], y, z], [x[i+1], y, z], [x[i+1], end, h], [x[i], end, h]]
        if end < y:
            quad.reverse()
        floor['f'].append(['C6BBAB', *quad])
        surface['f'].append(['A69F95', *quad])
        if i:
            surface['f'].append(['928778', [x[i],y,z-.175], [x[i],y,z], [x[i],end,h]])
        if i == 3:
            surface['f'].append(['928778', [x[4],y,19.0], [x[4],end,19.0],
                                 [x[4],end,h], [x[4],y,z]])

# 彩環末端的新門框向外凸約 12 cm。
p = [[19.36,356.23], [22.45,355.92], [22.43,355.87], [19.34,356.18], [19.36,356.23]]
w['collision'].append(dict(p=p,holes=[]))
w['science94'] = True
if file.read_bytes() != raw:
    raise RuntimeError('walk114.json changed')
tmp = file.with_suffix('.i94.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')), 'utf8')
os.replace(tmp, file)

