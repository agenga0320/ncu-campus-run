import urllib.request,pathlib,xml.etree.ElementTree as ET,json
url='https://api.openstreetmap.org/api/0.6/map?bbox=121.184,24.962,121.206,24.974'
r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NCU-campus-model/1.0'}),timeout=45)
p=pathlib.Path('pipeline/campus.osm');p.write_bytes(r.read()); root=ET.fromstring(p.read_bytes()); ns={n.attrib['id']:{'lat':float(n.attrib['lat']),'lon':float(n.attrib['lon'])} for n in root.findall('node')}; es=[]
for w in root.findall('way'):
 e={'id':int(w.attrib['id']),'tags':{t.attrib['k']:t.attrib['v'] for t in w.findall('tag')},'geometry':[ns[n.attrib['ref']] for n in w.findall('nd') if n.attrib['ref'] in ns]};es.append(e)
pathlib.Path('pipeline/osm.json').write_text(json.dumps({'elements':es},ensure_ascii=False),encoding='utf8')
print('ways',len(es))
for e in es:
 t=e['tags']
 if t.get('amenity')=='university' or (t.get('building') and t.get('name')): print(e['id'],json.dumps(t,ensure_ascii=True))
