"""Use the real dorm plaques, and set the approach within the narrow east lane."""
from pathlib import Path
import json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
for s in w['signs']:
 if s[0]=='曦望居':
  s[5:9]=[263.95,312,270.38,311.83];w['refined'][s[0]]=.326
 if s[0].startswith('曦望居') and s[0] not in w['originalNames']:w['originalNames'].append(s[0])
tmp=p.with_suffix('.xiwang.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)
