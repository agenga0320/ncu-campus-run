import bpy,json
from pathlib import Path
R=Path(r'C:/Users/陳鉅仁/Documents/NCU-Campus');D=json.loads((R/'work/geometry.json').read_text(encoding='utf8'))
for i,s in enumerate(D['surfaces']):
 name='GEO-'+s['tags'].get('name','surface')+'-'+str(s['id']);ob=bpy.data.objects.get(name)
 if ob:
  z=.21+i*.005
  if s['tags'].get('leisure'):z=.55+i*.005
  ob.location.z=z
scene=bpy.context.scene;scene.render.film_transparent=False
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(0.78,.82,.81,1)
scene.render.resolution_percentage=100;scene.cycles.samples=40
scene.render.filepath=str(R/'outputs/NCU-campus.png')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'work/campus-validated.blend'))
def render_once():
 bpy.ops.render.render(write_still=True)
 return None
bpy.app.timers.register(render_once,first_interval=.5)
print('surface offsets repaired; final render scheduled')
