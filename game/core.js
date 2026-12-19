// 場景、校園模型、地形高度、館舍招牌、碰撞判定、共用狀態
const D=window.CAMPUS,T=THREE,$=id=>document.getElementById(id),S=new T.Scene(),C=new T.PerspectiveCamera(70,1,.08,3500),R=new T.WebGLRenderer({antialias:true}),el=R.domElement;
el.id='world';document.body.prepend(el);R.setPixelRatio(Math.min(devicePixelRatio,1.5));R.outputEncoding=T.sRGBEncoding;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
S.background=new T.Color(0xc9e4f1);S.fog=new T.FogExp2(0xd9e8ec,.0026);
let sun=new T.DirectionalLight(0xfff1d9,0.88);S.add(sun,sun.target,new T.HemisphereLight(0xfffaff,0xb7b99f,.82));sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-78,right:78,bottom:-78,top:78,near:1,far:380});sun.shadow.normalBias=.045;sun.shadow.bias=-.00025;
const cube=new T.BoxGeometry(),orb=new T.IcosahedronGeometry(1,1),mat=new T.MeshLambertMaterial({side:T.DoubleSide}),mix=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}),dummy=new T.Object3D(),palette={},color=c=>palette[c]??(palette[c]=new T.Color('#'+c).convertSRGBToLinear());
const groves=[];let treesOn=true;
$('grove').onclick=()=>{treesOn=!treesOn;for(const [mesh,idx] of groves){for(let [i,matrix] of idx)mesh.setMatrixAt(i,treesOn?matrix:new T.Matrix4().makeScale(0,0,0));mesh.instanceMatrix.needsUpdate=true}$('grove').textContent=treesOn?'隱藏樹木':'顯示樹木'};
// 建築模型：data/models.json 列出每棟的模型檔（tools/sync_models.py 從 taiwan-buildings-3d 換算產生），各自載入，載到就放進場景
// .bin 格式：頂點 float32×3（three.js 座標）、三角形索引（uint16，頂點超過 65535 用 uint32）、每個三角面的顏色編號 uint8
const campusMeshes=new Map();
function modelMesh(buf,m,palette,hide,recolor={}){  // recolor：把某些顏色換掉（例如穿堂把底座顯示成天花板）
 palette=palette.map(c=>recolor[c]||c);hide=hide.filter(c=>!recolor[c]);
 const xyz=new Float32Array(buf,0,m.nv*3),idx=new (m.big?Uint32Array:Uint16Array)(buf,m.nv*12,m.nt*3),cols=new Uint8Array(buf,m.nv*12+m.nt*3*(m.big?4:2),m.nt),pal=palette.map(color);
 const positions=new Float32Array(m.nt*9),colors=new Float32Array(m.nt*9);
 for(let i=0;i<m.nt*3;i++){let j=idx[i]*3,t=i*3,c=pal[cols[Math.floor(i/3)]];positions[t]=xyz[j];positions[t+1]=xyz[j+1];positions[t+2]=xyz[j+2];colors[t]=c.r;colors[t+1]=c.g;colors[t+2]=c.b}
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(positions,3));geo.setAttribute('color',new T.BufferAttribute(colors,3));geo.computeVertexNormals();
 if(hide.length){  // 列印底座等不畫的顏色
  const skip=palette.map(c=>hide.includes(c)),index=new (m.nt*3>65535?Uint32Array:Uint16Array)(m.nt*3);let t=0;
  for(let k=0;k<m.nt;k++)if(!skip[cols[k]]){index[t++]=3*k;index[t++]=3*k+1;index[t++]=3*k+2}
  geo.setIndex(new T.BufferAttribute(index.subarray(0,t),1))}
 const obj=new T.Mesh(geo,mix);obj.castShadow=obj.receiveShadow=true;S.add(obj);return obj}
const loadBin=m=>fetch('../data/models/'+m.file+'?v='+m.hash).then(r=>{if(!r.ok)throw Error(m.file+' '+r.status);return r.arrayBuffer()});
// 有 passage（一樓挖空的穿堂版）的建築固定用穿堂版
for(const e of window.MODELS.models){const p=e.passage&&e.passage.hash!==e.mesh.hash?e.passage:null;
 loadBin(p||e.mesh).then(b=>{const o=p?modelMesh(b,p,p.palette||e.palette,[]):modelMesh(b,e.mesh,e.palette,e.hide,e.recolor);o.name=e.group;o.position.y=D.terrainFit?.[e.model]??0;campusMeshes.set(e.model,o)}).catch(err=>console.error('模型載入失敗',e.model,err))}
// YouBike and oloo components share meshes across their sites.
for(const G of [D.youBike,D.oloo])if(G?.parts)for(const [key,faces] of Object.entries(G.parts)){
 const items=G.stations.flatMap(st=>st.items).filter(item=>item[0]===key);
 const v=[],rgb=[];
 for(const [hex,...points] of faces){
  const col=color(hex);
  for(let j=1;j<points.length-1;j++)for(const [x,y,z] of [points[0],points[j],points[j+1]]){
   v.push(x,z,-y);rgb.push(col.r,col.g,col.b);
  }
 }
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(v,3));
 geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));geo.computeVertexNormals();
 const inst=new T.InstancedMesh(geo,mix,items.length);inst.name=(G===D.oloo?'oloo ':'YouBike ')+key;
 items.forEach(([,x,y,z,a],j)=>{const m=new T.Matrix4().makeRotationY(a);m.setPosition(x,z,-y);inst.setMatrixAt(j,m)});
 inst.castShadow=G===D.oloo;inst.receiveShadow=true;inst.frustumCulled=false;S.add(inst);
}
// Textured terrain and fixtures share a glTF with the Blender version. Retain
// the terrain triangles for collision/height queries and as an offline fallback.
const siteKinds=new Set(['01','02','02b','05','06','10','11','12','14','22','29','33','40','43','44','46']);

function installCampusSurfaces(root){

 const faces=['#c8dbe2','#b0c7d3','#ecf7ff','#788167','#d7e4e8','#c4d5dc'].map((t,i)=>{
  const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');
  let grad=g.createLinearGradient(0,0,0,64);
  if(i===2||i===3){grad.addColorStop(0,t);grad.addColorStop(1,t)}
  else{grad.addColorStop(0,'#eef6fc');grad.addColorStop(.48,t);grad.addColorStop(.51,'#687768');grad.addColorStop(.69,'#85887d');grad.addColorStop(1,'#636d54')}
  g.fillStyle=grad;g.fillRect(0,0,64,64);return c
 });
 const env=new T.CubeTexture(faces);env.encoding=T.sRGBEncoding;env.needsUpdate=true;
 const af=Math.min(8,R.capabilities.getMaxAnisotropy());
 root.traverse(o=>{if(!o.isMesh)return;
  const m=o.material,tag=m.name.replace('NCU-Site-','');
  if(m.transparent){m.depthWrite=false;m.alphaTest=.009}
  if(m.map){m.map.anisotropy=af;m.map.needsUpdate=true}
  if(m.metalness===1){m.envMap=env;m.envMapIntensity=.85}
  if(o.name==='GEO-Site-turtleWater__plain'){
   // Isolate the pool from the many other meshes using the same plain material.
   const pond=o.material=m.clone(),clock={value:0};
   pond.roughness=.27;
   pond.customProgramCacheKey=()=> 'ncu-pond-1';
   pond.onBeforeCompile=shader=>{
    shader.uniforms.pondTime=clock;
    shader.vertexShader='varying vec3 pondWorld;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\npondWorld=position;');
    shader.fragmentShader=`varying vec3 pondWorld; uniform float pondTime;
     float ncuHash(vec2 p){
      vec3 a=fract(p.xyx*vec3(.1031,.11369,.13787));
      a+=dot(a,a.yzx+19.19);
      return fract((a.x+a.y)*a.z);
     }
     float ncuRipple(vec2 p){
      vec2 i=floor(p),u=fract(p);
      u=u*u*(3.-2.*u);
      return mix(mix(ncuHash(i),ncuHash(i+vec2(1,0)),u.x),mix(ncuHash(i+vec2(0,1)),ncuHash(i+vec2(1,1)),u.x),u.y);
     }
     `+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
     vec2 p=pondWorld.xz-vec2(332.84,-279.84);
     float t=pondTime;
     float d=length(vec2(max(0.,abs(p.x)-7.9),p.y-.033*p.x));
     float r=min(length(p-vec2(7.92,.26)),length(p+vec2(7.95,.26)));
     vec2 flow=vec2(.34*t,-.57*t);
     float h=ncuRipple(p*vec2(4.,18.)+flow);
     h+=.56*ncuRipple(p*vec2(9.,37.)-flow*1.44);
     h+=.22*ncuRipple(p*vec2(1.63,6.4)+flow*.6)-.89;
     h+=.047*sin(24.*r-1.7*t);
     vec3 v=normalize(cameraPosition-pondWorld);
     float f=pow(max(1.-abs(v.y),0.),3.);
     float glow=smoothstep(.45,.80,h)*.36;
     float shade=ncuRipple(vec2(p.y*.59+p.x*.24+h*.44,p.x*.082+.21*h));
     vec3 sky=mix(vec3(.068,.137,.065),vec3(.52,.665,.76),smoothstep(.16,.95,shade+h*.53));
     vec3 base=mix(vec3(.074,.12,.036),vec3(.226,.286,.11),.38+.27*h+.19*cos(p.x*.43+p.y*.51));
     base*=.54+.47*smoothstep(.88,2.39,r);
     base*=1.-.30*smoothstep(7.,7.61,d);
     diffuseColor.rgb=mix(base,sky,f*.42+.065)+glow*(.12+.39*f);
    `);
   };
   o.onBeforeRender=()=>{clock.value=performance.now()*.001};
  }


  o.receiveShadow=true;
  o.castShadow=/turtleGarden|turtleRocks|turtleCoping|walls|court11|art-|diamond|courts|athletics|timber/.test(o.name)&&!['rubber','plain','meadow','dust'].includes(tag);
  if(['asphalt','side','wall','lawn','meadow','promenade','pavers','clay','granite','stone'].includes(tag)){
   m.onBeforeCompile=shader=>{shader.vertexShader='varying vec3 sitePosition;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nsitePosition=position;');
    shader.fragmentShader='varying vec3 sitePosition;\n'+shader.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
     vec3 p=sitePosition;
     float patina=sin(p.x*.59+sin(p.z*.34))*cos(p.z*.61-p.y*.22)+.55*sin(p.z*.84+p.x*1.27)*sin(p.x*.41+p.y*1.4);
     diffuseColor.rgb*=1.+patina*.029;
    `)}
  }
 });
 S.add(root);window.campusSurfaces=root;
}
for(const source of D.groups){
 const kind=source.n.split(' ')[0];
 let g=source;
 if(window.siteGLTF && siteKinds.has(kind)){
  if(kind==='40'&&D.dorm11Forecourt)continue;
  if(!['01','22','33','40','46'].includes(kind))continue;
  g={...source,f:[]}; // keep separate trees, planters and columns
 }

 const pos=[],rgb=[];
 for(let [c,...p] of g.f){let col=color(c);for(let k=1;k<p.length-1;k++)for(let [x,y,z] of [p[0],p[k],p[k+1]]){pos.push(x,z,-y);rgb.push(col.r,col.g,col.b)}}
 if(pos.length){let geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));geo.computeVertexNormals();let o=new T.Mesh(geo,mix);o.castShadow=!!g.id;o.receiveShadow=true;S.add(o)}
 for(let [arr,shape] of [[g.b,cube],[g.s,orb]])if(arr.length){let m=new T.InstancedMesh(shape,mat,arr.length);arr.forEach(([c,x,y,z,w,l,h,a=0],i)=>{dummy.position.set(x,z,-y);dummy.scale.set(w,h,l);dummy.rotation.set(0,a,0);dummy.updateMatrix();m.setMatrixAt(i,dummy.matrix);m.setColorAt(i,color(c))});if(g.n.startsWith('03 ')){let list=[];arr.forEach(([c,x,y,z,w,l,h],i)=>{if(shape===orb||(h>1.8&&w>.3)){let v=new T.Matrix4();m.getMatrixAt(i,v);list.push([i,v])}});groves.push([m,list])}m.receiveShadow=true;m.castShadow=true;m.frustumCulled=false;S.add(m)}
}
if(window.siteGLTF)installCampusSurfaces(window.siteGLTF.scene);
const buildings=D.groups.filter(g=>g.id);
// The DEM is below road paving, the athletics track, and the wooden lake bridges.
// Interpolate the actual walking surface, without treating walls or overhead spans as floors.
const floorBins = new Map(), cutFloors = new Map();
function indexFloorTriangle(a,b,c,bins=floorBins){
    const u=b[0]-a[0],v=b[1]-a[1],s=c[0]-a[0],t=c[1]-a[1],det=u*t-v*s;
    if(Math.abs(det)<1e-8)return;
    const tri=[a,t/det,-s/det,-v/det,u/det,b[2]-a[2],c[2]-a[2]];
    const lastX=Math.floor(Math.max(a[0],b[0],c[0])/8),lastY=Math.floor(Math.max(a[1],b[1],c[1])/8);
    for(let ix=Math.floor(Math.min(a[0],b[0],c[0])/8);ix<=lastX;ix++)
     for(let iy=Math.floor(Math.min(a[1],b[1],c[1])/8);iy<=lastY;iy++){
      const key=ix+10000*iy;
      if(!bins.has(key))bins.set(key,[]);
      bins.get(key).push(tri);
     }
}
function indexWalkingSurfaces(){
 // Treads and the sloping landing share vertices with the 3MF model.
 for(const [a,b,c,d] of [...(D.dorm9B1?.walk||[]),...(D.youYiDeck?.walk||[]),...(D.auditoriumDeck?.walk||[]),...(D.yirenDeck?.walk||[]),...(D.dorm5Steps?.walk||[])]){
  indexFloorTriangle(a,b,c);indexFloorTriangle(a,c,d);
 }
 if(window.campusSurfaces)for(const obj of window.campusSurfaces.children){
  if(!obj.isMesh||!/^GEO-Site-(paving|athletics|courts|diamond)__/.test(obj.name))continue;
  const a=obj.geometry.attributes.position.array;
  for(let i=0;i<a.length;i+=9){
   const points=[];
   for(let j=i;j<i+9;j+=3)points.push([a[j],-a[j+2],a[j+1]]);
   if(points.every(([x,y,z])=>Math.abs(z-terrainHeight(x,y))<.164))indexFloorTriangle(...points);
  }
 }
 for(const group of D.groups){
  const kind=group.n.split(' ')[0];
  if(kind==='40'&&group.walkCount){
   // The lower shops and their stairs replace the original grass surface.
   for(const [,a,...rest] of group.f.slice(0,group.walkCount)){
    for(let i=1;i<rest.length;i++)indexFloorTriangle(a,rest[i-1],rest[i],cutFloors);
   }
   continue;
  }
  if(!['01','02','02b','22','29','46','64'].includes(kind))continue;
  if(window.campusSurfaces&&['02','29'].includes(kind))continue;
  for(const [color,a,...others] of group.f){
   if(kind==='01'&&!['639c92','fffae1','5483a4','e7efed','a4a497','7eac68'].includes(color))continue;
   if(kind==='46'&&color==='8F8273')continue;
   if(kind==='22'&&!['C6BBAB','BEB5A7'].includes(color))continue;
   for(let i=1;i<others.length;i++){
    indexFloorTriangle(a,others[i-1],others[i]);
   }
  }
 }
}
const Gd=D.dem;
indexWalkingSurfaces();
function walkingHeight(x,y){
 const key=Math.floor(x/8)+10000*Math.floor(y/8);
 if(cutFloors.has(key)){
  const z=sampleFloor(x,y,cutFloors.get(key),-Infinity);
  if(Number.isFinite(z))return z;
 }
 return sampleFloor(x,y,floorBins.get(key),terrainHeight(x,y));
}
function sampleFloor(x,y,tris,h){
 if(tris)for(const [a,u,v,s,t,dz,ez] of tris){
  const dx=x-a[0],dy=y-a[1],b=u*dx+v*dy,c=s*dx+t*dy;
  if(b>=-1e-7&&c>=-1e-7&&b+c<=1.0000001)h=Math.max(h,a[2]+b*dz+c*ez);
 }
 return h;
}


// The hall has a walkable gallery above its ground-floor doors. Only a
// continuous ascent from a stair foot transfers the player to the upper deck.
const hallDeck=D.auditoriumDeck;
let hallUpper=false;
function hallLocal(x,y){
 const dx=x-hallDeck.origin[0],dy=y-hallDeck.origin[1],c=Math.cos(hallDeck.angle),s=Math.sin(hallDeck.angle);
 return [Math.abs(dx*c+dy*s),dy*c-dx*s];
}
function hallFlight(u,v){return v>3.54&&v<5.97&&u>4.015&&u<=10.63}
function hallStep(x,y){
 if(!clear(x,y))return false;
 if(!hallDeck||x<360||x>385||y< -110||y> -69){hallUpper=false;return true}
 const [u,v]=hallLocal(x,y);
 if(hallFlight(u,v)){
  if(!hallUpper&&u<10.36)return false;
  hallUpper=true;return true;
 }
 if(hallUpper){
  if(u>10.63&&v>3.54&&v<5.97){hallUpper=false;return true}
  if(u>4.015||v<1.08+.051*u*u||v>7.69)return false;
  if(u>3.33&&(v<3.91||v>5.57))return false;
 }
 return true;
}
function hallHeight(x,y){
 const [u,v]=hallLocal(x,y);
 const step=hallFlight(u,v)?Math.ceil((10.63-u)/hallDeck.run):hallDeck.steps;
 return hallDeck.floor+Math.min(step,hallDeck.steps)*hallDeck.rise;
}

function ground(x,y){
 if(hallUpper&&x===X&&y===Y&&x>360&&x<385&&y> -110&&y< -69)return hallHeight(x,y);
 const terrain=walkingHeight(x,y), deck=D.hakkaDeck, lifts=D.terrainFit||{};
 const guest=lifts['osm-202805967']||0, xi=(lifts['osm-202805969']||0)+(D.xiDeckOffset||0);
 if(D.judeDeck && x>=372.45 && x<399.1 && y>=-163 && y<=-135.3){
  const {height,landings}=D.judeDeck;
  if(landings.some(p=>inside(x,y,p)))return Math.max(terrain,height);
  if(x>=372.48 && x<=376.38 && y>=-145.39 && y<=-140.06)
   return Math.max(terrain,height-.152*Math.max(0,11-Math.floor((x-372.48)/.325)));
  const [left,right,base,steps,rise,run]=D.judeDeck.southStair;
  if(x>=left && x<=right && y>=base && y<=base+steps*run)
   return Math.max(terrain,height-rise*Math.max(0,steps-1-Math.floor((y-base)/run)));
 }
 if(D.dorm13Deck && x>=406.86 && x<442 && y>-158 && y<-120){
  // The west door is on the uphill plaza. The north entry spans the slope below.
  if(x<=410.75 && y>=-157.29 && y<=-144.01)return Math.max(terrain,20.852);
  const [a,b,start,landing,end,top,foot]=D.dorm13Deck;
  if(x>=a && x<=b && y>=start && y<=end)
   return Math.max(terrain,top+(foot-top)*Math.max(0,(y-landing)/(end-landing)));
 }
 if(D.dorm12Steps && x>267 && x<318 && y>351 && y<361){
  // Building-local axes. Both entrances meet the same raised first floor.
  const [cx,cy,co,si,z]=D.dorm12Steps, u=(x-cx)*co+(y-cy)*si, v=(y-cy)*co-(x-cx)*si;
  let walk=terrain;
  for(const [l,r,j,k] of D.dorm12Apron||[]){
   if(u>=l && u<=r && v>=j && v<=k)walk=Math.max(walk,z+.04-.005*(v+7.8));
  }
  if(v<=-6.83){
   const r=Math.abs(u-1.77), d=-6.83-v;
   for(let k=4;k>=0;k--){
    const outer=6.43-.256*k, inner=4.86-.13*k, depth=3.27-.294*k;
    if(d<=depth && r<=outer-(outer-inner)*Math.max(0,(d-.42)/(depth-.42)))
     return Math.max(walk,z+.13*(k+1));
   }
  }
  if(u>=20.52 && u<=24.41 && v>=-8.56 && v<=-1.435){
   if(v>=-3.16)return Math.max(walk,z+.65);
   if(u>=22.96)return Math.max(walk,z+.65+.116*(v+3.16));
   if(v>=-4.96)return Math.max(walk,z+.13*Math.min(5,1+Math.floor((v+4.96)/.346)));
  }
  return walk;
 }
 if(D.guestSteps&&x>293&&x<321&&y>296&&y<304){
  const a=-.784*Math.PI/180, dx=x-299.255,dy=y-307.46,i=dx*Math.cos(a)+dy*Math.sin(a),j=4.3+dy*Math.cos(a)-dx*Math.sin(a);
  const base=18.56+guest;
  if(D.guestCloud && j>=-5.57 && j<=0 && i>=4.4){
   if(i<7.09 && j>=-3.71)return base+1.22;
   if(i>=18.6 && i<=20.73)return base+.652;
   if(i>=7.08 && i<18.6 && j>=-3.36)return base+1.22-.569*(i-7.08)/11.52;
   if(i>=9.74 && i<18.6 && j< -3.32)return Math.max(terrain,base+.066+.587*(i-9.74)/8.86);
  }
  if(Math.abs(i)<5.39 && j>=-5.54 && j<=0)return Math.max(terrain,base+1.22-.156*Math.max(0,Math.ceil((-2.7-j)/.399)));
 }
 if(D.xiArcade&&x>=222.6&&x<=264.9&&y>=279.4&&y<=325.08){
   if(D.xiFooting){
     const top=20.155+xi;
     if(x>=225&&x<=263.52&&y<282.57){
       const h=terrainHeight(x,279.4)+.048;
       return Math.max(terrain,h+(top-h)*(y-279.4)/3.17);
     }
     if(x>263.52&&y>=282.5&&y<=314.98){
       const h=terrainHeight(264.9,y)+.048;
       return Math.max(terrain,h+(top-h)*(264.9-x)/1.38);
     }
   }
   if(x>=225&&x<=263.52&&y<282.55)return Math.max(terrain,19.97+xi+.19*(y-279.4)/3.15);
   if(x>263.52&&y>=282.5&&y<=315)return Math.max(terrain,19.85+xi+.31*(264.9-x)/1.38);
   if((x>=225&&x<=263.52&&y>=282.55&&y<315)||(x<=257&&y>=297.53))return 20.16+xi;
 }
 if(x>=231&&x<=264&&y>=337&&y<356)for(const [a,b,c,d,j,k,z,l,r] of D.xiPlatforms||[]){
   if(x<a||x>d||y<j||y>k)continue;
   if(D.xiFooting&&x>=c)return Math.max(terrain+.09,z+(terrainHeight(d,y)+.09-z)*Math.max(0,(x-259)/(d-259)));
   return Math.max(terrain,x<b?l+(z-l)*(x-a)/(b-a):x>c?z+(r-z)*(x-c)/(d-c):z);
 }
 if(!deck || Math.abs(x-deck[0])>30 || Math.abs(y-deck[1])>23)return terrain;
 const [cx,cy,top,u,v]=deck, dx=x-cx,dy=y-cy, i=dx*u+dy*v,j=dy*u-dx*v;
 if(i<49.2||j>19.5||j< -20.9)return terrain;
 const step=Math.ceil(Math.max(0,i-61.6)/.88);
 return step<=3 ? Math.max(terrain,top-.17*step) : terrain;
}
function terrainHeight(x,y){let fx=(x-Gd.x0)/Gd.step,fy=(y-Gd.y0)/Gd.step,i=Math.min(Math.max(Math.floor(fx),0),Gd.nx-2),j=Math.min(Math.max(Math.floor(fy),0),Gd.ny-2);fx-=i;fy-=j;const h=(a,b)=>Gd.h[(j+b)*Gd.nx+i+a];return fx+fy<=1?h(0,0)+(h(1,0)-h(0,0))*fx+(h(0,1)-h(0,0))*fy:h(1,1)+(h(0,1)-h(1,1))*(1-fx)+(h(1,0)-h(1,1))*(1-fy)}
for(let [i,[n,x,y,a,w,tx,ty,q,r,z=0,hide]] of D.signs.entries()){
 if(!hide)$('place').add(new Option(n,i));if(D.originalNames.includes(n)||n.startsWith('建築 '))continue;
 let cv=document.createElement('canvas');cv.width=1024;cv.height=100;let ctx=cv.getContext('2d');ctx.fillStyle='#20463f';ctx.fillRect(0,0,1024,100);ctx.fillStyle='#fffbe8';ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='bold 68px Microsoft JhengHei, sans-serif';ctx.fillText(n,512,52,970);
 let t=new T.CanvasTexture(cv);t.encoding=T.sRGBEncoding;let sign=new T.Mesh(new T.PlaneGeometry(w+.45,.54),new T.MeshBasicMaterial({map:t}));sign.position.set(x,3.53+z,-y);sign.rotation.y=a;S.add(sign)
}
const cells=new Map(),idx=(x,y)=>Math.floor(x/8)+Math.floor(y/8)*10000;
function add(x,y,o){let k=idx(x,y);if(!cells.has(k))cells.set(k,[]);cells.get(k).push(o)}
function edge([x,y],[u,v],r){let dx=u-x,dy=v-y,l=dx*dx+dy*dy||1;for(let i=Math.floor((Math.min(x,u)-r)/8);i<=Math.floor((Math.max(x,u)+r)/8);i++)for(let j=Math.floor((Math.min(y,v)-r)/8);j<=Math.floor((Math.max(y,v)+r)/8);j++)add(i*8,j*8,[x,y,dx,dy,l,r])}
let rings=[...D.boundary,...D.water.flat(1),...D.collision.flatMap(g=>[g.p,...g.holes])];for(let p of rings)for(let i=1;i<p.length;i++)edge(p[i-1],p[i],.43);
for(let [x,y,r] of D.posts)edge([x,y],[x,y],r+.32);
for(let g of buildings)for(let [c,x,y,z,w,l,h,a] of g.b)if(h===3.35){edge([x,y],[x,y],.51)}
function clear(x,y){for(let [a,b,u,v,l,r] of cells.get(idx(x,y))||[]){let t=Math.max(0,Math.min(1,((x-a)*u+(y-b)*v)/l));if((x-a-u*t)**2+(y-b-v*t)**2<r*r)return false}
 if(runMode)for(const [gx,gy] of D.guards||[])if((x-gx)**2+(y-gy)**2<.62*.62)return false;return true}  // 警衛只在路跑時出現，碰撞也只在路跑時算
function inside(x,y,p){let f=false;for(let i=1;i<p.length;i++){let [a,b]=p[i-1],[u,v]=p[i];if((b>y)!=(v>y)&&x<(u-a)*(y-b)/(v-b)+a)f=!f}return f}
function legal(x,y){return !(hallDeck&&x>360&&x<385&&y> -110&&y< -69&&hallFlight(...hallLocal(x,y)))&&clear(x,y)&&D.boundary.some(p=>inside(x,y,p))&&!D.water.some(([e,...h])=>inside(x,y,e)&&!h.some(p=>inside(x,y,p)))&&!D.collision.some(g=>inside(x,y,g.p)&&!g.holes.some(p=>inside(x,y,p)))}
let OC=null,X,Y,yaw,pitch,over=false,keys={},drag=null,steps=0,runMode=false;
