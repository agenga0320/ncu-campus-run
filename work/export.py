import bpy,json
from pathlib import Path
R=Path(r'C:/Users/陳鉅仁/Documents/NCU-Campus')
for ob in bpy.context.scene.objects:
 if ob.name.startswith(('GEO-court-boundary','GEO-court-center','GEO-track-lane')):ob.location.z=1.1
# Select model objects only; keep camera and lights in the Blender source.
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.context.scene.objects:
 if ob.type=='MESH':ob.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'outputs/NCU-campus.blend'))
bpy.ops.export_scene.gltf(filepath=str(R/'outputs/NCU-campus.glb'),export_format='GLB',use_selection=True,export_apply=True,export_extras=True,export_animations=False)
print(json.dumps({'file_bytes':(R/'outputs/NCU-campus.glb').stat().st_size,'objects':len(bpy.context.scene.objects),'vertices':sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type=='MESH')}))
