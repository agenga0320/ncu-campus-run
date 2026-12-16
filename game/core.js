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
// YouBike components share meshes across the three sites.
if(D.youBike)for(const [key,faces] of Object.entries(D.youBike.parts)){
 const items=D.youBike.stations.flatMap(st=>st.items).filter(item=>item[0]===key);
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
 const inst=new T.InstancedMesh(geo,mix,items.length);inst.name='YouBike '+key;
 items.forEach(([,x,y,z,a],j)=>{const m=new T.Matrix4().makeRotationY(a);m.setPosition(x,z,-y);inst.setMatrixAt(j,m)});
 inst.receiveShadow=true;inst.frustumCulled=false;S.add(inst);
}
for(const g of D.groups){
 const pos=[],rgb=[];
 for(let [c,...p] of g.f){let col=color(c);for(let k=1;k<p.length-1;k++)for(let [x,y,z] of [p[0],p[k],p[k+1]]){pos.push(x,z,-y);rgb.push(col.r,col.g,col.b)}}
 if(pos.length){let geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));geo.computeVertexNormals();let o=new T.Mesh(geo,mix);o.castShadow=!!g.id;o.receiveShadow=true;S.add(o)}
 for(let [arr,shape] of [[g.b,cube],[g.s,orb]])if(arr.length){let m=new T.InstancedMesh(shape,mat,arr.length);arr.forEach(([c,x,y,z,w,l,h,a=0],i)=>{dummy.position.set(x,z,-y);dummy.scale.set(w,h,l);dummy.rotation.set(0,a,0);dummy.updateMatrix();m.setMatrixAt(i,dummy.matrix);m.setColorAt(i,color(c))});if(g.n.startsWith('03 ')){let list=[];arr.forEach(([c,x,y,z,w,l,h],i)=>{if(shape===orb||(h>1.8&&w>.3)){let v=new T.Matrix4();m.getMatrixAt(i,v);list.push([i,v])}});groves.push([m,list])}m.receiveShadow=true;m.castShadow=true;m.frustumCulled=false;S.add(m)}
}
const buildings=D.groups.filter(g=>g.id);
const Gd=D.dem;function ground(x,y){
 const terrain=terrainHeight(x,y), deck=D.hakkaDeck, lifts=D.terrainFit||{};
 const plaza=lifts['male-dorm11']||0, guest=lifts['osm-202805967']||0, dorm9=lifts['osm-202805783']||0, xi=lifts['osm-202805969']||0;
 if(D.dorm11Court && x>=274 && x<=301.86 && y>=-258.15 && y<=-235.65){
  const t=-239.2-y, h=terrainHeight(x,-239.2)+.065;
  if(t<=0)return terrain+.065;
  if(t>=11.8)return (26.025+plaza);
  if(x<284||x>296)return h+((26.025+plaza)-h)*t/11.8;
  return t<9.4?h+((25.275+plaza)-h)*t/9.4:25.4+plaza+.125*Math.floor((t-9.4)/.4);
 }
 if(D.dorm9Steps && y>=263.75 && y<270.48 && Math.abs(x-368.96+.23*(270.59-y))<=.84)
  return Math.max(terrain,16.81+dorm9-(270.59-y)*.155);
 if(D.dorm9Steps && x>=367.8 && x<370.58 && Math.abs(y-274)<3.52)
  return Math.max(terrain,16.8+dorm9-.155*Math.max(0,Math.ceil((369.75-x)/.325)));
 if(D.guestSteps&&x>294&&x<304&&y>297&&y<304){
  const a=-.784*Math.PI/180, dx=x-299.255,dy=y-307.46,i=dx*Math.cos(a)+dy*Math.sin(a),j=4.3+dy*Math.cos(a)-dx*Math.sin(a);
  if(Math.abs(i)<4.53 && j>=-5.54 && j<=0)return Math.max(terrain,19.78+guest-.156*Math.max(0,Math.ceil((-2.7-j)/.399)));
 }
 if(D.xiArcade&&x>=222.6&&x<=264.9&&y>=279.4&&y<=325.08){
   if(x>=225&&x<=263.52&&y<282.55)return Math.max(terrain,19.97+xi+.19*(y-279.4)/3.15);
   if(x>263.52&&y>=282.5&&y<=315)return Math.max(terrain,19.85+xi+.31*(264.9-x)/1.38);
   if((x>=225&&x<=263.52&&y>=282.55&&y<315)||(x<=257&&y>=297.53))return 20.16+xi;
 }
 if(x>=231&&x<=264&&y>=337&&y<356)for(const [a,b,c,d,j,k,z,l,r] of D.xiPlatforms||[]){
   if(x<a||x>d||y<j||y>k)continue;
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
function legal(x,y){return clear(x,y)&&D.boundary.some(p=>inside(x,y,p))&&!D.water.some(([e,...h])=>inside(x,y,e)&&!h.some(p=>inside(x,y,p)))&&!D.collision.some(g=>inside(x,y,g.p)&&!g.holes.some(p=>inside(x,y,p)))}
let OC=null,X,Y,yaw,pitch,over=false,keys={},drag=null,steps=0,runMode=false;
