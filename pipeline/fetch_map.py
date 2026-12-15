import urllib.request,urllib.parse,pathlib,json
q='[out:json][timeout:60];(way(24.962,121.184,24.974,121.200);relation["amenity"="university"](24.962,121.184,24.974,121.200););out geom;'
u='https://overpass-api.de/api/interpreter'
r=urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode({'data':q}).encode()),timeout=90)
p=pathlib.Path('pipeline/osm.json');p.write_bytes(r.read());d=json.loads(p.read_text()); print('elements',len(d['elements']))
for e in d['elements']:
 t=e.get('tags',{})
 if t.get('amenity')=='university' or t.get('building'): print(e['id'],t)
