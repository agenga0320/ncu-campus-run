from pathlib import Path
import os,json
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
station=w['youBike']['stations'][0]
station['camera']=[273.38,-1.85]
for s in w['signs']:
 if s[0]=='YouBike｜中央大學圖書館':s[7:9]=station['camera']
 if s[0]=='曦望居中庭':s[7:9]=[245,303]
# Catch the grade on the east lip with the landing, no gap at the perimeter wall.
g=next(g for g in w['groups']if g['n'].startswith('33 曦'))
for x in [252.05,263.33]:
 for y in [340.6,348.4]:
  g['b'].append(['89786B',x,y,19.72,.49,.57,.82,0])
tmp=p.with_suffix('.ubview.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
