import json,xml.etree.ElementTree as ET,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import polygonize,unary_union
from pathlib import Path
D=json.load(open('work/osm.json',encoding='utf8'))['elements']; ways={e['id']:e for e in D}
lat0,lon0=24.968,121.192
xy=lambda g:[((p['lon']-lon0)*111320*math.cos(math.radians(lat0)),(p['lat']-lat0)*110574) for p in g]
lines=[LineString(xy(ways[i]['geometry'])) for i in [179149377,1361161284,1361161285]]
polys=list(polygonize(unary_union(lines))); campus=unary_union(polys)
# Main gate 正門牌坊 (Google Maps 24.9682097,121.2021733) stands on 中大路 ~600 m east of campus: model that road corridor too.
GATE=xy([{'lon':121.2021733,'lat':24.9682097}])[0]
zd=unary_union([LineString(xy(e['geometry'])) for e in D if e['tags'].get('highway') in ('tertiary','unclassified') and (e['tags'].get('name')=='中大路' or e['id'] in (447043515,447043516))])
corr=zd.intersection(Polygon([(campus.bounds[2]-60,-200),(GATE[0]+12,-200),(GATE[0]+12,250),(campus.bounds[2]-60,250)])).buffer(12,cap_style=2)
campus=unary_union([campus,corr])
print('boundary',campus.geom_type,campus.area,campus.bounds)
root=ET.parse('work/campus.osm').getroot()
for r in root.findall('relation'):
 tags={t.attrib['k']:t.attrib['v'] for t in r.findall('tag')}
 if any(tags.get(k) for k in ['building','natural','leisure']):
  for m in r.findall('member'):
   if m.attrib['role']=='outer' and int(m.attrib['ref']) in ways: ways[int(m.attrib['ref'])]['tags'].update(tags); ways[int(m.attrib['ref'])]['holes']=[xy(ways[int(h.attrib['ref'])]['geometry']) for h in r.findall('member') if h.attrib['role']=='inner' and int(h.attrib['ref']) in ways]
   if m.attrib['role']=='inner' and int(m.attrib['ref']) in ways: ways[int(m.attrib['ref'])]['tags']['inner_hole']=True
out={'origin':[lon0,lat0],'gate':GATE,'buildings':[],'roads':[],'surfaces':[],'streams':[]}
near=corr.buffer(22);ctx=[]
for e in D:
 pts=xy(e['geometry']);t=e['tags']; name=t.get('name','')
 if len(pts)<2:continue
 if t.get('building') and len(pts)>3 and not t.get('inner_hole'):
  p=Polygon(pts).buffer(0)
  context=False
  if not campus.buffer(4).contains(p.representative_point()):
   if not p.intersects(near) or p.area>3000:continue
   context=True;ctx.append(p.buffer(3))  # roadside houses along 中大路, outside campus
  levels=float(t.get('building:levels',4 if t['building']=='dormitory' else 4))
  h=float(t.get('height',levels*3.6+1.0))
  if '圖書館' in name:h=30
  if name=='大禮堂':h=19
  if '教學研究' in name:h=40
  if '大型力學' in name:h=18
  out['buildings'].append({'id':e['id'],'name':name or '建築 '+str(e['id']),'points':pts,'holes':e.get('holes',[]),'height':h,'levels':int(levels),'type':t['building'],'height_source':'OSM levels' if 'building:levels' in t else 'estimated','context':context})
 elif t.get('waterway') and '百花川' in name and not t.get('tunnel'):
  line=LineString(pts).intersection(campus)
  for l in getattr(line,'geoms',[line]):
   if l.geom_type=='LineString' and l.length>3:out['streams'].append({'id':e['id'],'points':list(l.coords),'name':name})
 elif t.get('highway') and t['highway'] not in ['proposed','construction']:
  line=LineString(pts).intersection(campus)
  if line.is_empty:continue
  ls=list(line.geoms) if hasattr(line,'geoms') else [line]
  for l in ls:
   # OSM draws the boardwalk on the stream's own line; the walk runs along the east bank
   if name=='百花川松林步道':l=l.offset_curve(4.5)
   if l.geom_type=='LineString':out['roads'].append({'id':e['id'],'points':list(l.coords),'kind':t['highway'],'name':name})
 elif t.get('natural')=='water' or t.get('leisure') or t.get('landuse') in ['grass','forest'] or t.get('area')=='yes':
  if len(pts)>3 and pts[0]==pts[-1]:
   p=Polygon(pts).buffer(0)
   if campus.intersects(p) and campus.contains(p.representative_point()):out['surfaces'].append({'id':e['id'],'points':pts,'holes':e.get('holes',[]),'tags':t})
campus=unary_union([campus,*ctx]).buffer(0)
out['boundary']=[list(p.exterior.coords) for p in getattr(campus,'geoms',[campus])]
Path('work/model-data.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
print({k:len(out[k]) for k in ['buildings','roads','surfaces']})
for s in out['surfaces']:print(s['id'],ascii(s['tags']))
