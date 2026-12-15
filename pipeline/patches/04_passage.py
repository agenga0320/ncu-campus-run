# 文學一館與文學二館之間的連通棟（OSM 268845987）一樓是穿堂：步道（y≈123）從底下東西向穿過。
# 俯視不變；把模型離地 3.6 m 以下的頂點壓到 3.6 m（變成架空的連通棟），並拿掉它的碰撞範圍，讓玩家可以從底下走過。
# 用法：python pipeline/patches/04_passage.py（已套用的部分會跳過）
import json,base64,numpy as np
from shapely.geometry import Polygon,box
P='data/walk114.json';w=json.load(open(P,encoding='utf8'))
g=next(g for g in w['groups'] if g['n']=='054 建築 268845987')
import os
if not g.get('passage'):  # 每段都記 passage=1，重跑會跳過已套用的
 v=np.frombuffer(base64.b64decode(g['binary'][0]),np.float32).copy().reshape(-1,3)
 cut=float(v[:,1].min())+3.6;v[:,1]=np.maximum(v[:,1],cut)
 g['binary'][0]=base64.b64encode(v.astype(np.float32).tobytes()).decode();g.pop('sha256',None);g['passage']=1
 B=box(250,113,266,130);n0=len(w['collision'])
 w['collision']=[c for c in w['collision'] if not (Polygon(c['p']).within(B.buffer(1)))]
 assert n0-len(w['collision'])==1,(n0,len(w['collision']))
 json.dump(w,open(P+'.tmp','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));os.replace(P+'.tmp',P);print('passage floor at',round(cut,2))

# 曦望居：西北塊與主樓之間的連通部分，一樓是東西向穿堂（西側 y 341～348 的缺口接到東邊的路）。
# 模型很細（窗框等），不能只壓頂點：把穿堂盒子（x 250.5～263.8、y 340.6～348.4、離地 3.4 m 以下）裡的三角形用六個平面切掉，
# 再補上天花板和南北兩側牆面；碰撞外框挖掉同一塊。
def carve(g,x0,x1,y0,y1,top,wall,ceil):
 v=np.frombuffer(base64.b64decode(g['binary'][0]),np.float32).reshape(-1,3).astype(float)
 big=len(v)*3>=196608;idx=np.frombuffer(base64.b64decode(g['binary'][1]),np.uint32 if big else np.uint16).reshape(-1,3)
 col=np.frombuffer(base64.b64decode(g['binary'][2]),np.uint8)
 # three.js 座標 (x, 高, -y)；平面寫成 a·p <= b 表示在盒子內那一側
 planes=[((1,0,0),x1),((-1,0,0),-x0),((0,0,-1),y1),((0,0,1),-y0),((0,1,0),top)]
 def split(poly,n,b):
  ins,out=[],[]
  for k in range(len(poly)):
   p,q=poly[k],poly[(k+1)%len(poly)];dp,dq=np.dot(n,p)-b,np.dot(n,q)-b
   (ins if dp<=0 else out).append(p)
   if (dp<0<dq) or (dq<0<dp):t=dp/(dp-dq);r=p+(q-p)*t;ins.append(r);out.append(r)
  return ins,out
 V=[];F=[];C=[]
 def emit(poly,c):
  for k in range(1,len(poly)-1):
   for p in (poly[0],poly[k],poly[k+1]):V.append(p)
   F.append(c)
 lo=np.array([x0,-1e9,-y1]);hi=np.array([x1,top,-y0])
 for t,c in zip(idx,col):
  P=v[t]
  if (P.max(0)<lo).any() or (P.min(0)>hi).any():emit(list(P),c);continue
  cur=list(P)
  for n,b in planes:
   ins,out=split(cur,np.array(n,float),b)
   if len(out)>=3:emit(out,c)
   cur=ins
   if len(cur)<3:break
 bot=float(v[:,1].min())
 quad=lambda a,b,c_,d,cc:emit([np.array(a),np.array(b),np.array(c_),np.array(d)],cc)
 quad((x0,top,-y0),(x1,top,-y0),(x1,top,-y1),(x0,top,-y1),ceil)
 for y in (y0,y1):quad((x0,bot,-y),(x1,bot,-y),(x1,top,-y),(x0,top,-y),wall)
 V=np.array(V,np.float32);n=len(V);idx2=np.arange(n,dtype=np.uint32 if n*3>=196608 else np.uint16)
 g['binary'][0]=base64.b64encode(V.tobytes()).decode();g['binary'][1]=base64.b64encode(idx2.tobytes()).decode();g['binary'][2]=base64.b64encode(np.array(F,np.uint8).tobytes()).decode()
 return len(idx),len(F)
w=json.load(open(P,encoding='utf8'))
g=next(g for g in w['groups'] if g['n']=='013 曦望居')
if not g.get('passage'):
 x0,x1,y0,y1=250.5,263.8,340.6,348.4
 v=np.frombuffer(base64.b64decode(g['binary'][0]),np.float32).reshape(-1,3)
 bot=float(v[:,1].min());pal=g['binary'][3];cols=np.frombuffer(base64.b64decode(g['binary'][2]),np.uint8)
 wall=int(np.bincount(cols).argmax())
 print('曦望居 tris',carve(g,x0,x1,y0,y1,bot+3.4,wall,wall),'floor->ceiling',round(bot,2),round(bot+3.4,2))
 g.pop('sha256',None);g['passage']=1
 c=next(c for c in w['collision'] if Polygon(c['p']).buffer(0).contains(Polygon([(253,342),(262,342),(262,347),(253,347)])))
 rest=Polygon(c['p']).buffer(0).difference(box(x0-1,y0,x1+1,y1))
 assert rest.geom_type=='MultiPolygon',rest.geom_type
 w['collision'].remove(c);w['collision']+=[{'p':[list(map(float,q)) for q in r.exterior.coords],'holes':[]} for r in rest.geoms]
 json.dump(w,open(P+'.tmp','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));os.replace(P+'.tmp',P);print('曦望居 passage done')
