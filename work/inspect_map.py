import xml.etree.ElementTree as E,json
r=E.parse('work/campus.osm').getroot()
for e in r.findall('relation'):
 t={i.attrib['k']:i.attrib['v'] for i in e.findall('tag')}
 if t.get('amenity')=='university': print(e.attrib,t,[m.attrib for m in e.findall('member')])
d=json.load(open('work/osm.json',encoding='utf8'))
for e in d['elements']:
 t=e['tags']
 if t.get('leisure') or t.get('natural')=='water' or t.get('landuse')=='forest': print(e['id'],ascii(t))
