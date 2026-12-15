# Terrain from AWS open elevation tiles (terrarium z15, ~4 m/px); smoothed and resampled to a local grid.
import math,urllib.request,io,json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates,grey_opening
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
d=json.load(open('pipeline/geometry.json',encoding='utf8'))
lon0,lat0=d['origin'];kx=111320*math.cos(math.radians(lat0));ky=110574
z=15;n=2**z
tx=lambda lon:(lon+180)/360*n
ty=lambda lat:(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
X0,X1=int(tx(121.180)),int(tx(121.204));Y0,Y1=int(ty(24.978)),int(ty(24.958))
mos=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256))
for x in range(X0,X1+1):
 for y in range(Y0,Y1+1):
  b=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=30).read()
  a=np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(float)
  mos[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
mos=gaussian_filter(grey_opening(mos,size=(15,15)),16)  # opening strips buildings/canopy (~60 m) from the surface model; keep only the broad slope
land=unary_union([Polygon(p) for p in d['boundary']]);bx0,by0,bx1,by1=land.bounds
step=8;gx0,gy0=math.floor(bx0/step)*step-16,math.floor(by0/step)*step-16
nx,ny=int((bx1-gx0)/step)+3,int((by1-gy0)/step)+3
xs=gx0+np.arange(nx)*step;ys=gy0+np.arange(ny)*step
XX,YY=np.meshgrid(xs,ys)
lon=lon0+XX/kx;lat=lat0+YY/ky
px=(tx(lon)-X0)*256-.5;py=(np.vectorize(ty)(lat)-Y0)*256-.5
H=map_coordinates(mos,[py,px],order=1)
inside=np.vectorize(lambda x,y:land.contains(Point(x,y)))(XX,YY)
H=H-H[inside].min()
# Ponds sit in a level basin; the surface model is unreliable over water and shore canopy, so flatten ~30 m around each pond
import shapely
pts=shapely.points(XX.ravel(),YY.ravel())
# Buildings stand on graded pads; the smoothed DEM smears slopes under them, so level a pad per footprint (fade over 15 m)
# neighbours closer than 12 m share one pad, otherwise their pads pull each other's edges into slopes
from shapely.ops import unary_union
# the indoor pool is a surface in geometry.json but walkgeo turns it into a building, so it needs a pad too
d['buildings']+= [{'points':s['points']} for s in d['surfaces'] if s.get('id')==268851917]
clusters=list(getattr(unary_union([Polygon(b['points']).buffer(6) for b in d['buildings']]),'geoms',[]))
for cl in clusters:
 bp=unary_union([Polygon(b['points']) for b in d['buildings'] if Polygon(b['points']).intersects(cl)]);m=shapely.contains(bp.buffer(8),pts)
 dist=shapely.distance(pts,bp)
 if not m.any():m=dist<=dist.min()+1e-6
 level=float(np.median(H.ravel()[m]))
 k=np.clip(1-(dist-4)/15,0,1).reshape(H.shape)
 H=H*(1-k)+level*k
# 男13舍 (user): 8 floors built into the slope, entering from the uphill north side (main door) puts you on 5F.
# The main door (north face, service road from the hilltop) stays at pad level; ground steps down 4 floors toward the south.
b13=Polygon(next(b['points'] for b in d['buildings'] if b.get('id')==264560214))
dist=shapely.distance(pts,b13).reshape(H.shape);T=float(np.median(H[dist<2]))
s=np.clip((-135-YY)/45,0,1);k=np.clip(1-(dist-6)/18,0,1)
H=H*(1-k)+(T-4*3.72*s)*k
for s in d['surfaces']:
 if s['tags'].get('natural')!='water':continue
 m=shapely.contains(Polygon(s['points']).buffer(6),pts)
 if not m.any():continue
 level=float(np.median(H.ravel()[m]))
 k=np.clip(1-(shapely.distance(pts,Polygon(s['points']))-6)/30,0,1).reshape(H.shape)
 H=H*(1-k)+level*k
print('relief in campus %.1f m, grid %dx%d'%(H[inside].max(),nx,ny))
Path('pipeline/dem.json').write_text(json.dumps({'x0':gx0,'y0':gy0,'step':step,'nx':nx,'ny':ny,'h':[round(float(v),2) for v in H.ravel()]}),encoding='utf8')
