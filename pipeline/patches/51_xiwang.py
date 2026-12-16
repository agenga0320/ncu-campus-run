"""Use the split-level dorm model and its integrated footings. Keep existing ground grades."""
import os,json
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if 'xiDeckOffset' in w:raise SystemExit()
k='osm-202805969'
assert w['terrainFit'][k]==-1.02
w['xiDeckOffset']=4.30
w['terrainFit'][k]=-5.32
groups={g['n'][:2]:g for g in w['groups'] if g['n'] in ['15 地形接合面','33 曦望居穿堂與平台','45 曦望居高差基座']}
s=groups['15'];m=len(s['f'])
s['f']=[f for f in s['f'] if not (199<f[1][0]<265 and 280<f[1][1]<373 and f[0] in ('918F84','88877F') and abs(f[1][2]-19.1018)<.001)]
assert m-len(s['f'])==694,m-len(s['f'])
g=groups['33'];g['b']=[b for b in g['b'] if b[0] not in ('AD705C','9A5844')]
groups['45']['b']=[]
def rect(x,X,y,Y):
 w['collision'].append({'p':[[x,y],[X,y],[X,Y],[x,Y],[x,y]],'holes':[]})
for x,X in [(232.12,239.59),(245.76,262.99)]:rect(x,X,282.93,283.5)
for x in [225.53,232.38,239.23,246.08]:rect(x-.35,x+.35,282.33,284.5)
rect(262.51,263.6,288.55,304.78)
rect(262.17,263.75,309.09,309.81)
rect(262.2,263.75,314.2,315)
rect(262,263.87,337.35,340.99)
rect(262,263.87,348.01,355.37)
rect(263,264.21,340.17,341)
rect(263,264.21,348,348.83)
rect(222.55,256.49,324.12,325.37)
rect(222.4,223.09,293.6,324.12)
rect(224.95,225.72,283.17,293.62)
rect(201.12,201.96,283.17,337.8)
rect(201.83,225,282.55,283.34)
rect(234.65,262,370.83,371.72)
rect(262,262.76,355.37,369.98)
rect(234.02,234.76,350,371)
rect(252.03,255.36,348.35,348.72)
for s in w['signs']:
 if s[0]=='曦望居':
  s[5:9]=[263.7,311.98,277.8076,309.4];w['refined'][s[0]]=.337
 if s[0]=='曦望居南側騎樓':
  s[5:9]=[242.66,294,242.65,275.5];w['refined'][s[0]]=.233
 if s[0]=='曦望居中庭':w['refined'][s[0]]=.337
tmp=p.with_suffix('.xiwang.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)

