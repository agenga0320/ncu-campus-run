"""Remove the obsolete PIL filler against the west wall of 男十二舍.
The two rebuilt dorms are separate, and there is an open north-south path.
The original filler has no collision polygon of its own.
"""
import json,os
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
g=next((g for g in w['groups']if g['n']=='08 曦望居／男十二舍穿越通道'),None)
if g:
 assert not g.get('model') and len(g['f'])==6 and len(g['b'])==4 and not g['s']
 assert sum(f[0]=='9a5044'for f in g['f'])==4
 assert all(266.3<x<268.01 and 355<y<370 for _,*pts in g['f'] for x,y,z in pts)
 assert all(266.3<b[1]<268.01 and 355<b[2]<370 for b in g['b'])
 w['groups'].remove(g)
 tmp=p.with_suffix('.clear.tmp')
 tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
 os.replace(tmp,p)
