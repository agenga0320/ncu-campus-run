# 操場「中央大學」大字中間的校徽改成照 pipeline/ncu-emblem.png（校徽圖）排出來的色塊：
# 圖縮成每格 0.12 m 的格子，每格歸到藍、黃、紅、黑、白五色之一，同一列同色相連的格子併成一塊扁平方塊。
# 每塊的高度跟著底下的地面（操場西高東低），頂面比地面高一點。
# 三角形外面的白底（和圖邊相連的白色）不畫。方向和舊校徽一樣：三角形寬邊朝西（-x），尖端朝東，校名在西側。
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
g = next(g for g in w['groups'] if g['n'].startswith('09 '))
old = [b for b in g['b'] if b[0] != '2f5a2c']           # 舊校徽：白三角＋灰框
z, th = old[0][3], old[0][6]
g['b'] = [b for b in g['b'] if b[0] == '2f5a2c']         # 只留大字
PAL = {'1f5aa6': (31, 90, 166), 'f6d32b': (246, 211, 43), 'd42a25': (212, 42, 37), '1b1b1b': (27, 27, 27), 'ffffff': (255, 255, 255)}
names = list(PAL); ref = np.array([PAL[k] for k in names], float)
im = np.asarray(Image.open('pipeline/ncu-emblem.png').convert('RGB'), float)
cls = np.argmin(((im[:, :, None, :] - ref[None, None]) ** 2).sum(-1), -1)
white = cls == names.index('ffffff')
lab, _ = ndimage.label(white)
edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
bg = np.isin(lab, list(edge))
ys, xs = np.where(~bg); top, bot, left, right = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
W = 18.0                                                  # 校徽寬（南北向，公尺）
cell = 0.12; s = W / (right - left)                       # 公尺 / 像素
nu, nv = int(round(W / cell)), int(round((bot - top) * s / cell))
cx, cy = 418.0, 31.0                                      # 舊校徽中心
grid = np.full((nv, nu), -1)
for j in range(nv):
    for i in range(nu):
        v = top + (j + .5) * cell / s; u = left + (i + .5) * cell / s
        if not bg[int(v), int(u)]: grid[j, i] = cls[int(v), int(u)]
d = w['dem']
def ground(x, y):  # 和 game/core.js 的 ground() 一樣
    fx, fy = (x - d['x0']) / d['step'], (y - d['y0']) / d['step']
    i = min(max(int(np.floor(fx)), 0), d['nx'] - 2); j = min(max(int(np.floor(fy)), 0), d['ny'] - 2); fx -= i; fy -= j
    h = lambda a, b: d['h'][(j + b) * d['nx'] + i + a]
    return h(0, 0) + (h(1, 0) - h(0, 0)) * fx + (h(0, 1) - h(0, 0)) * fy if fx + fy <= 1 else h(1, 1) + (h(0, 1) - h(1, 1)) * (1 - fx) + (h(1, 0) - h(1, 1)) * (1 - fy)
n = 0
for j in range(nv):                                       # 圖的往下 → 往東（+x）；往右 → 往北（+y）
    i = 0
    while i < nu:
        c = grid[j, i]; k = i
        while k < nu and grid[j, k] == c: k += 1
        if c >= 0:
            x = cx - nv * cell / 2 + (j + .5) * cell
            y = cy - nu * cell / 2 + (i + k) / 2 * cell
            zt = max(ground(x, y - (k - i) * cell / 2), ground(x, y + (k - i) * cell / 2), ground(x, y)) + th / 2 - .1  # 頂面高出地面 0.07 m（地面有坡度）
            g['b'].append([names[c], round(x, 3), round(y, 3), round(zt, 3), cell, (k - i) * cell, th, 0]); n += 1
        i = k
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('emblem tiles', n, 'grid', nu, 'x', nv, 'size', W, 'x', round(nv * cell, 1))
