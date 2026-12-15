# 發佈前跑這支：檢查遊戲程式語法，並把網頁引用的檔案加上新的版本號（?v=時間），避免瀏覽器用到舊的快取。
# 用法（在專案根目錄）：python tools/release.py          → 檢查＋更新版本號
#                       python tools/release.py --check  → 只檢查
import json, re, subprocess, sys, time
from pathlib import Path

PAGE = Path('outputs/NCU-Walk.html')
page = PAGE.read_text(encoding='utf8')
files = json.loads(re.search(r'FILES=(\[[^\]]*\])', page).group(1))
missing = [f for f in files if not Path('game', f).exists()]
assert not missing, missing
code = '\n'.join(Path('game', f).read_text(encoding='utf8') for f in files)
Path('scratch').mkdir(exist_ok=True)
Path('scratch/ncu-game-check.js').write_text(code, encoding='utf8')
r = subprocess.run(['node', '-e', "new Function(require('fs').readFileSync('scratch/ncu-game-check.js','utf8'));console.log('語法 OK')"],
                   capture_output=True, text=True, encoding='utf8')
print(r.stdout.strip() or r.stderr.strip())
if r.returncode: sys.exit(1)
if '--check' in sys.argv: sys.exit()
v = time.strftime('%Y%m%d%H%M%S')
page = re.sub(r"\?v=[0-9A-Z]+", '?v=' + v, page)
page = re.sub(r"const V='[0-9A-Z]+'", f"const V='{v}'", page)
PAGE.write_text(page, encoding='utf8')
print('版本號', v)
