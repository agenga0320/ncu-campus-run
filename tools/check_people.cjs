// Run with node tools/check_people.cjs. Use the game's Three.js build; no GPU required.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const T = require('../data/three.js');
const source = fs.readFileSync(path.join(__dirname, '../game/figure.js'), 'utf8');
const stop = source.indexOf('const guards=');
assert(stop > 0);
// The canvas is only used for badges and contact shadows. Check their rendering separately.
const ctx = {fillText(){}, fillRect(){}, createRadialGradient(){ return {addColorStop(){}} }};
const document = {createElement(){ return {getContext(){return ctx}} }};
const api = new Function('T','S','color','bikeCrank','document',
  source.slice(0,stop) + '\nreturn {figure,swing,pedal,tieShoes,hostPose,personDetail,releasePeople}');
const {figure,swing,pedal,tieShoes,hostPose,personDetail,releasePeople} =
  api(T,new T.Scene(),c=>new T.Color('#'+c).convertSRGBToLinear(),new T.Group(),document);

const roles = ['player','runner','pro','guard','marshal','staff','host','vice'];
const exemplars = roles.map((role,i)=>figure('2b6cb0','1f2a36','e8bd96','2a1d17',role,i));
for(const f of exemplars){
  const {geo,distant} = f.data;
  const a = geo.attributes, n = a.position.count;
  for(const k of ['position','normal','color','skinWeight']){
    assert(a[k].array.every(Number.isFinite), f.role+' '+k);
  }
  assert(a.skinIndex.array.every(i=>i<f.mesh.skeleton.bones.length));
  for(let i=0;i<n;i++){
    assert(Math.abs(a.skinWeight.getX(i)+a.skinWeight.getY(i)-1)<1e-5);
  }
  for(const g of [geo,distant]) assert(g.index.array.every(i=>i<n));
  assert(distant.index.count < geo.index.count/2);
  personDetail(f,35); assert.equal(f.mesh.geometry,distant);
  personDetail(f,1); assert.equal(f.mesh.geometry,geo);
}
const [f] = exemplars;
const point = (bone,...p) => bone.localToWorld(new T.Vector3(...p));
const errors = {pedal:0,grip:0,shoe:0,mic:0};
for(let i=0;i<120;i++){
  const t=i*Math.PI/60;
  for(const amp of [0,.45,.95]){
    swing(f,t,amp);f.g.updateMatrixWorld(true);
    const floor = Math.min(...f.feet.flatMap(b=>
      [[-.07,.002],[.10,.002],[.16,.015],[.185,.027]].map(([z,y])=>point(b,0,y-.09,z).y)));
    assert(floor>=-.003 && floor<.045,'foot height '+floor);
  }
  pedal(f,t);f.g.updateMatrixWorld(true);
  for(let k=0;k<2;k++){
    const foot=point(f.feet[k],0,-.09,.05), a=t+k*Math.PI;
    const hand=point(f.elbows[k],0,-.326,.008);
    errors.pedal=Math.max(errors.pedal,Math.hypot(foot.y-(.377+.155*Math.cos(a)),foot.z-(.15+.155*Math.sin(a))));
    errors.grip=Math.max(errors.grip,Math.hypot(hand.y-1.05,hand.z-.36));
  }
  tieShoes(f,t);f.g.updateMatrixWorld(true);
  const laces=point(f.feet[0],0,.008,.08);
  for(const b of f.elbows)errors.shoe=Math.max(errors.shoe,point(b,0,-.326,.008).distanceTo(laces));
  const host=exemplars.find(o=>o.role==='host');
  hostPose(host,t,true);host.g.updateMatrixWorld(true);
  errors.mic=Math.max(errors.mic,point(host.mic,0,.108,0).distanceTo(point(host.head,0,.05,.09)));
}
console.log('Maximum distances (m)',errors);
assert(errors.pedal<.015 && errors.grip<.05 && errors.shoe<.11 && errors.mic<.11);
for(const f of exemplars)releasePeople(f.g);
console.log('OK: 8 roles, 120 samples per motion, both geometry levels.');
