import json
from shapely.geometry import Polygon,Point
D=json.load(open('work/geometry.json',encoding='utf8'))
for s in D['surfaces']:
 if s['tags'].get('sport')=='baseball': print(s['id'],s['tags'],len(s['mesh']['f']),Polygon(s['points']).area,s['points'])
