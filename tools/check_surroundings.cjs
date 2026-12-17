// Run from NCU-Campus: node tools/check_surroundings.cjs <model key> [...]
//
// Exercise the same collision and floor queries as Walk on the actual path
// centrelines. A pass still requires visual checks of the rendered geometry.
// No browser dependency. Read the paving triangles directly from grounds.glb.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const read = name => fs.readFileSync(path.join(root, name));
const D = JSON.parse(read('data/walk114.json'));
const models = JSON.parse(read('data/models.json')).models;
const core = read('game/core.js').toString();
const keys = [...new Set(process.argv.slice(2))];
if (!keys.length) throw Error('請指定 data/models.json 的模型代號，可一次檢查多棟');

function paving() {
  const b = read('data/grounds.glb');
  const n = b.readUInt32LE(12);
  const d = JSON.parse(b.subarray(20,20+n));
  const children = [];
  for (const o of d.nodes) {
    if (!/^GEO-Site-(paving|courts|diamond|athletics)__/.test(o.name)) continue;
    for (const p of d.meshes[o.mesh].primitives) {
      const a = d.accessors[p.attributes.POSITION], v = d.bufferViews[a.bufferView];
      if (a.componentType !== 5126 || v.byteStride || p.indices !== undefined || o.matrix || o.translation)
        throw Error('地坪格式改變，請更新讀取程式');
      const array = new Float32Array(b.buffer,b.byteOffset+n+28+(v.byteOffset||0)+(a.byteOffset||0),3*a.count);
      children.push({name:o.name,isMesh:true,geometry:{attributes:{position:{array}}}});
    }
  }
  if (!children.length) throw Error('無地坪資料');
  return {children};
}
function section(from,to) {
  const a=core.indexOf(from),b=core.indexOf(to,a+1);
  if(a<0||b<0) throw Error('game/core.js 已改版，請核對檢查範圍');
  return core.slice(a,b);
}
// Reuse the project's functions without starting the renderer or event loop.
const functions = section('const buildings=D.groups.filter','for(let [i,[n,x,y,a,w,tx,ty,q,r,z=0,hide]]')+
                  section('const cells=new Map()', 'let OC=null');
const {legal,ground,inside} = new Function('D','window',
  'const runMode=false;\n'+functions+'\nreturn {legal,ground,inside}')(D,{campusSurfaces:paving()});

function scan(key) {
  const model=models.find(o=>o.model===key);
  if(!model) throw Error('查無模型 '+key);
  const m=model.passage && model.passage.hash!==model.mesh.hash ? model.passage : model.mesh;
  const raw=read('data/models/'+m.file);
  const my=D.groups.find(g=>g.model===key);
  let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
  for(let i=0;i<m.nv;i++){
    const x=raw.readFloatLE(12*i),y=-raw.readFloatLE(12*i+8);
    x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=Math.max(y,y1);
  }
  const near=(x,y,r=6)=>x>=x0-r && x<=x1+r && y>=y0-r && y<=y1+r;
  const round=n=>Number(n.toFixed(2));
  const issues=new Map();
  function issue(kind,x,y) {
    if(!issues.has(kind))issues.set(kind,{count:0,first:[round(x),round(y)]});
    issues.get(kind).count++;
  }
  // A lateral band wide enough for two walkers. Also inspect narrower
  // paths in Walk as the source dataset does not specify every path width.
  let center=0,sides=0;
  const lines=[...D.paths.entries()];
  if(key==='male-dorm11' && D.dorm11Forecourt){
    // Manual entrance alignments for surfaces without OSM centerlines.
    const A=(x,y)=>[295.2+(5.2*x+5*(y-8.08))/Math.hypot(5.2,5),-257+(5*x-5.2*(y-8.08))/Math.hypot(5.2,5)];
    const routes=[
    ['主梯左',A(1.44,-5),A(1.44,7.3)],['主梯右',A(-1.44,-5),A(-1.44,7.3)],
    ['長廊', [249,-237.25],[319,-237.253],[339,-238.162],[340.71,-238.2]],
    ['正門接長廊',[285,-237.24],[285,-243.6],A(-1.44,-2)],
    ['西梯',[277.55,-237.24],[277.55,-259.2]],
    ['斜坡',[273.91,-240],[273.91,-258.37],[277.5,-258.37]],
    ['書店',[284.23,-244.9],[284.23,-260.36]],
    ['東側店面',[297.78,-244],[297.78,-252.1],[299.44,-252.1]],
    ['廣場橫向',[276.3,-244.33],[302.47,-244.33]],
    ['男七舍',[340.71,-238.2],[340.71,-238.8751]]];
    for(const [name,...coords] of routes)lines.push([name,coords]);
  }
  for (const [id,line] of lines) {
    for(let j=1;j<line.length;j++){
      const [x,y]=line[j-1],[u,v]=line[j],dx=u-x,dy=v-y,len=Math.hypot(dx,dy);
      if(!len||Math.max(x,u)<x0-6||Math.min(x,u)>x1+6||Math.max(y,v)<y0-6||Math.min(y,v)>y1+6)continue;
      const steps=Math.ceil(len/.1);
      for(const offset of [0,-.6,.6]){
        let last;
        for(let i=0;i<=steps;i++){
          const a=x+dx*i/steps-dy*offset/len,b=y+dy*i/steps+dx*offset/len;
          if(!near(a,b))continue;
          if(offset) sides++; else center++;
          if(!legal(a,b)){
            issue('路線 '+id+' '+(offset?'側邊 '+offset:'中心')+' 碰撞',a,b);
            last=undefined;
            continue;
          }
          const z=ground(a,b);
          if(!Number.isFinite(z)||Math.abs(z-last)>.22)issue('路線 '+id+' 地面落差',a,b);
          last=z;
        }
      }
    }
  }
  const stops=D.signs.filter(s=>near(s[7],s[8],15)||near(s[5],s[6]));
  for(const [name,,,,,,,x,y] of stops)if(!legal(x,y))issue('導覽落點 '+name,x,y);
  const neighbors=D.groups.filter(g=>g.id && g!==my && g.p?.some(([x,y])=>near(x,y,12)));
  const posts=D.posts.filter(([x,y])=>near(x,y));
  if(my?.p?.length){
    const contains=(x,y)=>inside(x,y,my.p)&&!my.holes?.some(h=>inside(x,y,h));
    for(const [x,y] of posts) if(contains(x,y))issue('輪廓內有樹木、家具或立柱',x,y);
    for(const g of neighbors){
      const hit=g.p.find(([x,y])=>contains(x,y)) ||
        my.p.find(([x,y])=>inside(x,y,g.p)&&!g.holes?.some(h=>inside(x,y,h)));
      if(hit)issue('輪廓交疊待查 '+g.n,...hit);
    }
  } else issue('沒有建築碰撞輪廓，須手查',x0,y0);
  console.log(model.group,'中心',center,'側邊',sides,'附近設施',posts.length,'導覽點',stops.length);
  console.log('鄰棟',neighbors.map(g=>g.n).join('、')||'另查校園圖');
  for(const [kind,v] of issues)console.log(kind,v.count,'處，首個座標',v.first);
  if(!center)console.log('範圍內沒有已標示的步道，須另查入口動線');
  return issues.size>0||!center;
}
let review=false;
for(const key of keys) if(scan(key)) review=true;
console.log(review?'有待查項目，請核對實機畫面及通行範圍':'抽樣通過。仍須在漫遊版核對模型、鄰棟、地面與出入口。');
if(review)process.exitCode=1;

