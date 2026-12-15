# Pull NCU building meshes from the taiwan-buildings-3d repo (CC0) into pipeline/tb3d.json.
# Each is a 150 mm print model on a thin base plate: drop the plate, keep triangles + colours, normalise to the footprint bbox.
import zipfile,re,json,sys
from pathlib import Path
ROOT=Path.home()/'Documents/taiwan-buildings-3d/大專校院/國立中央大學/校本部/buildings'
# package -> OSM building name in walk (whole-building models only; facade studies / 1968-69 designs / partial wings left out)
MAP={'ncu-administration':'行政大樓','ncu-auditorium':'大禮堂','ncu-general-education':'綜教館(語言中心)','ncu-hakka-college':'客家學院',
 'ncu-hong-jing':'鴻經館','ncu-humanities-social-sciences':'人文社會科學大樓','ncu-jian-xiong-science4':'科學四館',
 'ncu-kwoh-ting-library':'國鼎圖書資料館','ncu-liberal-arts-1':'文學一館','ncu-main-library':'總圖書館','ncu-mechanical':'工程三館(機械館)',
 'ncu-optoelectronics':'國鼎光電大樓','ncu-science-3':'科三館','ncu-science-5':'科五館(S5)','ncu-space-remote-sensing':'太空及遙測研究中心',
 'ncu-teaching-research':'教學研究綜合大樓','ncu-zhi-xi':'志希館','ncu-zhongzheng-library':'中正圖書館（舊圖）',
 'ncu-yi-ren-hall':'依仁堂','ncu-male-dorm13':'男13舍','ncu-male-dorm11':'男十一舍','ncu-engineering5-complex':'工程五館'}
# built straight from the OSM outline in local metres (x east, y north): place on the footprint bbox as is, no turning
MAP['ncu-ting-song-streetfront-canopy']='聽松台'  # not an OSM building: placed by hand in walkgeo group 13
GEOREF={'ncu-male-dorm13','ncu-male-dorm11','ncu-engineering5-complex'}
def load(f):
 x=zipfile.ZipFile(f).read('3D/3dmodel.model').decode()
 names={m.group(1):re.findall(r'<base name="([^"]*)"',m.group(2)) for m in re.finditer(r'<(?:m:)?basematerials\b[^>]*id="(\d+)"[^>]*>(.*?)</(?:m:)?basematerials>',x,re.S)}
 mats={m.group(1):[c[1:7] for c in re.findall(r'(?:displaycolor|color)="(#[0-9A-Fa-f]{6,8})"',m.group(2))]
       for m in re.finditer(r'<(?:m:)?(?:basematerials|colorgroup)\b[^>]*id="(\d+)"[^>]*>(.*?)</(?:m:)?(?:basematerials|colorgroup)>',x,re.S)}
 tris=[]
 for o in re.finditer(r'<object\b([^>]*)>(.*?)</object>',x,re.S):
  oa=o.group(1);opid=re.search(r'\bpid="(\d+)"',oa);opi=re.search(r'\bpindex="(\d+)"',oa)
  vs=[tuple(map(float,v)) for v in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',o.group(2))]
  for t in re.finditer(r'<triangle\b([^>]*)/>',o.group(2)):
   a=dict(re.findall(r'(\w+)="([^"]+)"',t.group(1)))
   pid=a.get('pid',opid and opid.group(1));pi=a.get('p1',opi and opi.group(1) or 0)
   c=mats.get(pid,['c8c4bc'])[int(pi)] if pid in mats else 'c8c4bc'
   if names.get(pid,[''])[int(pi)] in ('base','ground') if pid in names and int(pi)<len(names[pid]) else False:c='DROP'
   tris.append((c,vs[int(a['v1'])],vs[int(a['v2'])],vs[int(a['v3'])]))
 assert tris,f
 return tris
out={}
for pkg,name in MAP.items():
 d=ROOT/pkg;f=next(p for p in [d/'appearance.3mf',*sorted((d/'appearance').glob('*.3mf')),d/'model.3mf'] if p.exists())
 tris=load(f);vs=[v for _,*t in tris for v in t]
 X0,X1=min(v[0] for v in vs),max(v[0] for v in vs);Y0,Y1=min(v[1] for v in vs),max(v[1] for v in vs);Z0=min(v[2] for v in vs)
 # base plate top = highest z reached at the plate's corners
 base=max(v[2] for v in vs if (abs(v[0]-X0)<.01 or abs(v[0]-X1)<.01) and (abs(v[1]-Y0)<.01 or abs(v[1]-Y1)<.01))
 if pkg in GEOREF:  # named base plate / hillside ground is dropped; the walls start at the lowest remaining z
  keep=[t for t in tris if t[0]!='DROP'];base=min(v[2] for _,*t in keep for v in t)
 else:keep=[t for t in tris if max(v[2] for v in t[1:])>base+.01]
 kv=[v for _,*t in keep for v in t]
 bx=[min(v[0] for v in kv),max(v[0] for v in kv),min(v[1] for v in kv),max(v[1] for v in kv),base,max(v[2] for v in kv)]
 n=lambda v:[round((v[0]-bx[0])/(bx[1]-bx[0]),4),round((v[1]-bx[2])/(bx[3]-bx[2]),4),round(max(0,v[2]-base)/(bx[5]-base),4)]
 out[name]={'mm':[bx[1]-bx[0],bx[3]-bx[2],bx[5]-bx[4]],'georef':pkg in GEOREF,'pkg':pkg,'file':f.name,'aspect':(bx[1]-bx[0])/(bx[3]-bx[2]),'tris':[[c,*map(n,t)] for c,*t in keep]}
 print(pkg,name,f.name,'tris',len(tris),'->',len(keep),'base',round(base-Z0,2),'mm  bbox',[round(b,1) for b in bx])
json.dump(out,open(Path(__file__).with_name('tb3d.json'),'w',encoding='utf8'),ensure_ascii=False)
