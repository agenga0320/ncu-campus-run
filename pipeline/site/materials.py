"""Reproducible tileable surface maps, generated in metres. All maps are original procedural materials."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
R=Path(__file__).resolve().parent
TEX=R/'tiles'
TEX.mkdir(exist_ok=True)
spec={}
def generate():
 rng=np.random.default_rng(406)
 N=512
 y,x=(np.indices((N,N))+.5)/N
 def noise(scale):
  v=gaussian_filter(rng.normal(size=x.shape),scale,mode='wrap')
  return v/v.std()
 def rgb(c):
  return np.frombuffer(bytes.fromhex(c),np.uint8).astype(float)
 def save(key,a):
  img=Image.fromarray(np.clip(a,0,255).astype('uint8'))
  img.save(TEX/(key+'.jpg'),quality=89,subsampling=0)
 for key,base,mag in [('lawn','809858',(4,3,4,6)),('meadow','739052',(4,4,5,6)),('asphalt','666667',(3,4,5,11)),('dust','AE634D',(8,4,6,9)),('rubber','F0F1EF',(2,3,4,11)),('granite','D6D1C6',(3,5,9,15)),('bronze','88775E',(8,7,6,8)),('pool','488586',(4,4,4,4)),('stone','B2ADA2',(6,6,7,9)),('marble','F5F2EA',(2,2,1,2)),('steel','DCE3E3',(1,1,1,3))]:
  v=sum(noise(s)*m for s,m in zip([20,6,1.4,.1],mag))
  if key in ['lawn','meadow']:
   v+=rng.normal(0,10,x.shape)
   v+=np.minimum(0,noise(17)+.3)*3
   save(key,rgb(base)+v[:,:,None]*np.array([1.13,.98,.65])+noise(10)[:,:,None]*[2,1,-2]);continue
  if key=='pool':v=gaussian_filter(rng.normal(size=x.shape),(1.5,8),mode='wrap')*120+noise(17)*6
  if key=='marble':v-=np.exp(-((noise(18)+noise(4)*.12)/.077)**2)*9
  if key=='steel':v+=rng.normal(size=(512,1))*3
  if key=='asphalt':v+=np.where(rng.random(x.shape)>.95,21,0)
  save(key,rgb(base)+v[:,:,None])
 for key,n,m,color,style in [
 ('pavers',12,24,'B49984','bond'),('promenade',10,10,'C8BDAA','bands'),('piazza',8,8,'CDBCA6','border'),
 ('redwalk',12,24,'AE7864','bond'),('clay',10,24,'A55E4B','brick'),('side',10,20,'B0A89B','bond'),
 ('wall',5,10,'ABA99E','masonry'),('edge',8,8,'BDB7A9','slabs'),('boards',2,22,'A97D54','wood'),
 ('pale',8,8,'CBC8BC','slabs'),('tiles',16,16,'DCD8D0','border'),('block',6,12,'968E83','masonry')]:
  yy=y*m;ii=yy.astype(int)
  xx=x*n+((ii%2)*.5 if style in ('bond','brick','wood','masonry') else 0);jj=xx.astype(int)
  gap=np.minimum(np.minimum(xx%1,1-xx%1)*N/n,np.minimum(yy%1,1-yy%1)*N/m)
  tint=rng.normal(0,7 if style!='wood' else 11,(m,n))[ii,jj%n]
  color=rgb(color)+tint[:,:,None]*[1.15,1,.87]
  if style in ['bands','border']:
   mask=(ii==0)|(jj==0)
   color[mask]=rgb('97685B' if style=='bands' else 'A68A78')+tint[mask,None]
  if key=='pavers':color[(ii==0)|(ii==2)]*=np.array([.86,.72,.69])
  if key=='redwalk':color[(ii%8==0)]*=np.array([1.12,1.26,1.28])
  detail=5*noise(1.6)+8*noise(.14)+noise(9)*3
  if key=='boards':detail+=gaussian_filter(rng.normal(size=x.shape),(.66,10),mode='wrap')*93
  color+=detail[:,:,None]
  edge=np.clip((1.44-gap)*1.3,0,1)
  mortar=rgb('C2A596' if key=='clay' else '5D493A' if key=='boards' else '756F64')
  color=color*(1-edge[:,:,None]*.69)+mortar*edge[:,:,None]*.69
  color+=((gap>1.37)&(gap<2.1))[:,:,None]*9
  save(key,color)
 for key,count in [('chain',12),('tennisnet',18),('volnet',12),('goalnet',10),('hoopnet',10),('rings',9)]:
  u=x*count;v=y*count
  if key in ['chain','hoopnet']:u,v=u+v,u-v
  dist=np.minimum(abs(u%1-.5),abs(v%1-.5))
  if key=='rings':
   dist=abs(np.hypot(x*count%1-.5,y*count%1-.5)-.426)
   dist=np.minimum(dist,abs(np.hypot((x*count+.5)%1-.5,(y*count+.5)%1-.5)-.198))
  a=np.ones((N,N,4),'uint8')*255
  a[:,:,3]=np.clip(255*((.087 if key in ['chain','hoopnet'] else .065)-dist)*24,0,255)
  Image.fromarray(a).save(TEX/(key+'.png'))
if __name__=='__main__':generate()
