from pathlib import Path
import math,json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
g=next(g for g in w['groups'] if g['n'].startswith('03 林'))
for x,y,dx in [(296.2711,293.9449,-5.3),(305.263,293.5636,5.3)]:
 trees=[t for t in g['b']+g['s'] if math.hypot(t[1]-x,t[2]-y)<1.94]
 assert len(trees)==3
 for t in trees:t[1]=round(t[1]+dx,4);t[3]=round(t[3]-dx*.056,4)
tmp=p.with_suffix('.guest.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
