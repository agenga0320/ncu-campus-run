import bpy,contextlib,io,json
from pathlib import Path
R=Path(r'C:/Users/陳鉅仁/Documents/NCU-Campus')
for ob in bpy.context.scene.objects:
 if ob.name.startswith('GEO-road-'):
  ob.location.z=int(ob.name.rsplit('-',1)[1])*.003
ob=bpy.data.objects.get('GEO-surface-620758615')
if ob:ob.data.materials[0]=bpy.data.materials['MAT-lawn']
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'outputs/NCU-campus.blend'))
with contextlib.redirect_stdout(io.StringIO()):
 bpy.ops.export_scene.gltf(filepath=str(R/'outputs/NCU-campus.glb'),export_format='GLB',use_selection=True,use_active_scene=True,export_apply=True,export_extras=True,export_animations=False)
bpy.context.scene.cycles.samples=24
bpy.context.scene.render.filepath=str(R/'outputs/NCU-campus.png')
def render_once():
 bpy.ops.render.render(write_still=True)
 return None
bpy.app.timers.register(render_once,first_interval=.5)
print('final overlap repair applied and exported')
