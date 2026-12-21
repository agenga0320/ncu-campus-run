"""移除 80 至 83 版更換建築後，仍在舊入口、舊角柱與舊外框上的地形接合面。
六組皆已有入土地基。依舊頂標高及座標範圍雙重定位，保留志道樓等鄰棟的接合。
"""
import json, os
from pathlib import Path

# 原接合面頂標高、東西南北界及片數
REMOVED = [
    (20.4688, -154, -90, -28, 104, 138),     # 依仁堂
    (27.35758, 253, 260, -191, -190, 8),     # 國際學生宿舍北側
    (23.5629, 370, 371, -260, -253, 8),      # 連通道
    (24.46879, 358, 387, -253, -214, 8),     # 男六舍
    (25.51584, 337, 344, -253, -252, 8),     # 男七舍
    (26.241391, 211, 269, -275, -261, 25),   # 女十四舍
]

if __name__ == '__main__':
    p = Path(__file__).resolve().parents[2] / 'data/walk114.json'
    w = json.loads(p.read_bytes())
    if w.get('retiredEntranceSkirts'):
        raise SystemExit()
    skirt = next(g for g in w['groups'] if g['n'].startswith('15 '))
    for h, a, b, c, d, count in REMOVED:
        old = len(skirt['f'])
        skirt['f'] = [f for f in skirt['f'] if not (
            abs(max(z for x, y, z in f[1:]) - h) < .0001 and
            all(a < x < b and c < y < d for x, y, z in f[1:]))]
        assert old - len(skirt['f']) == count, (h, old - len(skirt['f']))
    w['retiredEntranceSkirts'] = True
    tmp = p.with_suffix('.i88.tmp')
    tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
    os.replace(tmp, p)

