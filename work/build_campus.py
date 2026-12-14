import bpy,bmesh,json,math,random
from pathlib import Path
from mathutils import Vector
ROOT=Path(r'C:/Users/陳鉅仁/Documents/NCU-Campus')
D=json.loads((ROOT/'work/geometry.json').read_text(encoding='utf8'))
scene=bpy.context.scene
# Separate the task scene; preserve the default scene and any unrelated content.
scene=bpy.data.scenes.new('NCU Campus');bpy.context.window.scene=scene
scene.unit_settings.system='METRIC'
world=bpy.data.worlds.new('NCU daylight');scene.world=world;world.use_nodes=True
world.node_tree.nodes.clear();bg=world.node_tree.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=(0.72,0.80,0.88,1);bg.inputs[1].default_value=0.6
o=world.node_tree.nodes.new('ShaderNodeOutputWorld');world.node_tree.links.new(bg.outputs[0],o.inputs[0])
cols={}
for n in ['Buildings','Ground','Roads','Landscape','Sports','Details']:
 c=bpy.data.collections.new('COL-'+n);scene.collection.children.link(c);cols[n]=c
materials={}
for n,c in {'wall':(0.76,0.72,0.62),'dorm':(0.64,0.55,0.43),'roof':(0.90,0.88,0.80),'glass':(0.10,0.23,0.27),'grass':(0.23,0.37,0.24),'lawn':(0.34,0.49,0.28),'road':(0.22,0.26,0.25),'path':(0.64,0.60,0.50),'water':(0.12,0.43,0.48),'track':(0.28,0.46,0.57),'court':(0.33,0.49,0.42),'clay':(0.60,0.31,0.23),'line':(0.95,0.93,0.82),'base':(0.14,0.21,0.19),'trunk':(0.24,0.16,0.09),'tree0':(0.10,0.24,0.16),'tree1':(0.17,0.32,0.18),'tree2':(0.25,0.39,0.23)}.items():
 m=bpy.data.materials.new('MAT-'+n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=0.78 if n not in ['glass','water'] else 0.28;materials[n]=m

def mesh(name,vs,fs,mat,col):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new('GEO-'+name,me);cols[col].objects.link(ob);me.materials.append(materials[mat]);return ob

def flat(name,data,z,mat,col):return mesh(name,[(x,y,z) for x,y,_ in data['v']],data['f'],mat,col)
def outline(name,pts,z,width,mat,col):
 vs=[];fs=[]
 for a,b in zip(pts,pts[1:]):
  dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy)
  if l<0.01:continue
  nx,ny=-dy/l*width/2,dx/l*width/2;n=len(vs)
  vs.extend([(a[0]+nx,a[1]+ny,z),(a[0]-nx,a[1]-ny,z),(b[0]-nx,b[1]-ny,z),(b[0]+nx,b[1]+ny,z)]);fs.append((n,n+1,n+2,n+3))
 return mesh(name,vs,fs,mat,col)
for i,g in enumerate(D['ground']):
 ob=flat('campus-base-'+str(i),g,0,'grass','Ground')
 sol=ob.modifiers.new('Solid campus plinth','SOLIDIFY');sol.thickness=9
for i,r in enumerate(D['roads']):flat('road-'+str(i),r['mesh'],0.12,'path' if r['width']==3 else 'road','Roads')
for s in D['surfaces']:
 t=s['tags'];kind='water' if t.get('natural')=='water' or t.get('leisure')=='swimming_pool' else 'track' if t.get('leisure')=='track' else 'court' if t.get('leisure')=='pitch' else 'lawn' if t.get('landuse')=='grass' else 'path'
 flat(t.get('name','surface')+'-'+str(s['id']),s['mesh'],0.23,kind,'Sports' if t.get('leisure') else 'Landscape')
 if t.get('leisure')=='pitch' and t.get('sport')!='baseball':
  outline('court-boundary-'+str(s['id']),s['points'],0.30,0.32,'line','Sports')
  pts=s['points'][:-1]
  if len(pts)==4:
   a=[(pts[0][j]+pts[1][j])/2 for j in range(2)];b=[(pts[2][j]+pts[3][j])/2 for j in range(2)]
   outline('court-center-'+str(s['id']),[a,b],0.31,0.25,'line','Sports')
 if t.get('leisure')=='track':
  pts=s['points'];cx=sum(p[0] for p in pts)/len(pts);cy=sum(p[1] for p in pts)/len(pts)
  for k in range(7):outline('track-lane-'+str(k),[(cx+(x-cx)*(1-k*0.014),cy+(y-cy)*(1-k*0.024)) for x,y in pts],0.32,0.21,'line','Sports')
for b in D['buildings']:
 h=b['height'];vs=[];fs=[]
 for pts in [b['points']]+b.get('holes',[]):
  for a,c in zip(pts,pts[1:]):
   n=len(vs);vs.extend([(a[0],a[1],0.3),(c[0],c[1],0.3),(c[0],c[1],h),(a[0],a[1],h)]);fs.append((n,n+1,n+2,n+3))
 n=len(vs);vs.extend([(x,y,h) for x,y,z in b['mesh']['v']]);fs.extend([tuple(n+j for j in f) for f in b['mesh']['f']])
 ob=mesh(b['name'],vs,fs,'dorm' if b['type']=='dormitory' else 'wall','Buildings');ob['osm_id']=str(b['id']);ob['building_name']=b['name'];ob['height_m']=h;ob['height_source']=b['height_source'];ob['category']='building'
 ob.data.materials.append(materials['roof'])
 for p in ob.data.polygons:
  if len(p.vertices)==3:p.material_index=1
 # Façade windows are schematic modules, with all faces represented.
 wv=[];wf=[]
 for pts in [b['points']]+b.get('holes',[]):
  area=sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(pts,pts[1:]));sign=1 if area>0 else -1
  for a,c in zip(pts,pts[1:]):
   dx,dy=c[0]-a[0],c[1]-a[1];length=math.hypot(dx,dy)
   if length<3:continue
   ux,uy=dx/length,dy/length;nx,ny=uy*sign*0.05,-ux*sign*0.05
   count=int(length/3.8)
   for k in range(count):
    mid=length*(k+.5)/count;half=min(1.05,length/count*.32)
    for floor in range(max(1,round(h/3.6))):
     z=1.4+floor*3.6
     if z+1.65>h-0.5:continue
     n=len(wv)
     for along,zz in [(mid-half,z),(mid+half,z),(mid+half,z+1.65),(mid-half,z+1.65)]:wv.append((a[0]+ux*along+nx,a[1]+uy*along+ny,zz))
     wf.append((n,n+1,n+2,n+3))
 if wv:mesh('windows-'+str(b['id']),wv,wf,'glass','Details')
 for j,pts in enumerate([b['points']]+b.get('holes',[])):outline('parapet-'+str(b['id'])+'-'+str(j),pts,h+.08,.65,'roof','Details')
# Trees share mesh data, keeping the editable scene and GLB compact.
random.seed(81)
for k in range(3):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1)
 proto=bpy.context.object;proto.name='GEO-canopy-prototype-'+str(k);proto.data.materials.append(materials['tree'+str(k)])
 for i,(x,y,h,r) in enumerate(D['trees']):
  if i%3!=k:continue
  ob=bpy.data.objects.new('GEO-tree-'+str(i),proto.data);cols['Landscape'].objects.link(ob);ob.location=(x,y,h*.64);ob.scale=(r,r,h*.52)
 bpy.data.objects.remove(proto,do_unlink=True)
camdata=bpy.data.cameras.new('CAM-campus');cam=bpy.data.objects.new('CAM-campus',camdata);scene.collection.objects.link(cam);cam.location=(1000,-1300,1350);target=Vector((-105,35,0));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camdata.type='ORTHO';camdata.ortho_scale=1500;camdata.clip_end=10000;scene.camera=cam
lightdata=bpy.data.lights.new('LGT-sun','SUN');lightdata.energy=2.2;lightdata.angle=math.radians(20);light=bpy.data.objects.new('LGT-sun',lightdata);scene.collection.objects.link(light);light.rotation_euler=(math.radians(25),math.radians(-30),math.radians(-35))
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1800;scene.render.resolution_y=1200;scene.render.resolution_percentage=60
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=True;scene.view_settings.view_transform='AgX'
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.shading.type='MATERIAL';space.clip_end=10000;space.region_3d.view_distance=1500;space.region_3d.view_location=target;space.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
(ROOT/'outputs').mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work/campus-draft.blend'))
print(json.dumps({'buildings':len(D['buildings']),'objects':len(scene.objects),'scene':scene.name}))
