# 路跑路線產生器：依「全校師生校園路跑路線圖」的轉角，沿 OSM 車道最短路貼齊道路；操場段走跑道中線；正門外繞圓環一圈（逆時針）。結果寫進 game/route.js 的 ROUTE。
# 用法：python pipeline/patches/02_runroute.py
import json,heapq,sys
from math import hypot
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
R=json.load(open('pipeline/geometry.json',encoding='utf8'))['roads']
P=[r['points'] for r in R if r['kind'] not in('footway','path','steps','pedestrian','track','service')]
key=lambda p:(round(p[0],2),round(p[1],2))
G={};segs=[]
def add(a,b):
 w=hypot(a[0]-b[0],a[1]-b[1]);G.setdefault(a,{})[b]=w;G.setdefault(b,{})[a]=w
def dense(p):
 out=[p[0]]
 for (x,y),(u,v) in zip(p,p[1:]):
  n=max(1,int(hypot(u-x,v-y)/2));out+=[(x+(u-x)*k/n,y+(v-y)*k/n) for k in range(1,n+1)]
 return out
for p in P:
 q=[key(t) for t in dense(p)]
 for i in range(1,len(q)):add(q[i-1],q[i]);segs.append((q[i-1],q[i]))
# join dead ends that stop within 3 m of another road (OSM ways that touch without a shared node)
for n in [n for n in G if len(G[n])==1]:
 for a,b in segs:
  if n in(a,b):continue
  L=LineString([a,b]);t=L.project(Point(n));q=L.interpolate(t)
  if q.distance(Point(n))<3:q=(round(q.x,2),round(q.y,2));add(n,q);add(q,a);add(q,b);break
# biggest connected part only
seen=set();comps=[]
for s in G:
 if s in seen:continue
 st=[s];c=set([s])
 while st:
  u=st.pop()
  for v in G[u]:
   if v not in c:c.add(v);st.append(v)
 seen|=c;comps.append(c)
main=max(comps,key=len)
segs=[(a,b) for a,b in segs if a in main]
import numpy as np
MN=list(main);MA=np.array(MN)
def snap(q):
 i=int(np.argmin(((MA-q)**2).sum(1)));return MN[i],float(np.sqrt(((MA[i]-q)**2).sum()))
def sp(a,b):
 dist={a:0};prev={};h=[(0,a)]
 while h:
  dd,u=heapq.heappop(h)
  if u==b:break
  if dd>dist[u]:continue
  for v,w in G[u].items():
   if dd+w<dist.get(v,1e18):dist[v]=dd+w;prev[v]=u;heapq.heappush(h,(dd+w,v))
 out=[b]
 while out[-1]!=a:out.append(prev[out[-1]])
 return out[::-1],dist[b]
# 使用者修正：x≈-90 直接往南接到最南那條路（不在 y=-116 繞）
OUT=[(-239,-47),(-208,-53),(-89,-55),(-90,-133),(351,-133),(344,198),(-278,205),(-409,115),(-402,-62),(-246,-64)]
L=LineString(OUT);samples=[L.interpolate(t) for t in range(0,int(L.length)+1,15)]+[Point(OUT[-1])]
snaps=[snap((p.x,p.y)) for p in samples]
path=[snaps[0][0]]
for (a,_),(b,_) in zip(snaps,snaps[1:]):
 path+=sp(a,b)[0][1:]
pp=[];at={}
for q in path:
 if q in at:del pp[at[q]+1:];at={k:i for i,k in enumerate(pp)}
 else:at[q]=len(pp);pp.append(q)
# 正門外圓環：從正門路南側車道（y≈28）往東進圓環，逆時針繞一圈（先往南），從正門路北側車道（y≈35）回東側車道往北（使用者修正）
import re,xml.etree.ElementTree as ET
from shapely.geometry import Polygon,LinearRing
t=ET.parse('pipeline/osm_map.xml').getroot();ND={n.get('id'):((float(n.get('lon'))-121.192)*100940,(float(n.get('lat'))-24.968)*110574) for n in t.iter('node')}
ring=[ND[r.get('ref')] for w_ in t.iter('way') if w_.get('id')=='23241807' for r in w_.iter('nd')][:-1]
assert LinearRing(ring).is_ccw
k=min(range(len(ring)),key=lambda i:hypot(ring[i][0]-386,ring[i][1]-25));ring=ring[k:]+ring[:k]   # 從進口往南、逆時針
k2=min(range(len(ring)),key=lambda i:hypot(ring[i][0]-386,ring[i][1]-35))
loop=[(386,28)]+ring[:k2+1]
ia=next(i for i in range(1,len(pp)) if pp[i][0]>330 and pp[i-1][1]<28<=pp[i][1])
ib=next(i for i in range(ia,len(pp)) if pp[i][1]>=35)
pp=pp[:ia]+[(pp[ia][0],28)]+loop+[(348,35)]+pp[ib:]
# 操場段：跑道面（5483a4）內緣外推 5.5 m 當中線，起點在東側直道，逆時針（東側往北）
w=json.load(open('data/walk114.json',encoding='utf8'))
g=next(g for g in w['groups'] if g['n'].startswith('01 '))
U=unary_union([Polygon([q[:2] for q in f[1:]]).buffer(.01) for f in g['f'] if f[0]=='5483a4'])
tr=list(Polygon(U.interiors[0]).buffer(5.5,resolution=8).exterior.coords)[:-1]
if not LinearRing(tr).is_ccw:tr=tr[::-1]
iS=min(range(len(tr)),key=lambda i:hypot(tr[i][0]+164.5,tr[i][1]-39));tr=tr[iS:]+tr[:iS]
iK=min(range(len(tr)),key=lambda i:hypot(tr[i][0]+243,tr[i][1]+50))
PPF=list(pp)
outer=list(LineString(pp).simplify(.8).coords)
# 整場只走一次（不是封閉圈）：起點出操場 → 校園外圈兩次（第一圈跑完不用進操場）→ 回操場到終點
route=[[round(x,1),round(y,1)] for x,y in tr[:iK+1]+outer+outer+tr[iK:]]
LAP2=round(LineString(tr[:iK+1]+outer).length,1)  # 第二圈開始的距離
Lr=LineString(route+[route[0]]);print('route pts',len(route),'len',round(Lr.length))
for n_,q in [('gate(ring bottom)',(417,-52)),('pool',(-247,205))]:print(n_,round(Lr.distance(Point(q)),1))
h=open('game/route.js',encoding='utf-8-sig').read()
h=re.sub(r"const ROUTE=\[\[.*?\]\],RP",lambda m:"const ROUTE="+json.dumps(route,separators=(',',':'))+",RP",h,count=1,flags=re.S)
h=re.sub(r"const LAP2=[\d.]+;",f"const LAP2={LAP2};",h) if 'const LAP2=' in h else h.replace("const SHORTCUTS=",f"const LAP2={LAP2};\nconst SHORTCUTS=",1)
open('game/route.js','w',encoding='utf8').write(h)
# 抄捷徑 NPC 的路線（仍經過圓環南端與游泳池兩個集章點；捷徑段直線穿過草地，不穿建築與水面）：
#  B 過了游泳池後，從北邊路西端（西北斜路起點）直線切到操場西南角的路，跳過斜路與西側路
#  C 起跑後不繞操場，從起點直線往南穿過操場草地接到南邊的路
pp=[tuple(q) for q in PPF]
near=lambda q:min(range(len(pp)),key=lambda i:hypot(pp[i][0]-q[0],pp[i][1]-q[1]))
mk=lambda head,o,tail:[[round(x,1),round(y,1)] for x,y in head+list(LineString(o).simplify(.8).coords)+tail]
ob=pp[:near((-284,205))+1]+[pp[-1]]
SC=[mk(tr[:iK+1],ob+ob,tr[iK:]),mk(tr[:1],pp[near((-148,-66)):]+pp,tr[iK:])]
for r_ in SC:
 Ls=LineString(r_+[r_[0]]);print('shortcut len',round(Ls.length),'gate',round(Ls.distance(Point(417,-52)),1),'pool',round(Ls.distance(Point(-247,205)),1))
h=open('game/route.js',encoding='utf-8-sig').read();js="const SHORTCUTS="+json.dumps(SC,separators=(',',':'))+";"
h=re.sub(r"const SHORTCUTS=\[.*?\]\]\];",lambda m:js,h,count=1,flags=re.S) if 'const SHORTCUTS=' in h else h.replace(",RP=[];",",RP=[];\n"+js,1)
open('game/route.js','w',encoding='utf8').write(h)
pp=route
# 檢查用黑白全圖：白色道路、黃色路線與方向、紅點為起終點與集章點
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif']=['Microsoft JhengHei']
fig,ax=plt.subplots(figsize=(22,11),facecolor='black');ax.set_facecolor('black')
for q in w['paths']:x,y=zip(*q);ax.plot(x,y,'-',color='white',lw=3,solid_capstyle='round')
for r_,c_ in zip(SC,['#ff8fab','#66d9e8']):x,y=zip(*(r_+[r_[0]]));ax.plot(x,y,'--',color=c_,lw=2)  # 抄捷徑 NPC
x,y=zip(*(route+[route[0]]));ax.plot(x,y,'-',color='#ffd400',lw=2.5)
dd=0
for (a,b),(c,e) in zip(route,route[1:]+[route[0]]):
 L_=hypot(c-a,e-b);dd+=L_
 if dd>110 and L_>3:ax.annotate('',xy=(c,e),xytext=(a+(c-a)*.2,b+(e-b)*.2),arrowprops=dict(arrowstyle='-|>',color='#ffd400',lw=2,mutation_scale=22));dd=0
for q,t_ in [(route[0],'起終點'),((417,-52),'圓環 印章 1、3'),((-247,205),'游泳池 印章 2')]:
 ax.plot(*q,'o',ms=12,color='#ff4d3d',mec='white',mew=2);ax.annotate(t_,q,xytext=(10,10),textcoords='offset points',color='white',fontsize=14,fontweight='bold')
ax.set_aspect('equal');ax.axis('off');ax.set_xlim(-480,480);ax.set_ylim(-300,300);ax.text(-470,280,'北 ↑',color='white',fontsize=14)
plt.savefig('scratch/NCU-route-map.png',dpi=90,bbox_inches='tight',facecolor='black')
