"""宵夜街側門：patch 100 把中央兩組車阻的碰撞各往外移 55 公分，這裡把 grounds.glb 的可見車阻一起移。"""
from pathlib import Path
import json, os, struct

root = Path(__file__).resolve().parents[2]
file, ground = root/'data/walk114.json', root/'data/grounds.glb'
w = json.loads(file.read_bytes())
if w.get('bollards101'):
    raise SystemExit()
assert w.get('dorms100')
buf = bytearray(ground.read_bytes())
size = struct.unpack_from('<I', buf, 12)[0]
doc = json.loads(buf[20:20+size]); moved = {}
for node in doc['nodes']:
    if 'mesh' not in node or '__' not in node.get('name', '') or '-paving__' in node['name']: continue
    for prim in doc['meshes'][node['mesh']]['primitives']:
        a = doc['accessors'][prim['attributes']['POSITION']]; v = doc['bufferViews'][a['bufferView']]
        assert a['componentType'] == 5126 and not v.get('byteStride')
        start = size+28+v.get('byteOffset', 0)+a.get('byteOffset', 0)
        for o in range(start, start+12*a['count'], 12):
            x, z, y = struct.unpack_from('<fff', buf, o)
            if 159.25 < x < 162.65 and abs(y-269) < .15 and 26.3 < z < 28.2:
                struct.pack_into('<f', buf, o, x+(-.55 if x < 161 else .55)); moved[node['name']] = moved.get(node['name'], 0)+1
print(moved)
assert sum(moved.values()) and all(n % 3 == 0 for n in moved.values()), moved
w['bollards101'] = True
tmp = file.with_suffix('.i101.tmp'); tmp.write_text(json.dumps(w, ensure_ascii=False, separators=(',', ':')), 'utf8')
other = ground.with_suffix('.i101.tmp'); other.write_bytes(buf)
os.replace(other, ground); os.replace(tmp, file)
