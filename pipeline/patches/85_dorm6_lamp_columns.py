"""男六舍 N4 西面矮牆前的四根花崗石圓燈柱（住宿組宿舍介紹男六舍外觀照片）。
柱身畫在男六舍模型裡（build_dorm6_7.py），這裡只加柱位碰撞。柱距依照片推估。
"""
import json, os
from pathlib import Path

p = Path(__file__).resolve().parents[2] / 'data/walk114.json'
w = json.loads(p.read_bytes())
if w.get('dorm6Lamps'): raise SystemExit()
for y in (-225.0, -228.5, -232.0, -235.5):
    w['posts'].append([364.3, y, .3])
w['dorm6Lamps'] = True
tmp = p.with_suffix('.i85.tmp'); tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8'); os.replace(tmp, p)
