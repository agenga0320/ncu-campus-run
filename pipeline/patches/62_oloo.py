"""oloo 共享電動滑板車站點（中央大學 2022-04 試營運公布的 10 處）。
站名：中央社 https://www.cna.com.tw/postwrite/chi/313674、自由時報 https://news.ltn.com.tw/news/life/breakingnews/3897457
位置：OSM 地標換算後取最近的可走地面；「男九舍池塘兩側」放池塘東西各一個。現況站點未經確認。
"""
from pathlib import Path
import os, json, math
p = Path(__file__).resolve().parents[2] / 'data/walk114.json'
w = json.loads(p.read_bytes())
# 重跑時先拿掉自己上次加的看板
w['signs'] = [s for s in w['signs'] if not s[0].startswith('oloo｜')]
# 站名, 站點 x, y, 地面高, 前往時的站位（7 m 內、視線不被擋）
sites = [('男九舍池塘西', 315.7, 279, 19.08, 315.7, 286), ('男九舍池塘東', 349.8, 279, 19.16, 356.8, 279),
         ('圖書館前', 245.7, 28.6, 21.62, 252.7, 28.6), ('松果餐廳', 346.9, -254.5, 24.5, 353.9, -254.5),
         ('宵夜街口', 159, -272.9, 26.37, 166, -272.9), ('女1-4舍', 39.9, -169.7, 23.88, 46.9, -169.7),
         ('松苑餐廳', -129.2, -101.9, 21.42, -122.2, -101.9), ('工程五館', -474.3, -110.7, 20.1, -467.3, -110.7),
         ('依仁堂', -97, 15.7, 19.94, -90, 15.7), ('中大湖', -43.4, 259.1, 16.77, -36.4, 259.1),
         ('綜教館', 87.2, 244.4, 18.19, 94.2, 244.4)]
w['oloo'] = [dict(name=n, center=[x, y]) for n, x, y, *_ in sites]
for n, x, y, z, q, r in sites:
    a = math.atan2(q - x, -(r - y))  # 看板正面朝向站位
    w['signs'].append(['oloo｜' + n, x, y, a, 2.6, x, y, q, r, z])
    w['refined']['oloo｜' + n] = .05
tmp = p.with_suffix('.tmp')
tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
os.replace(tmp, p)
