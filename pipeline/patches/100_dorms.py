"""宿舍區入口、中庭與鋪面。既有道路保留索引，男十三舍北橋依實際橋面修正中心。"""
import math,json,os
from pathlib import Path
here=Path(__file__).resolve()
file=here.parents[2]/'data/walk114.json'
raw=file.read_bytes()
w=json.loads(raw)
if w.get('dorms100'):raise SystemExit()
spec=json.loads(here.with_suffix('.json').read_bytes())
def group(code):
    return next(g for g in w['groups'] if g['n'].split()[0]==code)
groups={g['model']:g for g in w['groups'] if 'model' in g}
coll=w['collision']
for key,s in spec.items():
    g=groups[key]
    if key=='osm-202805969':
        # 曦望居另外有北棟、柱列和花臺。保留兩個穿堂。
        shape=next(c for c in coll if c['p'][0]==[263.37348814814817,340.6])
        shape.update(s['rings'][0])
        for a,b,dx,dy in [(228.76,302.2,-5.3,-2),(245.82,320.15,0,-5.8),(254.05,319.4,0,-5.4),
                         (235.48,318.395,0,-6),(242.08,318.395,0,-6),(248.78,318.395,0,-6)]:
            c=next(c for c in coll if math.dist(c['p'][0],(a,b))<.001)
            c['p']=[[x+dx,y+dy] for x,y in c['p']]
    else:
        shape=next(c for c in coll if c['p']==g['p'])
        shape.update(s['rings'][0])
        coll.extend(s['rings'][1:])
    if key in ('osm-202690673','osm-202805379','osm-268561418','osm-268843079','osm-268843080','osm-268843081','osm-268843082','osm-270954441'):
        # 已有埋地牆腳，清走原牆下的接地薄片。
        skirts=group('15')
        def old(f):
            return abs(max(p[2] for p in f[1:])-g['z0'])<.0001 and math.dist(f[1][:2],s['center'])<46
        skirts['f']=[f for f in skirts['f'] if not old(f)]
    g.update(**shape,h=s['h'],door=s['door'])
    w['terrainFit'][key]=s['lift']
    if key in ('osm-202805969','osm-268840856','female-dorm14-front-study'):continue
    for t in w['signs']:
        if t[0]==s['name']:
            x,y=s['door']
            a,b=s['stand']
            t[1:10]=[x,y,round(math.atan2(a-x,y-b),5),t[4],x,y,a,b,s['z']]

def height(x,y):
    d=w['dem']
    u,v=(x-d['x0'])/d['step'],(y-d['y0'])/d['step']
    i,j=int(u),int(v)
    u,v=u-i,v-j
    def h(a,b):return d['h'][(j+b)*d['nx']+i+a]
    if u+v<=1:return h(0,0)*(1-u-v)+h(1,0)*u+h(0,1)*v
    return h(1,1)*(u+v-1)+h(0,1)*(1-u)+h(1,0)*(1-v)
# iHouse 北緣原樹幹位於新玻璃門廳，移至同側草坪。成對移動樹冠。
p=next(t for t in w['posts'] if t[:2]==[154.6462,-190.4938])
x,y=p[:2]
p[:2]=[141.6,-180.24]
for a in group('03')['b']+group('03')['s']:
    if math.dist(a[1:3],(x,y))<1.5:
        a[1]+=p[0]-x
        a[2]+=p[1]-y
        a[3]+=height(*p[:2])-height(x,y)

# 宵夜街側門，保留四組車阻並將中央兩組各向外移 55 公分。
for a in group('06')['b']:
    if abs(a[2]+269)<.12 and 159.25<a[1]<162.65:
        a[1]+=-.55 if a[1]<161 else .55
for p in w['posts']:
    if abs(p[1]+269)<.12 and 159.25<p[0]<162.65:
        p[0]+=-.55 if p[0]<161 else .55
edge=w['boundary'][0]
i=edge.index([199.1384,-273.8586])
assert edge[i+1]==[83.8313,-272.587]
edge[i+1:i+1]=[[163.5,-273.47],[163.1,-274.1],[158.9,-274.1],[158.5,-273.41]]
# 曦望居廊柱轉角循原鋪面偏東 0.30 m，北橋交會點回到護欄外。
paths=w['paths']
assert paths[28][3]==[265.1781,350.4201] and paths[95][-2]==paths[97][1]==[438.3306,-120.979]
paths[28][3]=[265.48,350.4201]
paths[95][-2:]=[[439.715,-119.03],[439.715,-134.43]]
paths[97][1:2]=[[443,-119.02],[439.715,-119.03],[436.55,-119.21]]
walk=group('22')['f']
faces=[]
def strip(a,b,width,z0=None,z1=None,show=True):
    x,y=a
    u,v=b
    length=math.dist(a,b)
    n=math.ceil(length/1.15)
    dx,dy=(y-v)*width/(2*length),(u-x)*width/(2*length)
    def pair(t):
        out=[]
        for sign in [-1,1]:
            i,j=x+t*(u-x)+sign*dx,y+t*(v-y)+sign*dy
            z=height(i,j)+.052 if z0 is None else z0+t*(z1-z0)
            out.append([round(i,5),round(j,5),round(z,5)])
        return out
    for i in range(n):
        pts=pair(i/n)+pair((i+1)/n)[::-1]
        walk.append(['C6BBAB',*pts])
        if show:faces.append(['BCB6AA',*pts])
# 新增通行資料都對應鋪面、既有廣場或模型本身的板面。
for line,width in [
    ([[160.6,-233.55],[136.28,-233.55],[136.28,-249.4],[136.7,-259]],2.45),
    ([[160.97,-263.6],[157.45,-263.6]],2.4),
    ([[160.31,-179.7],[153.3,-179.7],[153.3,-185.42]],2.8),
    ([[149.3,-179.7],[153.3,-179.7]],2.12),
    ([[182.13,-233.67],[182.13,-255.25]],2.25),
    ([[174.57,-254.9],[199.46,-254.9]],1.94),
    ([[191.10,-233.68],[191.10,-250.42]],2.26),
    ([[340.7,-238.2],[340.7,-254.92]],2.4),
    ([[340.7,-251],[356.6,-251],[356.6,-254.59]],2.1),
    ([[360.36,-254.59],[360.27,-260.82],[360.16,-261.12],[360.16,-267.96]],1.93),
    ([[370.1,-254.63],[370.1,-259.94]],1.92),
    ([[217.1,-233.82],[217.1,-207.12]],2.26),
    ([[7.5,-153.7],[7.5,-166.11],[7.5,-188.47],[7.5,-207.055],[-16.57,-207.055]],1.85),
    ([[7.5,-166.11],[-24.19,-166.11],[-24.19,-167.96]],2.1),
    ([[7.5,-188.47],[35.35,-188.47],[37.5,-188.47],[52,-188.47]],2.3),
    ([[35.35,-188.47],[35.35,-193.04]],2.1),
    ([[37.5,-188.47],[37.5,-183.86]],2.1),
    ([[352.55,154.3],[370.76,154.3]],2.38),
]:
    paths.append(line)
    for a,b in zip(line,line[1:]):strip(a,b,width)
strip([356.6,-254.59],[370.1,-254.59],1.32)
strip([218,308.5],[222.7,308.5],18.22,19.14,19.14,False)
strip([360.15,-268.6],[360.15,-260.94],2.1,22.64,23.31,False)
strip([149.3,-182],[149.3,-187.2],2.29,26.36,27.47,False)
strip([152,-189],[152,-187.1],9,27.48,27.48,False)
for j in range(5):
    h=27.42415-.075-.133*j
    strip([153.3,-187.14+j*.34],[153.3,-186.78+j*.34],4.58,h,h,False)
paths.extend([[[153.3,-185.42],[153.3,-188.22]],[[149.3,-179.7],[149.3,-187.95]]])
strip([436.5,-119.25],[443.1,-119.02],2.38)
strip([441.29,-119.15],[443.62,-119.15],2.14,14.09,13.72)
strip([439.715,-119.08],[439.715,-120.38],2.8,14.14,14.37)
w['groups'].append(dict(n='100 宿舍區入口與步道',b=[],s=[],f=faces))
w['dorms100']=True
if raw!=file.read_bytes():raise RuntimeError('walk114.json changed')
tmp=file.with_suffix('.dorms.tmp')
tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8')
os.replace(tmp,file)

