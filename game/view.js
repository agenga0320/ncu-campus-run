// 鳥瞰、前往館舍、滑鼠／觸控／鍵盤操作、右上地圖
function overview(v){over=v;if(OC)OC.enabled=v;if(v){let g=ground(160,43);OC.target.set(160,g,-43);C.position.set(160,g+Math.max(950,1500/C.aspect),-43+40);OC.update()}document.body.classList.toggle('over',v);$('sky').textContent=v?'返回步行':'鳥瞰';$('aim').hidden=v;S.fog.density=v?.00012:.0026;R.shadowMap.enabled=!v;if(v&&document.pointerLockElement)document.exitPointerLock()}
function go(i){let [n,x,y,a,w,tx,ty,q,r]=D.signs[i];X=q;Y=r;if(!legal(X,Y)){search:for(let d=.5;d<45;d+=.5)for(let k=0;k<36;k++){let a=q+d*Math.cos(k*.17453),b=r+d*Math.sin(k*.17453);if(legal(a,b)){X=a;Y=b;break search}}}yaw=Math.atan2(tx-X,ty-Y);pitch=D.refined[n]??.12;overview(false);$('place').value=i;keys={};$('place').blur()}
$('place').add(new Option('選擇要前往的館舍',''),0);const HOME=Math.max(0,D.signs.findIndex(s=>s[0]==='依仁堂'));go(HOME);$('place').onchange=e=>{if(e.target.value!=='')go(+e.target.value)};$('sky').onclick=()=>overview(!over);
$('infox').onclick=()=>$('info').style.display='none';
$('look').onclick=()=>{overview(false);if(el.requestPointerLock)el.requestPointerLock();else alert('請在畫面上拖曳轉頭')};
document.onpointerlockchange=()=>$('look').classList.toggle('active',!!document.pointerLockElement);
function turn(dx,dy){if(over)return;yaw+=dx*.0035;pitch=Math.max(-1.33,Math.min(1.4,pitch-dy*.0035))}
// 鳥瞰：跟校園模型頁一樣用 OrbitControls（拖曳旋轉、滾輪／雙指縮放、右鍵／雙指平移），點一下地面就走到那個位置
const pts=new Map();
OC=new T.OrbitControls(C,el);OC.enabled=false;OC.enableDamping=true;OC.maxPolarAngle=Math.PI/3;OC.enableZoom=false;  // 最低俯角 30°，遠端才不會壓到地平線；縮放自己做（朝游標拉近）
OC.minDistance=30;OC.maxDistance=2500;
const ovDist=()=>C.position.distanceTo(OC.target);
function ovZoom(f){C.position.sub(OC.target).multiplyScalar(1/f).add(OC.target)}
function ovAt(cx,cy){let ray=new T.Raycaster();ray.setFromCamera({x:cx/innerWidth*2-1,y:1-cy/innerHeight*2},C);let h=OC.target.y,d=ray.ray.direction,o=ray.ray.origin;if(d.y>-1e-4)return null;let t=(h-o.y)/d.y;return [o.x+d.x*t,-(o.z+d.z*t)]}
// 朝螢幕上 (cx,cy) 指到的地面拉近 f 倍：那一點留在原處，旋轉中心也跟著移過去
function zoomAt(cx,cy,f){let d=ovDist(),nd=Math.min(OC.maxDistance,Math.max(OC.minDistance,d/f));f=d/nd;let p=ovAt(cx,cy);if(!p){ovZoom(f);return}
 let P=new T.Vector3(p[0],OC.target.y,-p[1]);C.position.sub(P).multiplyScalar(1/f).add(P);OC.target.sub(P).multiplyScalar(1/f).add(P)}
el.addEventListener('wheel',e=>{if(!over)return;e.preventDefault();zoomAt(e.clientX,e.clientY,Math.pow(1.0015,-e.deltaY*(e.deltaMode===1?33:1)))},{passive:false});
let pinch=null;  // 手機雙指：朝兩指中間拉近（平移仍由 OrbitControls 處理）
el.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId))return;pts.set(e.pointerId,[e.clientX,e.clientY]);if(!over||pts.size!==2){pinch=null;return}
 let [a,b]=[...pts.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch&&d>0)zoomAt((a[0]+b[0])/2,(a[1]+b[1])/2,d/pinch);pinch=d});
$('zin').onclick=()=>ovZoom(1.6);$('zout').onclick=()=>ovZoom(1/1.6);
// 鳥瞰拉近（距離 450 m 內）時，在建築物上標名稱（館舍招牌的位置）；畫面外、鏡頭背後的不畫
const ovSpans=D.signs.map(sg=>{let e=document.createElement('span');e.textContent=sg[0];$('ovlab').append(e);return e}),ovV=new T.Vector3();
function ovLabels(){let on=over&&ovDist()<450&&!document.body.classList.contains('menu');$('ovlab').style.display=on?'block':'none';if(!on)return;
 D.signs.forEach((sg,i)=>{ovV.set(sg[1],ground(sg[1],sg[2])+6,-sg[2]).project(C);let sx=(ovV.x+1)/2*innerWidth,sy=(1-ovV.y)/2*innerHeight,v=ovV.z<1&&sx>-80&&sx<innerWidth+80&&sy>-20&&sy<innerHeight+20,e=ovSpans[i];v=v&&!/^建築 \d+$/.test(sg[0]);e.style.display=v?'':'none';if(v){e.style.left=sx+'px';e.style.top=sy+'px'}})}
function jumpTo(x,y){for(let r=0;r<45;r+=2)for(let k=0;k<24;k++){let a=x+r*Math.cos(k*.262),b=y+r*Math.sin(k*.262);if(legal(a,b)){X=a;Y=b;$('place').value='';pitch=.03;overview(false);return true}}return false}
el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY];pts.set(e.pointerId,[e.clientX,e.clientY]);pinch=null};
el.addEventListener('pointerup',e=>{pts.delete(e.pointerId);pinch=null});  // 鳥瞰時點畫面不跳轉，只有右上小地圖可以
el.addEventListener('pointercancel',e=>{pts.delete(e.pointerId);pinch=null});
el.onpointermove=e=>{if(document.pointerLockElement)return;if(drag){turn(drag[0]-e.clientX,drag[1]-e.clientY);drag=[e.clientX,e.clientY]}};
document.addEventListener('mousemove',e=>{if(document.pointerLockElement)turn(e.movementX,e.movementY)});
el.onlostpointercapture=()=>drag=null;
onkeydown=e=>{if(e.target.tagName==='SELECT')return;if(e.code==='KeyE'&&!e.repeat)push();if(e.code.startsWith('Arrow')||e.code==='Space')e.preventDefault();keys[e.code]=true};onkeyup=e=>keys[e.code]=false;onblur=()=>{keys={};drag=null};
// 手機的「跑」是開關，預設開著；鍵盤空白鍵仍是按住才跑
let padRun=true;const touchUI=matchMedia('(max-width:950px),(pointer:coarse)');$('runbtn').onpointerdown=e=>{e.preventDefault();padRun=!padRun;$('runbtn').classList.toggle('on',padRun);$('runbtn').setAttribute('aria-pressed',padRun)};
// 手機「前進」是開關（預設關）：開著就一直往前，拖曳畫面轉方向；pointerdown 才能和推、跑同時用
let padFwd=false;$('fwdbtn').onpointerdown=e=>{e.preventDefault();padFwd=!padFwd;$('fwdbtn').classList.toggle('on',padFwd);$('fwdbtn').setAttribute('aria-pressed',padFwd)};
const map=$('map'),ctx=map.getContext('2d'),base=document.createElement('canvas');base.width=456;base.height=310;const m=base.getContext('2d'),mx=x=>228+(x-160)*.25,my=y=>155-(y-44)*.25;
function draw(p,c,stroke=false){m.beginPath();p.forEach(([x,y])=>m.lineTo(mx(x),my(y)));m.fillStyle=m.strokeStyle=c;if(stroke){m.lineWidth=2;m.stroke()}else m.fill()}
m.fillStyle='#e5ede7';m.fillRect(0,0,456,310);D.boundary.forEach(p=>draw(p,'#b3ca9c'));D.paths.forEach(p=>draw(p,'#fcfcf1',true));D.water.forEach(([e,...h])=>{draw(e,'#529ea6');h.forEach(p=>draw(p,'#b3ca9c'))});D.collision.forEach(g=>draw(g.p,'#71877c'));
// 路跑：右上「地圖」按鈕打開放大的俯瞰地圖（有路線和自己的位置），點地圖關閉
{const b=document.createElement('button');b.id='mapbtn';b.textContent='地圖';document.body.append(b);b.onclick=()=>document.body.classList.add('bigmap')}
for(const {center:[x,y]} of D.youBike?.stations||[]){
 m.fillStyle='#ffbd12';m.strokeStyle='#fff';m.lineWidth=1.6;m.beginPath();m.arc(mx(x),my(y),7,0,Math.PI*2);m.fill();m.stroke();
 m.font='bold 11px Arial';m.textAlign='center';m.fillStyle='#173c33';m.fillText('U',mx(x),my(y)+4);
}
for(const {center:[x,y]} of D.oloo?.stations||[]){
 m.fillStyle='#1d9e8f';m.strokeStyle='#fff';m.lineWidth=1.6;m.beginPath();m.arc(mx(x),my(y),6,0,Math.PI*2);m.fill();m.stroke();
 m.font='bold 10px Arial';m.textAlign='center';m.fillStyle='#fff';m.fillText('o',mx(x),my(y)+3);
}
map.onclick=e=>{if(runMode)return document.body.classList.remove('bigmap');let b=map.getBoundingClientRect();
 for(const {center:[x,y],name} of D.youBike?.stations||[]){
  if(Math.hypot((e.clientX-b.left)*456/b.width-mx(x),(e.clientY-b.top)*310/b.height-my(y))<9){
   document.body.classList.remove('bigmap');go(D.signs.findIndex(s=>s[0]==='YouBike｜'+name));return;
  }
 }
 for(const {center:[x,y],name} of D.oloo?.stations||[]){
  if(Math.hypot((e.clientX-b.left)*456/b.width-mx(x),(e.clientY-b.top)*310/b.height-my(y))<8){
   document.body.classList.remove('bigmap');go(D.signs.findIndex(s=>s[0]==='oloo｜'+name));return;
  }
 }
 jumpTo(((e.clientX-b.left)*456/b.width-228)/.25+160,(155-(e.clientY-b.top)*310/b.height)/.25+44)};
