# 依編號順序，把還沒套用的修補腳本套到 data/walk114.json 上。
# 已套用的記在 walk114.json 的 "patches" 清單，所以重跑是安全的：只會補跑新的或還沒跑過的。
# 用法（在專案根目錄）：python pipeline/patches/run_all.py
#   --list   只列出每支腳本是否已套用
import json, os, subprocess, sys
from pathlib import Path

DATA = Path('data/walk114.json')
HERE = Path(__file__).parent
scripts = sorted(HERE.glob('[0-9]*_*.py'), key=lambda p: (int(p.stem.split('_')[0]), p.name))

def load(): return json.loads(DATA.read_text(encoding='utf8'))
def save(d):
    tmp = DATA.with_suffix('.tmp')
    tmp.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    os.replace(tmp, DATA)

done = load().get('patches', [])
for p in scripts:
    mark = '已套用' if p.stem in done else '未套用'
    print(f'{mark}  {p.name}')
if '--list' in sys.argv: sys.exit()

for p in scripts:
    if p.stem in done: continue
    print('執行', p.name, flush=True)
    subprocess.run([sys.executable, str(p)], check=True, env={**os.environ, 'PYTHONIOENCODING': 'utf8'})
    d = load(); d.setdefault('patches', []).append(p.stem); save(d); done = d['patches']
print('完成')
