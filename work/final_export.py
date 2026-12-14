import bpy,contextlib,io
from pathlib import Path
R=Path(r'C:/Users/陳鉅仁/Documents/NCU-Campus')
with contextlib.redirect_stdout(io.StringIO()):
 bpy.ops.export_scene.gltf(filepath=str(R/'outputs/NCU-campus.glb'),export_format='GLB',use_selection=True,use_active_scene=True,export_apply=True,export_extras=True,export_animations=False)
scene=bpy.context.scene
scene.render.filepath=str(R/'outputs/NCU-campus.png')
def render_once():
 bpy.ops.render.render(write_still=True)
 return None
bpy.app.timers.register(render_once,first_interval=.5)
print('Active scene exported; final matching preview scheduled')
