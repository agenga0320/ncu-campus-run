# Existing site survey: brick portals, dorm enclosures, perimeter masonry and gates.
section='walls'
for key in ['05','06','10','11','12','14','43']:
 g=G[key]
 for col,x,y,z,l,b,h,a in g['b']:
  c=col.lower()
  if key in ['10','11'] and c=='8a9093':
   dx=l*cos(a)/2;dy=l*sin(a)/2
   for sign in [-1,1]:
    xx=x+sign*dx;yy=y+sign*dy
    if sign<0:t=(xx,yy)
    else:panel('chain',*t,xx,yy,3.02 if key=='10' else .05,5 if key=='10' else h+.07,'4C695B')
   continue
  if c in ('a24f3e','915548','9a5140','7b483a'):
   cube('clay',x,y,z,l,b,h,'E8D0CA'if c=='7b483a' else W,a)
  elif key=='12' or (key in ('06','14','43','05')and h>.5 and max(l,b)>.48 and c not in ['4a4d4f','5f7f8c']):
   cube('wall' if key=='12' else 'granite' if key=='43' else 'stone',x,y,z,l,b,h,'CDC8BC' if key=='43' else W,a)
   if key=='14' and h>1.12 and l>1.25:
    cube('block',x,y,z-h/2+.127,l,b+.059,.337,'B2B1A7',a)
    cube(solid,x,y,z+h/2-.119,l,b+.052,.047,'818379',a)
   if key=='12':
    cube('block',x,y,z-h/2+.07,l,b+.04,.34,'CAC8BF',a)
   if key=='06' and c=='a7a6a0':
    for u in [-.155,0,.155]:cube('steel',x+u*cos(a),y+u*sin(a),z+.89,.026,.026,.43,'556163',a)
  elif key=='10' and c=='2f6b4f':
   cube('rubber',x,y,z,l,b,h,'306C54',a)
   cube('plain',x,y,z+1.51,l,.29,.09,'828C7E',a)
  else:cube(solid,x,y,z,l,b,h,col,a)
 for c,*p in g['f']:
  if key!='11':face('clay' if c in ('7B483A','915548') else 'stone',p,'EBDAD2' if c=='7B483A' else W)
 for c,x,y,z,a,b,h in g['s']:ball(solid,x,y,z,a,b,h,c,8)
# Public art materials follow the NCU history museum descriptions. Keep the field-survey coordinates.
for g in w['groups']:
 if not g['n'].startswith('44 '):continue
 name=g['n'][3:];section='art-'+name
 X,Y=g['center'];z=H(X,Y)
 for col,*p in g['f']:
  key='steel';c=W
  if name=='大象五形':continue
  if name=='太極拱門':
   key='stone' if col=='958777' else 'bronze';c=W if col not in ('50463D','54493A') else 'C1B3A3'
  elif name=='坐聽．松風':key='bronze';c='DFB7A2'
  elif name=='為什麼':
   if col in ('BEAE98','B9A994'):key='tiles'
   elif col in ('B6B1A6','D5D1C6','62696E'):key='granite';c='82827F'if col=='62696E' else 'DED9D2'
  elif name.startswith('Cycle'):
   if col in ['B7A191','B39C89']:key='pavers'
   elif col=='71934D':key='lawn'
   elif col=='999686':key='stone'
  elif col=='867F72':key='granite';c='939186'
  elif name=='蘊．行' and len(p)==4 and min(a[2]for a in p)>z+3.66:
   # Original ring retained; vary the brushed finish around the curve.
   c='CAD6DE' if col in ('87979F','75878C')else W
  face(key,p,c,ref=z if name in ['太極拱門','蘊．行','DNA交響曲'] else None)
 for col,x,y,Z,l,b,h,a in g['b']:
  if name=='坐聽．松風' and x<0:continue
  cube('bronze' if name=='坐聽．松風' else 'granite',x,y,Z,l,b,h,'ACA193',a)
 for col,x,y,Z,a,b,h in g['s']:
  if name=='坐雲飛想' and col!='F3F0E9':continue
  ball('marble',x,y,Z,a,b,h,W,16,H(x,y))
 if name=='坐聽．松風':
  # Folded, tapered steel seat, 377 x 66 x 48 cm
  X=-73.6;Y=-190;z=H(X,Y)
  sections=[(-1.885,-.04,.15),(-1.71,.398,.148),(-.52,.48,.293),(1.36,.48,.33),(1.82,.473,.316),(1.885,-.06,.293)]
  prev=None
  for i,(u,h,r)in enumerate(sections):
   p=[(X+u,Y+a*r,z+h+b)for a,b in [(-1,0),(1,0),(1,-.071),(-1,-.071)]]
   if prev:
    for j in range(4):face('bronze',[prev[j-1],prev[j],p[j],p[j-1]],'E9BA9F',ref=z)
   prev=p
 if name=='坐雲飛想' and not w.get('guestCloud'):
  # Pinecone scales on stone landing. The main wall relief belongs to the building mesh.
  for i in range(114):
   a=i*2.4;t=2*i/113-1;r=.316*math.sqrt(1-t*t)
   ball('steel',306.49+r*cos(a),298.48+r*sin(a),20.998+.638*t,.076,.078,.096,'CCB499',8,19.02)
 if name=='蘊．行':
  for r0,h,col in [(.54,.17,'7E7B70'),(.36,.22,'9F9B90'),(.23,.39,'B6B0A5')]:
   tube('granite',(X,Y,z-.042),(X,Y,z+h),r0,col,24,z)
 if name=='DNA交響曲':
  cube('steel',X,Y-.764,z+.31,.564,.065,.186,'EAD298',0,z)
  for j in range(25):
   a=pi*3.1*j/24
   for d in [-1,1]:ball('steel',X+d*.678*cos(a),Y+d*.678*sin(a),z+.54+3.6*j/24,.098,.098,.096,W,8,z)
 if name=='大象五形':
  # Five skins of welded circular washers. Arc-length UVs keep openings through both sides.
  for i,(x,y,l,h) in enumerate([(334,129,1.65,1.72),(339,128,2,1.02),(330,129,1.82,1),(337,132,1.58,.8),(332,132,1.31,.68)]):
   path=[];radii=[];z=H(x,y)
   for t in np.linspace(0,1,39):
    if i==0:u=.45-.95*math.sin(t*1.99);v=.12+1.56*t**1.42;r=.042+.446*(1-t)**1.8
    elif i in [1,2]:u=l*.413*math.cos(pi*t);v=.72*h*math.sin(pi*t);r=.286+.135*math.cos(pi*t)
    else:u=(t-.5)*l*.869;v=.088+.39*math.sin(t*pi);r=.04+(h-.51)*math.sin(t*pi)**.48
    path.append(np.array([x+u,y+.118*math.sin(t*pi),z+v]));radii.append(r)
   length=0
   for j,p in enumerate(path):
    d=path[min(j+1,len(path)-1)]-path[max(0,j-1)]
    U=np.cross(d,[0,1,0]);U/=np.linalg.norm(U);V=np.cross(d,U);V/=np.linalg.norm(V)
    ring=[p+radii[j]*(U*cos(a*pi/12)+V*sin(a*pi/12))for a in range(24)]
    if j:
     dl=np.linalg.norm(p-path[j-1])
     for a in range(24):
      f=[old[a-1],old[a],ring[a],ring[a-1]]
      face('rings',f,'E6E2D9',ref=z)
      uv=[(a/7,length/.42),((a+1)/7,length/.42),((a+1)/7,(length+dl)/.42),(a/7,(length+dl)/.42)]
      block=mesh[(section,'rings')]
      for t0,k0 in enumerate([0,1,2,0,2,3]):
       v=block[-6+t0];block[-6+t0]=(*v[:4],*uv[k0],*v[6:])
     length+=dl
    old=ring
print('site fixtures',sum(map(len,mesh.values()))//3,'triangles',flush=True)

