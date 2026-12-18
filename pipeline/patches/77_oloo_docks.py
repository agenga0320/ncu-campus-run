'''中大 oloo 電動滑板車，2026 校圖與校方試營運照片。
4 月校圖另有正門，8 月未標，暫保留。車位數和各站配車為示意。
每列為站名、中心、公尺座標系朝向角、配車、觀景點及各格實測地形上界。
'''
import math
from pathlib import Path
import os, json
import numpy as np
from math import sin, cos, pi
p = Path(__file__).resolve().parents[2] / 'data/walk114.json'
w = json.loads(p.read_bytes())
if 'dock' in w['oloo']['parts']:
    raise SystemExit()
parts = {}
def start(n):
    global F
    F = []; parts[n] = F
def face(c, *pts): F.append([c, *[[round(float(v), 5) for v in pt] for pt in pts]])
def prism(c, a, b):
    face(c, *a[::-1]); face(c, *b)
    for i in range(len(a)): face(c, a[i - 1], a[i], b[i], b[i - 1])
def box(c, x, y, z, X, Y, Z):
    prism(c, *[[(x + i * X / 2, y + j * Y / 2, z + k * Z / 2) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]] for k in [-1, 1]])
def tube(c, a, b, r, n=8):
    a, b = np.array(a, float), np.array(b, float); t = b - a; t = t / np.linalg.norm(t)
    u = np.cross(t, [0, 0, 1] if abs(t[2]) < .95 else [1, 0, 0]); u = u / np.linalg.norm(u) * r; v = np.cross(t, u)
    prism(c, *[[q + u * cos(j * 2 * pi / n) + v * sin(j * 2 * pi / n) for j in range(n)] for q in [a, b]])
# Units in metres. A bay faces +X. The docking clamp centre is at z=.57.
mint,lit,rim='69D1C6','9CE7DC','338F89'
dark,tyre,grey,alloy='25252E','16171C','56565D','AFB5B4'
def arc(x,y,z,inner,outer,c,n=20,start=0,stop=2*pi):
 for j in range(n):
  a=start+(stop-start)*j/n;b=start+(stop-start)*(j+1)/n
  face(c,*[(x+r*cos(t),y,z+r*sin(t))for t,r in [(a,inner),(a,outer),(b,outer),(b,inner)]])
def stripe(c,x,p,w):
 # Extrude a folded profile in the transverse direction.
 for (u,h),(v,k) in zip(p,p[1:]):
  face(c,(u,x-w,h),(u,x+w,h),(v,x+w,k),(v,x-w,k))
def bevel(c,p,b):
 prism(c,*[[(x,y,z)for x,z in p]for y in [-b,b]])
def word(x,y,z,s,sign,col):
 for i,ch in enumerate('oloo'):
  o=y+sign*(i-1.5)*s
  if ch=='l':
   face(col,(x,o-s*.107,z-s*.4),(x,o-s*.107,z+s*.67),(x,o+s*.107,z+s*.67),(x,o+s*.107,z-s*.4))
  else:
   for j in range(12):
    a=pi*j/6;b=a+pi/6
    face(col,*[(x,o+r*s*cos(t),z+r*s*sin(t))for t,r in [(a,.23),(a,.447),(b,.447),(b,.23)]])
start('dock')
# Grass-grid concrete paving with recessed octagonal openings.
box('797971',0,0,-.144,1.574,.619,.248)
for i in range(7):
 for j in range(3):
  x,y=(i-3)*.225,(j-1)*.2066
  c=['A6A49A','A9A69B','A3A195','B8B3A6','B1ADA1'][(i*3+j)%5]
  if j==1 and i==1:
   box(c,x,y,-.011,.2234,.2052,.022)
   continue
  outer=[(x+u*.1117,y+v*.1026,0) for u,v in [(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]]
  hole=[(x+.069*cos(k*pi/4),y+.061*sin(k*pi/4),0) for k in range(8)]
  base=[(u,v,-.021) for u,v,_ in outer]
  inner=[(u,v,-.013) for u,v,_ in hole]
  for k in range(8):
   face(c,outer[k-1],outer[k],hole[k],hole[k-1])
   face('77766B',hole[k-1],hole[k],inner[k],inner[k-1])
   face('99988C',base[k-1],base[k],outer[k],outer[k-1])
  face(['7F8B5E','7B8450','736F58','86835E','7D805B'][(i+j*3)%5],*inner)
box('313339',.44,0,.008,.311,.618,.016)
box('474A50',.432,0,.022,.148,.61,.016)
for k in (-1,1):
 for j in range(5):
  box('252629',.432,k*(.105+.043*j),.032,.143,.019,.006)
# Folded sheet bracket, the U-shaped top, black lock, indicator and retaining tabs.
box(mint,.621,0,.022,.16,.16,.035)
bevel(mint,[(.69,.03),(.705,.03),(.584,.607),(.571,.607)],.092)
for k in [-1,1]:
 y=k*.081
 prism(mint,*[[(xx,v,zz)for xx,zz in [(.558,.03),(.7,.03),(.677,.141),(.586,.096)]]for v in (y-.006,y+.006)])
 tube('B6CDCC',(.593,y,.035),(.593,y,.048),.012,6)
# Ink follows the inclined sheet.
mark=len(F)
word(0,0,.42,.037,1,'16675F')
for polygon in F[mark:]:
 for v in polygon[1:]:
  v[0]=round(.706-(v[2]-.03)*.121/.577,5)
box(mint,.533,0,.572,.087,.173,.101)
box('202729',.463,0,.568,.076,.119,.075)
box('399EB7',.423,0,.569,.006,.041,.024)
box(lit,.501,0,.617,.17,.183,.012)
for k in [-1,1]:
 box(mint,.396,k*.065,.615,.154,.055,.015)
 box(dark,.374,k*.059,.623,.141,.041,.012)
 box('333537',.397,k*.045,.557,.1,.016,.079)
box('D2FAED',.521,0,.625,.077,.096,.005)

start('scooter')
def tire(x,z,r):
 tube(tyre,(x,-.043,z),(x,.043,z),r,20)
 for k in [-1,1]:
  tube(dark,(x,k*.042,z),(x,k*.046,z),r*.778,20)
  arc(x,k*.0468,z,r*.731,r*.775,lit)
  for j in range(5):
   a=j*2*pi/5
   tube('484754',(x,k*.046,z),(x+r*.702*cos(a),k*.046,z+r*.702*sin(a)),.0042,5)
  tube('101015',(x,k*.044,z),(x,k*.056,z),.032,10)
  tube(alloy,(x,k*.052,z),(x,k*.06,z),.011,6)
tire(.43,.15,.12);tire(-.451,.12,.12)
# Deck, ribbed grip mat, rear mudguard and red lamp.
box(dark,-.071,0,.119,.693,.175,.087)
box('414049',-.075,0,.171,.635,.176,.018)
for i in range(25):box('55545C',-.365+i*.023,0,.182,.009,.135,.004)
for s in (-1,1):
 box('B72A26',-.338,.088*s,.124,.124,.006,.02)
 tube(dark,(-.34,s*.066,.119),(-.45,s*.066,.119),.021,6)
guard=[(-.586,.157),(-.557,.24),(-.517,.264),(-.372,.264),(-.306,.201),(-.297,.151)]
stripe('343641',0,guard,.068)
for s in [-1,1]:
 for a,b in zip(guard,guard[1:]):
  face(dark,(a[0],s*.068,a[1]),(b[0],s*.068,b[1]),(b[0]+.003,s*.068,b[1]-.021),(a[0]+.003,s*.068,a[1]-.021))
box('C1272B',-.578,0,.214,.018,.072,.047)
box('FA5343',-.588,0,.22,.005,.059,.017)
# Front chassis, fork, cable and the clamp band.
bevel(dark,[(.186,.09),(.266,.086),(.415,.295),(.36,.39),(.29,.34),(.221,.176)],.062)
for s in [-1,1]:
 tube(dark,(.39,.058*s,.311),(.43,.058*s,.15),.023)
 tube(mint,(.34,.079*s,.242),(.444,.079*s,.223),.008)
tube(dark,(.408,0,.196),(.383,0,.37),.042,12)
tube(mint,(.383,0,.337),(.261,0,1.122),.037,14)
tube(dark,(.357,0,.519),(.343,0,.606),.044,14)
for i in range(3):
 h=.533+.022*i;x=.383-(h-.337)*.155
 tube(mint,(x,0,h),(x-.001,0,h+.007),.045,12)
tube('F4F5E5',(.274,0,.263),(.278,0,.278),.033,8)
box('ECE9D7',.278,0,.285,.018,.081,.024)
# Helmet on a short strap, side ventilation holes and brand.
tube(dark,(.287,0,.972),(.151,0,.971),.011,7)
tube(dark,(.151,0,.971),(.107,0,.92),.009,7)
def dome():
 prev=None
 for i in range(8):
  a=-1.09+i*2.62/7
  ring=[(.124+.139*cos(a)*cos(j*pi/8),.126*cos(a)*sin(j*pi/8),.837+.129*sin(a))for j in range(16)]
  if prev:
   for j in range(16):face(['191A21','23242B','22232C','202028','242530','2A2B33','343542'][i-1],prev[j-1],prev[j],ring[j],ring[j-1])
  else:face('0D1115',*ring[::-1])
  prev=ring
 face('34353A',*prev)
dome()
for k in [-1,1]:
 for x in [.096,.152]:tube('101118',(x,k*.111,.885),(x,k*.12,.89),.009,7)
box('20232B',-.011,0,.852,.01,.105,.04)
word(-.017,0,.852,.022,-1,mint)
# Handlebar pod, brakes, grey grips and rider-facing display.
tube('181A21',(.269,0,1.072),(.254,0,1.177),.045,10)
tube('17191B',(.255,-.27,1.151),(.255,.27,1.151),.016)
for k in [-1,1]:
 tube('807F81',(.255,k*.15,1.151),(.255,k*.275,1.151),.022,10)
 tube('B3B1B0',(.255,k*.274,1.151),(.255,k*.28,1.151),.021,10)
 tube('25272C',(.25,k*.132,1.16),(.197,k*.231,1.139),.007)
box('161923',.245,0,1.192,.139,.1,.041)
box('385459',.237,0,1.215,.088,.075,.005)
box('E5EEE4',.253,0,1.219,.036,.036,.004)
box('F4FFE1',.315,0,1.194,.007,.061,.018)



rows = [
    ('男九舍', 321, 255.1, -90, 6, [323.35, 258.38], [19.0741, 19.0804, 19.0867, 19.0911, 19.0944, 19.0976, 19.1011, 19.1045, 19.108, 19.1114]),
    ('圖書館前', 249, 12, 180, 6, [252.28, 9.65], [21.8543, 21.8606, 21.8667, 21.8729, 21.879, 21.8852, 21.8913, 21.8975, 21.9036, 21.9098]),
    ('松果餐廳', 351, -238, -90, 5, [352.88, -234.72], [25.0174, 24.9853, 24.9531, 24.9209, 24.8888, 24.8566, 24.8281, 24.8053]),
    ('宵夜街口', 153.75, -249.8, 180, 5, [157.03, -251.68], [27.1003, 27.0852, 27.0673, 27.0492, 27.0311, 27.013, 26.9951, 26.9771]),
    ('女1-4舍', 63, -150, 0, 4, [59.72, -148.12], [23.6285, 23.6133, 23.6009, 23.5885, 23.5761, 23.5637, 23.5513, 23.5389]),
    ('松苑餐廳', -109.15, -93.3, 0, 5, [-112.43, -91.42], [21.4691, 21.4587, 21.4484, 21.438, 21.4277, 21.4174, 21.407, 21.3969]),
    ('工程五館', -442.45, -183.4, 90, 5, [-444.33, -186.68], [19.3651, 19.3625, 19.3599, 19.3567, 19.3534, 19.35, 19.3466, 19.3433]),
    ('依仁堂', -95, 98, 180, 6, [-91.72, 96.12], [19.0352, 19.0449, 19.0547, 19.0645, 19.0742, 19.084, 19.0938, 19.1035]),
    ('中大湖', -147, 210.2, 90, 6, [-148.88, 206.92], [16.8722, 16.8673, 16.8611, 16.8538, 16.8466, 16.8393, 16.8321, 16.8249]),
    ('綜教館', 103, 230, 90, 5, [101.12, 226.72], [18.1892, 18.1889, 18.1904, 18.1937, 18.197, 18.2004, 18.2037, 18.207]),
    ('健雄館', 37.6, 357.7, 90, 4, [35.72, 354.42], [16.3085, 16.3094, 16.3103, 16.3112, 16.3121, 16.313, 16.3139, 16.3148]),
    ('大力館', -359.88, 163.78, -56, 4, [-360.1556, 167.5505], [15.8918, 15.8975, 15.9031, 15.9063, 15.9095, 15.9127, 15.9159, 15.9191]),
    ('iHouse', 150, -226, 90, 5, [151.88, -229.28], [27.4683, 27.4677, 27.4661, 27.4645, 27.4629, 27.4613, 27.4598, 27.4582]),
    ('正門', 377.75, -26, 90, 4, [375.87, -29.28], [17.5884, 17.6489, 17.7109, 17.7737, 17.8364, 17.8992, 17.9646, 18.0423]),
]

# Verify the original 11 pads and posts before retiring them.
old = w['oloo']['stations']
assert len(old) == 11
for i, st in enumerate(old):
    ring = w['collision'][484+i]['p']
    assert math.dist(np.mean(ring[:4], axis=0), st['items'][1][1:3]) < .01
    assert w['posts'][4099+i] == st['center'] + [.12]
    w['refined'].pop('oloo｜'+st['name'], None)
del w['posts'][4099:4110]
w['signs'] = [s for s in w['signs'] if not s[0].startswith('oloo｜')]
stations, hits = [], []
for i, (n, x, y, deg, loaded, view, heights) in enumerate(rows):
    a = math.radians(deg)
    def point(u, v):
        return [round(x+u*cos(a)-v*sin(a),5), round(y+u*sin(a)+v*cos(a),5)]
    count = len(heights)
    occupied = {(j+i*3)%count for j in [0,1,3,4,6,7][:loaded]}
    items = []
    for j, h in enumerate(heights):
        pose = [*point(0, (j-(count-1)/2)*.62), round(h+.014,5), a]
        items.append(['dock', *pose])
        if j in occupied:
            items.append(['scooter', *pose])
    stations.append(dict(name=n, center=[x,y], items=items, bays=count, vehicles=loaded,
                         provisional=(n=='正門')))
    ring = [point(.788*u,.31*count*v) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
    hits.append(dict(p=ring, holes=[]))
    name = 'oloo｜'+n
    w['signs'].append([name,x,y,0,2.6,x,y,*view,max(heights)])
    w['refined'][name] = -.24
    # Keep navigation without generating a freestanding billboard.
    if name not in w['originalNames']:
        w['originalNames'].append(name)
w['collision'][484:495] = hits[:11]
w['collision'].extend(hits[11:])
w['oloo'] = dict(parts=parts, stations=stations)
tmp = p.with_suffix('.tmp')
tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
os.replace(tmp, p)
