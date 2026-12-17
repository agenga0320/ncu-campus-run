# Texture the sloping paving, stone caps and glazed tiles of the split-level courtyard.
section='court11'
kinds={'D9D7D0':('granite','FFFFFF'),'C5C6C3':('tiles','E9EAED'),'CCB59D':('pavers','FFFFF0'),
       '887068':('side','C09FA0'),'8C8580':('side','CCCBCA'),'756B66':('tiles','88847E'),
       '585251':('tiles','646064'),'4E4948':('granite','585257'),'514E4D':('block','8B8586'),
       'C9C9C2':('granite','F6F7FA'),'B9C6CA':('steel','FFFFFF'),'BAB7AE':('side','FFFCF6')}
def court_material(c):return kinds.get(c,('plain',c))
court=G['40']
for c,*pts in court['f']:
    k,tint=court_material(c)
    axis=None
    if c in ('585251','756B66') and min(v[0] for v in pts)>286 and min(v[1] for v in pts)<-249:
        axis=(5.2/hypot(5.2,5),5/hypot(5.2,5))
    face(k,pts,tint,axis)
for c,x,y,z,l,b,h,a in court['b']:
    k,tint=court_material(c)
    cube(k,x,y,z,l,b,h,tint,a)
for c,x,y,z,a,b,h in court['s']:
    ball('plain',x,y,z,a,b,h,c,n=9)
# In the flat overview the model's wall base sits at .30. Taper the north
# approach back to the arcade without changing the building-side elevations.
for (section_name,k),verts in mesh.items():
    if section_name!='court11':continue
    for i,(x,y,z,flat,*uv) in enumerate(verts):
        blend=max(0,min(1,(-y-239.08)/6.5))
        flat=.30+z-24.5-(1-blend)*(H(x,-239.08)-24.5)
        verts[i]=(x,y,z,flat,*uv)
# Seal the outside faces below the ramp landing and the eastern grass seam.
# In the flat overview the grass remains at .30 all the way to the wall.
section='court11'
for c,*pts in court['f'][:court['walkCount']]:
    for a,b in zip(pts,pts[1:]+pts[:1]):
        east=abs(a[0]-300.9)<.0001 and abs(b[0]-300.9)<.0001 and max(a[1],b[1])<=-239.08
        west=abs(a[0]-272.62)<.0001 and abs(b[0]-272.62)<.0001 and max(a[1],b[1])<=-257.16
        if not (east or west):continue
        edge_points=[[*a[:2],24.1],[*b[:2],24.1],b,a]
        face('block',edge_points,'E2DEDC',ref=24.5)
        for i in range(-6,0):
            x,y,z,flat,*uv=mesh[section,'block'][i]
            blend=max(0,min(1,(-y-239.08)/6.5))
            mesh[section,'block'][i]=(x,y,z,flat-(1-blend)*(H(x,-239.08)-24.5),*uv)

