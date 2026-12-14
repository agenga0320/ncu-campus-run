from pathlib import Path
import base64,json,struct
R=Path('.');s=(R/'work/viewer-template.html').read_text(encoding='utf8')
for tag,name in [('__THREE__','three'),('__CONTROLS__','controls'),('__LOADER__','loader')]:s=s.replace(tag,(R/f'work/{name}.js').read_text(encoding='utf8'))
s=s.replace('__GLB__',base64.b64encode((R/'outputs/NCU-campus.glb').read_bytes()).decode())
(R/'outputs/NCU-campus-viewer.html').write_text(s,encoding='utf8')
b=(R/'outputs/NCU-campus.glb').read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);print('GLB scenes',len(d['scenes']),'building extras',sum(n.get('extras',{}).get('category')=='building' for n in d['nodes']))
