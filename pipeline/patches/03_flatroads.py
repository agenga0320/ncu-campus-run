# 道路橫向放平：DEM（8 m 格網）只有路面沿線的高度可以上下坡，路寬方向不可左高右低。
# 做法：每條道路中心線每 2 m 取樣、沿路做 ±15 m 移動平均當作路面高度；離中心線 10 m 內的 DEM 格點（格距 8 m，要涵蓋路面兩側的格點）改成最近中心線的高度，
# 10～18 m 之間線性過渡回原地形。再把 walk114.json 裡所有幾何依新舊地形差重新貼地：
#  地面、道路等面片逐頂點位移；方塊、球（樹、路燈、圍牆…）依各自位置位移；建築（含原模型 binary）整棟依外框最高點的差值平移，不變形。
# 用法：python pipeline/patches/03_flatroads.py   （只能套一次；dem 裡記 flat=1 防重複）
import json,base64,numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString,Polygon
P='data/walk114.json';w=json.load(open(P,encoding='utf8'));D=w['dem']
assert not D.get('flat'),'already applied'
DX,DY,DS,NX,NY=D['x0'],D['y0'],D['step'],D['nx'],D['ny'];OLD=np.array(D['h'],float)
def mkH(A):
 def H(x,y):
  fx=(x-DX)/DS;fy=(y-DY)/DS;i=min(max(int(fx),0),NX-2);j=min(max(int(fy),0),NY-2);fx-=i;fy-=j
  h=lambda a,b:A[(j+b)*NX+i+a]
  if fx+fy<=1:return h(0,0)+(h(1,0)-h(0,0))*fx+(h(0,1)-h(0,0))*fy
  return h(1,1)+(h(0,1)-h(1,1))*(1-fx)+(h(1,0)-h(1,1))*(1-fy)
 return H
Ho=mkH(OLD)
pts,hs=[],[]
for p in w['paths']:
 L=LineString(p)
 if L.length<1:continue
 n=max(2,int(L.length//2)+1);S=[L.interpolate(k*L.length/(n-1)) for k in range(n)];h=np.array([Ho(q.x,q.y) for q in S])
 k=7;hp=np.pad(h,k,mode='edge');sm=np.convolve(hp,np.ones(2*k+1)/(2*k+1),'valid')
 pts+= [(q.x,q.y) for q in S];hs+=list(sm)
T=cKDTree(pts);hs=np.array(hs)
# 相距很近的平行道路（例如正門外、東側路旁的側道）高度也要一致，否則兩路之間又會一邊高一邊低：再做一次 12 m 半徑的平面平均
hs=np.array([hs[n].mean() for n in T.query_ball_point(pts,12)])
gx,gy=np.meshgrid(DX+np.arange(NX)*DS,DY+np.arange(NY)*DS);G=np.c_[gx.ravel(),gy.ravel()]
d,i=T.query(G);wgt=np.clip((18-d)/8,0,1)
NEW=wgt*hs[i]+(1-wgt)*OLD
Hn=mkH(NEW);dz=lambda x,y:Hn(x,y)-Ho(x,y)
# 檢查：路寬方向 ±4 m 高差
def cross(H):
 out=[]
 for p in w['paths']:
  L=LineString(p)
  for k in range(int(L.length//4)):
   a=L.interpolate(k*4);b=L.interpolate(k*4+1);ux,uy=b.x-a.x,b.y-a.y;m=(ux*ux+uy*uy)**.5 or 1;ux/=m;uy/=m
   out.append(abs(H(a.x+uy*4,a.y-ux*4)-H(a.x-uy*4,a.y+ux*4)))
 return np.array(out)
c0,c1=cross(Ho),cross(Hn);print('cross-slope >0.5m before',int((c0>.5).sum()),'after',int((c1>.5).sum()),' max',round(c0.max(),2),'->',round(c1.max(),2))
for g in w['groups']:
 if g.get('id'):
  ring=Polygon(g['p']).exterior;S=[ring.interpolate(t) for t in np.linspace(0,ring.length,max(4,int(ring.length//3)))]
  c=max(Hn(q.x,q.y) for q in S)-max(Ho(q.x,q.y) for q in S)
  for f in g['f']:
   for v in f[1:]:v[2]=round(v[2]+c,4)
  for arr in (g['b'],g['s']):
   for b in arr:b[3]=round(b[3]+c,4)
  g['z0']=round(g['z0']+c,4)
  if g.get('binary'):
   v=np.frombuffer(base64.b64decode(g['binary'][0]),np.float32).copy();v[1::3]+=c;g['binary'][0]=base64.b64encode(v.tobytes()).decode()
   g.pop('sha256',None)
 else:
  for f in g['f']:
   for v in f[1:]:v[2]=round(v[2]+dz(v[0],v[1]),4)
  for arr in (g['b'],g['s']):
   for b in arr:b[3]=round(b[3]+dz(b[1],b[2]),4)
  if g.get('binary'):  # 沒有 id 的原模型（增建翼等）：整個依中心點差值平移；binary 座標是 three.js 的 (x, 高, -y)
   v=np.frombuffer(base64.b64decode(g['binary'][0]),np.float32).copy();c=dz(float(v[0::3].mean()),float(-v[2::3].mean()));v[1::3]+=c;g['binary'][0]=base64.b64encode(v.tobytes()).decode();g.pop('sha256',None)
D['h']=[round(x,2) for x in NEW];D['flat']=1
json.dump(w,open(P,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print('written')
