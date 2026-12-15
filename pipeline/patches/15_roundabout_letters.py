# 正門圓環草坪：照實景照片重做「中央大學」四個字和校徽（取代 09 群組裡原本的方塊字和 14_emblem 的彩色校徽）。
# 草坪內緣約 x 389.7～439.2、y -48～109。照片量出來：字寬約字距的 0.78，校徽寬約字距的 0.56，五樣東西等距排列，
# 校徽在「大」和「央」正中間，頂邊和字的頂邊切齊；字頭朝西（行政大樓），從正門那側看由右到左讀「中央大學」。
#   字：標楷體 kaiu.ttf 排出字形，筆畫加粗成約 1.3 m 寬的綠籬，每 0.5 m 一叢黃綠色灌木球（顏色略有深淺）
#   校徽：石板浮雕，照 pipeline/ncu-emblem.png 的圖案，但改成灰階（淺灰石面、深灰刻線），厚 0.3 m
import json, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
P = 'data/walk114.json'; w = json.load(open(P, encoding='utf8'))
g = next(g for g in w['groups'] if g['n'].startswith('09 '))
g['b'] = []; g['s'] = []
d = w['dem']
def ground(x, y):
    fx, fy = (x - d['x0']) / d['step'], (y - d['y0']) / d['step']
    i = min(max(int(np.floor(fx)), 0), d['nx'] - 2); j = min(max(int(np.floor(fy)), 0), d['ny'] - 2); fx -= i; fy -= j
    h = lambda a, b: d['h'][(j + b) * d['nx'] + i + a]
    return h(0, 0) + (h(1, 0) - h(0, 0)) * fx + (h(0, 1) - h(0, 0)) * fy if fx + fy <= 1 else h(1, 1) + (h(0, 1) - h(1, 1)) * (1 - fx) + (h(1, 0) - h(1, 1)) * (1 - fy)

CY, PITCH = 30.5, 23.0            # 校徽中心 y、五樣東西的間距（公尺）
X0, CH = 403.0, 18.0              # 字頂（西緣）的 x、字的大小
centers = {'學': CY - 2 * PITCH, '大': CY - PITCH, '央': CY + PITCH, '中': CY + 2 * PITCH}
font = ImageFont.truetype('C:/Windows/Fonts/kaiu.ttf', 900)
cell = 0.5; R = random.Random(15)
greens = ['a2ab48', '96a042', 'adb550', '8c983d', 'b6ba58']
n = 0
for ch, cy in centers.items():
    im = Image.new('L', (1000, 1000), 0); ImageDraw.Draw(im).text((500, 500), ch, fill=255, font=font, anchor='mm')
    a = np.asarray(im) > 128
    ys, xs = np.where(a); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = CH / max(a.shape)                                    # 公尺 / 像素
    a = ndimage.binary_dilation(a, iterations=max(1, int(0.3 / s)))   # 筆畫加粗成綠籬
    hgt, wid = a.shape[0] * s, a.shape[1] * s
    for j in range(int(hgt / cell)):
        for i in range(int(wid / cell)):
            if not a[min(int((j + .5) * cell / s), a.shape[0] - 1), min(int((i + .5) * cell / s), a.shape[1] - 1)]: continue
            x = X0 + (CH - hgt) / 2 + (j + .5) * cell + R.uniform(-.08, .08)   # 字形往下 → 往東
            y = cy - wid / 2 + (i + .5) * cell + R.uniform(-.08, .08)          # 字形往右 → 往北
            dia = R.uniform(.75, .9); hh = R.uniform(.8, 1.0)
            g['s'].append([R.choice(greens), round(x, 3), round(y, 3), round(ground(x, y) + hh * .4, 3), round(dia, 2), round(dia, 2), round(hh, 2)]); n += 1

# 校徽石板
PAL = {(31, 90, 166): 'b4b3ac', (246, 211, 43): 'cfcec7', (212, 42, 37): '7f7e78', (27, 27, 27): '6c6b66', (255, 255, 255): 'e2e1db'}
ref = np.array(list(PAL), float); names = list(PAL.values())
img = np.asarray(Image.open('pipeline/ncu-emblem.png').convert('RGB'), float)
cls = np.argmin(((img[:, :, None, :] - ref[None, None]) ** 2).sum(-1), -1)
white = cls == 4; lab, _ = ndimage.label(white)
bg = np.isin(lab, list(set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}))
ys, xs = np.where(~bg); top, bot, left, right = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
EW = PITCH * 0.56; ec = 0.1; s = EW / (right - left)
nu, nv = int(round(EW / ec)), int(round((bot - top) * s / ec))
m = 0
for j in range(nv):
    row = []
    for i in range(nu):
        v, u = int(top + (j + .5) * ec / s), int(left + (i + .5) * ec / s)
        row.append(-1 if bg[v, u] else cls[v, u])
    i = 0
    while i < nu:
        c = row[i]; k = i
        while k < nu and row[k] == c: k += 1
        if c >= 0:
            x = X0 + (j + .5) * ec; y = CY - EW / 2 + (i + k) / 2 * ec
            gz = max(ground(x, y - (k - i) * ec / 2), ground(x, y + (k - i) * ec / 2))
            g['b'].append([names[c], round(x, 3), round(y, 3), round(gz + .15 - .1, 3), ec, round((k - i) * ec, 3), .3, 0]); m += 1
        i = k
open(P + '.tmp', 'w', encoding='utf8').write(json.dumps(w, ensure_ascii=False, separators=(',', ':'))); os.replace(P + '.tmp', P)
print('hedge shrubs', n, 'emblem tiles', m, 'emblem', round(EW, 1), 'x', round(nv * ec, 1))
