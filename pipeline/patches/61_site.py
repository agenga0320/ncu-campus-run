"""Outdoor court hardware and landmarks. Regenerate data/grounds.glb using pipeline/site/build.py."""
from pathlib import Path
import os,json
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
if 'courtFixtures' in w:raise SystemExit()
base=Path(__file__).resolve().parents[1]/'site'
posts=json.loads((base/'posts.json').read_bytes())
w['posts'].extend(posts)
w['courtFixtures']=posts
def rect(x,y,X,Y):
 w['collision'].append(dict(p=[[x,y],[X,y],[X,Y],[x,Y],[x,y]],holes=[]))
# Net ribbons and back fences retain walkable openings.
for i in range(7):
 x=-269.25+i*16.05;y=158.62-.12*i
 rect(x-6.4,y-.16,x+6.4,y+.16)
for x,y in [(-310.59,162.07),(-136.08,-43.85),(-119.69,-43.85)]:rect(x-5.17,y-.15,x+5.17,y+.15)
rect(-278.7,178.83,-165.35,179.23)
rect(-278.7,137.43,-217,137.81)
for x in [-278.7,-165.35]:
 for y,Y in [(137.7,155.25),(158.02,179.05)]:rect(x-.2,y,x+.2,Y)
for x in [-65.5,-60.6]:rect(x-.16,130,x+.16,136.1)
rect(-65.5,135.94,-60.6,136.26)
for name,x,y,tx,ty,pitch in [
 ('網球場',-234,150,-240,159,.024),('室外籃球場',-145,165,-144.85,188,.076),
 ('室外排球場',-136,-51,-136,-43.8,.022),('田徑場',-164.9,-1,-165,96,-.136),('足球場',-207,-1,-207,-14,.055),
 ('棒壘球場',-54,113,-62,100,-.062),('溜冰場',-104,160,-104,182,-.085)]:
 if any(s[0]==name for s in w['signs']):continue
 w['signs'].append([name,tx,ty,0,5,tx,ty,x,y,0])
 w['originalNames'].append(name);w['refined'][name]=pitch
tmp=p.with_suffix('.site.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,p)
