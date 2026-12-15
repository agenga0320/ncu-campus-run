from pathlib import Path
import bpy,json,math,bmesh
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'pipeline/walk.json').read_text(encoding='utf8'))
S=bpy.data.scenes.new('NCU Walk | 中大漫遊');bpy.context.window.scene=S
S.world=bpy.data.worlds.new('Daylight');S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.72,.84,.97,1)
S.unit_settings.system='METRIC'
S['Source']='© OpenStreetMap contributors • ODbL • https://www.openstreetmap.org/copyright • illustrative facades'
mats={}
def mat(c):
 if c not in mats:
  m=bpy.data.materials.new('NCU '+c);m.use_nodes=True
  m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,)
  m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=m.diffuse_color
  mats[c]=m
 return mats[c]
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bm.verts.index_update()
ico=[tuple(v.co) for v in bm.verts];tri=[[v.index for v in f.verts] for f in bm.faces];bm.free()
for g in D['groups']:
 V=[];F=[];C=[]
 for c,*pts in g['f']:
  i=len(V);V.extend(pts);F.append(tuple(range(i,len(V))));C.append(c)
 for c,x,y,z,w,l,h,a in g['b']:
  i=len(V);u,v=math.cos(a),math.sin(a)
  for k in [-h/2,h/2]:
   for t,f in [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]:V.append((x+u*t-v*f,y+v*t+u*f,z+k))
  F.extend([tuple(i+j for j in face) for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]);C.extend([c]*6)
 for c,x,y,z,w,l,h in g['s']:
  i=len(V);V.extend([(x+w*a,y+l*b,z+h*k) for a,b,k in ico]);F.extend([(i+t[0],i+t[1],i+t[2]) for t in tri]);C.extend([c]*len(tri))
 me=bpy.data.meshes.new(g['n']);me.from_pydata(V,[],F);me.update()
 ob=bpy.data.objects.new(g['n'],me);S.collection.objects.link(ob)
 if 'id' in g:ob['osm_id']=str(g['id'])
 colors=list(dict.fromkeys(C))
 for c in colors:me.materials.append(mat(c))
 me.polygons.foreach_set('material_index',[colors.index(c) for c in C])
font=bpy.data.fonts.load('C:/Windows/Fonts/msjh.ttc');font.pack()
for n,x,y,a,w,*rest in D['signs']:
 if n.startswith('建築 '):continue
 f=bpy.data.curves.new(n,'FONT');f.body=n;f.align_x='CENTER';f.align_y='CENTER';f.font=font;f.size=min(.46,w/len(n)*.9);f.extrude=.008
 o=bpy.data.objects.new('館名 '+n,f);S.collection.objects.link(o);o.location=(x,y,3.54);o.rotation_euler=(math.pi/2,0,a);f.materials.append(mat('fff8de'))
cam=bpy.data.cameras.new('步行視角');cam.lens=23;cam.clip_end=2500
o=bpy.data.objects.new('圖書館前',cam);S.collection.objects.link(o);S.camera=o;o.location=(268,18,1.68);o.rotation_euler=(Vector((243,29,5))-o.location).to_track_quat('-Z','Y').to_euler()
sun=bpy.data.lights.new('Sun','SUN');sun.energy=2.5;sun.angle=.12
l=bpy.data.objects.new('日光',sun);S.collection.objects.link(l);l.rotation_euler=(.43,.55,.12)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.shading.type='MATERIAL';v.overlay.show_overlays=False;v.clip_end=3000;v.clip_start=.05
  r=v.region_3d;r.view_perspective='PERSP';r.view_location=Vector((243,29,5));r.view_rotation=o.rotation_euler.to_quaternion();r.view_distance=28
S.render.engine='CYCLES';S.cycles.samples=5;S.render.resolution_x=1200;S.render.resolution_y=720;S.render.resolution_percentage=100;S.render.filepath=str(R/'scratch/street.png')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'viewer/NCU-Walk.blend'))
print(len(S.objects),len(mats))
