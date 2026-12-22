"""普化館南側的導覽點沿環廊軸移至既有開放路面，避開原有家具。"""
import json, os
from pathlib import Path
file = Path(__file__).resolve().parents[2] / 'data/walk114.json'
raw = file.read_bytes()
w = json.loads(raw)
sign = next(s for s in w['signs'] if s[0]=='理學院教學館(普化實驗大樓)')
assert sign[5:7]==[28.77,359.36]
sign[7:9] = [27.9,350.55]
tmp = file.with_suffix('.i96.tmp')
if file.read_bytes()!=raw:
    raise RuntimeError('walk114.json changed')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')), 'utf8')
os.replace(tmp,file)
