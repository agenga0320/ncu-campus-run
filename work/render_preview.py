import bpy, json, math
from pathlib import Path
R=Path(r'C:/Users/陳鉅仁/Documents/NCU-Campus');D=json.loads((R/'work/geometry.json').read_text(encoding='utf8'))
vs=[];fs=[]
for x,y,h,r in D['trees']:
 n=len(vs)
 for z in [0,h*.5]:
  for k in range(5):vs.append((x+.5*math.cos(k*math.tau/5),y+.5*math.sin(k*math.tau/5),z))
 for k in range(5):fs.append((n+k,n+(k+1)%5,n+(k+1)%5+5,n+k+5))
me=bpy.data.meshes.new('Trunks');me.from_pydata(vs,[],fs);ob=bpy.data.objects.new('GEO-tree-trunks',me);bpy.data.collections['COL-Landscape'].objects.link(ob);me.materials.append(bpy.data.materials['MAT-trunk'])
scene=bpy.context.scene;scene.render.filepath=str(R/'work/preview.png')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'work/campus-draft.blend'))
def render_once():
 bpy.ops.render.render(write_still=True)
 return None
bpy.app.timers.register(render_once,first_interval=0.5)
print('render scheduled')
