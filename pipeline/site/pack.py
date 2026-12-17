# Single-source glTF, sRGB texture images and linear vertex tints, Y up.
def export(flat):
 d=dict(asset=dict(version='2.0',generator='NCU Campus pavements and facilities'),scenes=[dict(nodes=[])],scene=0,nodes=[],meshes=[],materials=[],textures=[],images=[],accessors=[],bufferViews=[],samplers=[dict(wrapS=10497,wrapT=10497,minFilter=9987,magFilter=9729)])
 data=bytearray();materials={}
 def view(b):
  data.extend(b'\0'*(-len(data)%4));idx=len(d['bufferViews'])
  d['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(b)));data.extend(b);return idx
 def attr(a,typ,pos=False):
  row=dict(bufferView=view(a.tobytes()),count=len(a),componentType=5126,type=typ)
  if pos:row.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  d['accessors'].append(row);return len(d['accessors'])-1
 def material(k):
  if k in materials:return materials[k]
  i=len(materials);materials[k]=i
  pbr=dict(metallicFactor=1 if k in ('steel','bronze','rings')else 0,roughnessFactor={'steel':.28,'rings':.33,'bronze':.59,'pool':.27,'marble':.42,'chain':.52}.get(k,.88))
  m=dict(name='NCU-Site-'+k,doubleSided=True,pbrMetallicRoughness=pbr)
  if k!='plain':
   t=len(d['textures']);png=(TEX/(k+'.png')).exists();img=TEX/(k+('.png' if png else '.jpg'))
   d['images'].append(dict(name=k,bufferView=view(img.read_bytes()),mimeType='image/png'if png else 'image/jpeg'))
   d['textures'].append(dict(source=t,sampler=0))
   pbr.update(baseColorTexture=dict(index=t))
   if k=='rings':m.update(alphaMode='MASK',alphaCutoff=.39)
   elif png:m.update(alphaMode='BLEND')
  d['materials'].append(m)
  return i
 sums={}
 for st in ['ground','sports','objects','aprons']:
  with np.load(out/(st+'.npz')) as npz:
   for label in npz.files:
    section,k=label.split('__')
    if flat and st=='aprons' and section!='court11':continue
    a=npz[label]
    pos=a[:,[0,3 if flat else 2,1]].astype('f');pos[:,2]*=-1
    f=pos.reshape(-1,3,3);norm=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]);lens=np.linalg.norm(norm,axis=1)
    ok=lens>1.e-8;norm=norm[ok]/lens[ok,None]
    p=f[ok].reshape(-1,3);a=a[np.repeat(ok,3)]
    if not len(a):continue
    assert np.isfinite(a).all()
    rgb=a[:,6:]/255;rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    attrs=dict(POSITION=attr(p,'VEC3',True),NORMAL=attr(np.repeat(norm,3,axis=0),'VEC3'),TEXCOORD_0=attr(a[:,4:6].astype('f'),'VEC2'),COLOR_0=attr(rgb.astype('f'),'VEC3'))
    name='GEO-Site-'+label
    d['scenes'][0]['nodes'].append(len(d['nodes']));d['nodes'].append(dict(mesh=len(d['meshes']),name=name))
    d['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,material=material(k))]))
    sums[label]=len(p)//3
 data.extend(b'\0'*(-len(data)%4));d['buffers']=[dict(byteLength=len(data))]
 j=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
 target=out/('flat.glb' if flat else 'grounds.glb')
 target.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(data)+len(j)+28,len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
 print(target,len(sums),sum(sums.values()),len(data),flush=True)
 (out/(target.stem+'.json')).write_text(json.dumps(sums,ensure_ascii=False,indent=2),'utf8')
export(False)
export(True)
