# PHOTO2 2024 orthophoto: north up. Court dimensions are in metres.
section='courts'
plan=runpy.run_path('pipeline/patches/31_court_lines_v2.py')
def surface(p,c,z=.05):fill(p,'rubber',c,z)
def panel(k,x,y,X,Y,h,Ht,c=W,z=0):
 a=H(x,y);b=H(X,Y)
 face(k,[(x,y,a+h),(X,Y,b+h),(X,Y,b+Ht),(x,y,a+Ht)],c,((X-x)/hypot(X-x,Y-y),(Y-y)/hypot(X-x,Y-y)))
def post(x,y,h,r=.053,c='405659',block=False):
 base=H(x,y)
 tube('steel',(x,y,base-.085),(x,y,base+h),r,c,8,base)
 if block:posts.append([x,y,r+.04])
def fencing(a,b,height,space=3.5,base=.07):
 x,y=a;X,Y=b;n=math.ceil(hypot(X-x,Y-y)/space)
 for j in range(n+1):
  u=x+(X-x)*j/n;v=y+(Y-y)*j/n
  post(u,v,height+.072,.043,'416555')
  if j:
   panel('chain',s,t,u,v,base,height,'405E54')
   for z in [height,base]:
    tube('steel',(s,t,H(s,t)+z),(u,v,H(u,v)+z),.034,'426553',6)
  s,t=u,v
def game(kind,x,y):
 paint=plan[kind]()
 for col,geom in paint.items():
  p=translate(rotate(geom,90,origin=(0,0)),x,y)
  if col=='faf9ef':fill(p,solid,'F8F6EC',.073)
  else:surface(p,{'basketball':'D24F46','tennis':'47779A','volleyball':'476CB6'}[kind],.062)
 if kind=='basketball':
  surface(box(x-7.55,y-14.05,x+7.55,y+14.05),'456AB2',.057)
  surface(Point(x,y).buffer(1.77),'CF554A',.061)
  for d in [-1,1]:
   z=H(x,y+15.34*d)+.05
   a=y+d*15.34;b=y+d*12.82
   cube('steel',x,a,z+1.38,.24,.27,2.88,'467568')
   cube('rubber',x,a,z+.85,.37,.39,1.8,'2C645B')
   posts.append([x,a,.22])
   for off in [-.238,.238]:
    tube('steel',(x,a,z+2.42),(x+off,b,z+3.26),.066,'769789')
    tube('steel',(x,a,z+2.84),(x+off,b,z+3.69),.053,'D2DBD3')
   cube(solid,x,b,z+3.48,1.8,.083,1.055,'E7E9E4')
   for f in [-1,1]:
    cube(solid,x+f*.295,b-d*.045,z+3.3,.035,.018,.46,'BE4930')
    cube(solid,x,b-d*.045,z+3.3+f*.218,.62,.018,.035,'BE4930')
   cube('steel',x,b-d*.1,z+3.05,.135,.21,.051,'C14929')
   r=.23;cy=b-d*.387
   for i in range(20):
    aa=i*pi/10;bb=aa+pi/10
    p=[x+r*cos(aa),cy+r*sin(aa),z+3.05];q1=[x+r*cos(bb),cy+r*sin(bb),z+3.05]
    tube('rubber',p,q1,.017,'E14922',6,z-.05)
    face('hoopnet',[p,q1,[x+.146*cos(bb),cy+.146*sin(bb),z+2.64],[x+.146*cos(aa),cy+.146*sin(aa),z+2.64]],W,axis=(-sin(aa),cos(aa)))
 else:
  t=kind=='tennis';half=6.4 if t else 5.17;height=1.12 if t else 2.41
  for d in [-1,1]:
   post(x+d*half,y,height+.12,.059,'255E49' if t else 'DADEDB',True)
   if not t:
    cube('rubber',x+d*half,y,H(x+d*half,y)+.79,.214,.21,1.55,'185D83')
  for i in range(12):
   u=x+half*(i-6)/6;v=u+half/6
   h=height-(1-abs(i-6)/6)*(.15 if t else .043);j=height-(1-abs(i-5)/6)*(.15 if t else .043)
   a=H(u,y);b=H(v,y)
   face('tennisnet' if t else 'volnet',[(u,y,a+(.1 if t else h-.94)),(v,y,b+(.1 if t else j-.94)),(v,y,b+j),(u,y,a+h)],'24383B')
   face(solid,[(u,y,a+h-.051),(v,y,b+j-.051),(v,y,b+j+.016),(u,y,a+h+.016)],'F2F3E8')
   if not t:face(solid,[(u,y,a+h-.95),(v,y,b+j-.95),(v,y,b+j-.925),(u,y,a+h-.925)],W)
  if t:cube(solid,x,y,H(x,y)+.53,.05,.071,.946,W)
for s in q['surfaces']:
 t=s['tags'].get('sport')
 if t in ['basketball','volleyball','tennis','skating']:
  poly=Polygon(s['points']).buffer(0);surface(poly,{'basketball':'51936E','tennis':'A3AB77','volleyball':'59936E','skating':'B4AC9D'}[t],.048)
  if t=='skating':
   x,y=poly.centroid.coords[0]
   for _,g in plan['layout'](poly,plan['skating']):fill(g,solid,'FBF6EB',.066)
tennis=[(-269.25+i*16.05,158.62-.12*i)for i in range(7)]
basket=[(-289.92,174.47),(-289.92,140.04),(-281.09,96.34),(-281.09,63.03),(-144.85,175.33),(-124.79,175.33)]
volley=[(-310.59,162.07),(-136.08,-43.85),(-119.69,-43.85)]
for kind,arr in [('tennis',tennis),('basketball',basket),('volleyball',volley)]:
 for x,y in arr:game(kind,x,y)
# Tennis enclosure with openings at each end. Existing southern retaining wall remains.
for a,b in [((-278.7,179.03),(-165.35,179.03)),((-278.7,137.62),(-217.02,137.62))]:
 fencing(a,b,3.45)
for x in [-278.7,-165.35]:
 for y,Y in [(137.7,155.25),(158.02,179.05)]:fencing((x,y),(x,Y),3.45)
for x in [-277.68,-245.23,-213.11,-181.06,-165.9]:
 for y in [144.35,173.42]:
  post(x,y,7.5,.082,'626969',True)
  z=H(x,y)
  cube('steel',x,y,z+7.48,1.185,.115,.117,'737B77')
  for d in [-.31,.31]:
   cube('steel',x+d,y,z+7.69,.47,.238,.44,'576560')
   cube(solid,x+d,y+(.13 if y<160 else -.13),z+7.68,.423,.044,.37,'F4EDD4')
# Blue oval, eight lanes, blue D-zones, 105 m x 68 m football grass, start/finish.
section='athletics'
S0=next(s for s in q['surfaces']if s['tags'].get('sport')=='athletics')
outline=Polygon(S0['points']).buffer(0)
cx,cy=outline.centroid.coords[0]
grass=box(cx-34.7,cy-54.2,cx+34.7,cy+54.2)
surface(outline-grass,'456298',.05)
fill(grass,'meadow','E1E8D2',.049)
for i in range(9):
 path=outline.buffer(-i*1.22)
 fill((path-path.buffer(-.065))-grass,solid,'E0E1D9',.063)
for x,d in [(cx-47.1,1),(cx+47.1,-1)]:
 for i in range(8):
  a=x+d*(i*1.22+.12);b=x+d*(i*1.22+1.07)
  for v in [cy-40,cy+40]:
   fill(box(min(a,b),v,max(a,b),v+.124)&outline,solid,'F4F2E8',.068)
   fill(box(min(a,b),v+.44,min(a,b)+.24,v+.56)&outline,solid,'E3CC54',.068)
for _,g in plan['soccer']().items():fill(translate(rotate(g,90,origin=(0,0)),cx,cy),solid,'DFE0C8',.066)
for d in [-1,1]:
 y=cy+d*52.5;Y=y+d*1.82
 for x in [cx-3.66,cx+3.66]:
  post(x,y,2.53,.062,'FDFBF4',True)
  panel('goalnet',x,y,x,Y,.056,2.46,'EDEDDD')
  post(x,Y,2.46,.03,'E4E3DD')
  tube(solid,(x,y,H(x,y)+2.49),(x,Y,H(x,Y)+2.46),.032,W)
 tube(solid,(cx-3.66,y,H(cx-3.66,y)+2.49),(cx+3.66,y,H(cx+3.66,y)+2.49),.065,W)
 panel('goalnet',cx-3.66,Y,cx+3.66,Y,.051,2.46,'EAECE0')
 face('goalnet',[(x,v,H(x,v)+2.46)for x,v in [(cx-3.66,y),(cx+3.66,y),(cx+3.66,Y),(cx-3.66,Y)]])
# Red clay diamond, mound, foul lines and warm-up cage. Cloth backstop replaces opaque placeholder.
section='diamond'
for c,*p in G['11']['f']:face('dust' if c!='fbf8ef' else solid,p,W if c!='c27c55' else 'E4BEA0')
for j in [-1,1]:
 for line in [box(-.57,-.87,.57,.87),box(-.51,-.81,.51,.81)][:1]:
  p=translate(rotate(line-line.buffer(-.06),-45,origin=(0,0)),-61+j*.84,101-j*.84)
  fill(p,solid,'F5F2E4',.08)
fill(box(-48.37,113.91,-47.69,114.08),solid,'E5DCCA',.087)
for x in [-65.5,-60.6]:
 for y in [130,136.1]:post(x,y,3.29,.05,'455853')
 panel('chain',x,130,x,136.1,.09,3.26,'486350')
panel('chain',-65.5,136.1,-60.6,136.1,.09,3.26,'486350')
face('chain',[(x,y,H(x,y)+3.29)for x,y in [(-65.5,130),(-60.6,130),(-60.6,136.1),(-65.5,136.1)]],'425A4B')
print('sports',cx,cy,len(posts),flush=True)

