// 拱門、印章、開跑、小地圖、NPC 跑者、集章站
// 起終點充氣拱門（照片：校園路跑起跑），只在路跑模式出現。橫跨操場東側直道，字沿拱面排列、兩面都看得到
const arch=new T.Group();{const cx=-164.8,cy=40.0,g=ground(cx,cy),A=5,B=5.2,r=.75,red=new T.MeshLambertMaterial({color:color('d9262c')});
 const pts=[];for(let i=0;i<=40;i++){let f=Math.PI*i/40;pts.push(new T.Vector3(cx+A*Math.cos(f),g+B*Math.sin(f),-cy))}
 let tube=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),80,r,16),red);tube.castShadow=true;arch.add(tube);
 const txt='國立中央大學 全校師生校園路跑',n=txt.length;
 [...txt].forEach((ch,i)=>{if(ch===' ')return;let cv=document.createElement('canvas');cv.width=cv.height=128;let c=cv.getContext('2d');c.fillStyle='#fff';c.font='bold 104px Microsoft JhengHei, sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(ch,64,68);
  let t=new T.CanvasTexture(cv);t.encoding=T.sRGBEncoding;
  for(const side of[1,-1]){let f=Math.PI*(side>0?.86-.72*i/(n-1):.14+.72*i/(n-1)),nx=Math.cos(f)/A,ny=Math.sin(f)/B,
   m=new T.Mesh(new T.PlaneGeometry(.9,.9),new T.MeshBasicMaterial({map:t,transparent:true}));
   m.position.set(cx+A*Math.cos(f),g+B*Math.sin(f),-cy+side*(r+.02));m.rotation.set(0,side>0?0:Math.PI,Math.atan2(ny,side*nx)-Math.PI/2);arch.add(m)}})}
arch.visible=false;S.add(arch);
let rk=0,stamps=0,away=false,done=false,t0=0,lap=1,paused=false;
// 印章依序：第一次過正門 → 游泳池 → 第二次過正門；回到終點時集滿 3 個才完賽
const CK=[[417,-52,'正門'],[-247,205,'游泳池'],[417,-52,'正門']];  // 正門的章在門外圓環南端
function startRun(intro=false){let [x,y,ux,uy]=at(-16.5);X=x;Y=y;yaw=Math.atan2(ux,uy);face=Math.PI-yaw;pitch=.12;rk=0;stamps=0;lap=1;$('lap').textContent='1/2';away=done=false;t0=performance.now();resetNpcs();document.querySelectorAll('#cloth div').forEach(e=>e.classList.remove('got'));if(intro)cutStart();else{NPCS.forEach(n=>n.s+=n.v*5);toast('綁鞋帶慢了 5 秒，大家已經出發了！')}}
// 右下角小範圍地圖：黑底、道路白色、路線黃色，以玩家為中心、前進方向朝上，約 90 m 半徑
const rc=$('radar').getContext('2d');
function radar(){const k=1.2;rc.setTransform(1,0,0,1,0,0);rc.fillStyle='#000';rc.fillRect(0,0,220,220);rc.translate(110,110);rc.rotate(-yaw);rc.scale(k,-k);rc.translate(-X,-Y);rc.lineCap=rc.lineJoin='round';
 const line=(p,c,w,close)=>{rc.beginPath();p.forEach(([x,y])=>rc.lineTo(x,y));if(close)rc.closePath();rc.strokeStyle=c;rc.lineWidth=w/k;rc.stroke()};
 for(const p of D.paths)if(p.some(([x,y])=>Math.abs(x-X)<160&&Math.abs(y-Y)<160))line(p,'#fff',7);line(ROUTE,'#ffd400',4,true);
 for(const n of NPCS){rc.beginPath();rc.arc(n.x,n.y,5/k,0,7);rc.fillStyle=n.c;rc.strokeStyle='#fff';rc.lineWidth=1.5/k;rc.fill();rc.stroke()}
 rc.setTransform(1,0,0,1,110,110);rc.beginPath();rc.moveTo(0,-11);rc.lineTo(8,8);rc.lineTo(0,4);rc.lineTo(-8,8);rc.closePath();rc.fillStyle='#ff4d3d';rc.strokeStyle='#fff';rc.lineWidth=2;rc.fill();rc.stroke()}
// NPC 跑者：沿路線（RP）跑兩圈後停在終點，各自速度與左右偏移，不與玩家碰撞
// 路線物件：累積長度，at(s) 回傳距離 s 處的位置與方向
function course(P){const CL=[0];for(let i=1;i<=P.length;i++){let [a,b]=P[i-1],[c,e]=P[i%P.length];CL.push(CL[i-1]+Math.hypot(c-a,e-b))}return{P,CL,LEN:CL[P.length]}}
const MAIN=course(RP),CL=MAIN.CL,LEN=MAIN.LEN,SHORT=SHORTCUTS.map(course);
function at(s,r=MAIN){const {P,CL,LEN}=r;s=((s%LEN)+LEN)%LEN;let lo=0,hi=P.length;while(hi-lo>1){let m=(lo+hi)>>1;if(CL[m]<=s)lo=m;else hi=m}
 let [a,b]=P[lo],[c,e]=P[(lo+1)%P.length],t=(s-CL[lo])/((CL[lo+1]-CL[lo])||1),dx=c-a,dy=e-b,l=Math.hypot(dx,dy)||1;return[a+dx*t,b+dy*t,dx/l,dy/l]}
// NPC 30 人：6 人跟主角跑步一樣快（8 m/s）、12 人較快、8 人較慢、4 人較慢但抄捷徑（兩種捷徑各 2 人，仍會經過兩個集章點）。固定亂數種子，每次一樣
let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647,pick=a=>a[Math.floor(rnd()*a.length)];
const SHIRTS=['d9262c','f2b705','2f9e44','7048e8','f76707','e8e8e8','ff8fab','66d9e8','1c7ed6','e64980','82c91e','343a40'],SHORTS=['1f2a36','2d3a4a','111111','f4f4f0','24364a','c92a2a','495057'],SKIN=['f0c9a4','e0b48e','c99a72','d9a87e','e8bd96'],HAIR=['2a1d17','1b1b1b','3b2a20','111111','6b4226'];
const NPCS=[];for(let i=0;i<30;i++){let v,r=MAIN;if(i<6)v=8;else if(i<18)v=8.4+rnd()*1.2;else if(i<26)v=5+rnd()*2.6;else{v=5+rnd()*1.4;r=SHORT[i%2]}
 let sh=pick(SHIRTS);NPCS.push({cols:[sh,pick(SHORTS),pick(SKIN),pick(HAIR),'f4f4f0'].map(color),c:'#'+sh,v,r,off:0,s:0,ph:rnd()*6,x:0,y:0,stun:0})}
for(let i=NPCS.length-1;i>0;i--){let j=Math.floor(rnd()*(i+1));[NPCS[i],NPCS[j]]=[NPCS[j],NPCS[i]]}  // 打散，起跑隊形裡快慢混在一起
// 體保生 3 人：比最快的一般 NPC（9.6 m/s）還快，排在最前排；衣服前後印「體保生」
['10.4','10.8','11.2'].forEach((v,i)=>NPCS.unshift({cols:['0b7285','f4f4f0',['c99a72','e0b48e','d9a87e'][i],'111111','f4f4f0'].map(color),c:'#0b7285',v:+v,r:MAIN,off:0,s:0,ph:i*2,x:0,y:0,stun:0,tag:1}));
const tagTex=(()=>{let c=document.createElement('canvas');c.width=256;c.height=128;let g=c.getContext('2d');g.fillStyle='#fff';g.font='bold 72px sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText('體保生',128,68);let t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;return t})();
const tags=new T.Group(),tagGeo=new T.PlaneGeometry(.4,.2),tagMat=new T.MeshBasicMaterial({map:tagTex,transparent:true}),TAGM=[new T.Matrix4().makeTranslation(0,1.25,.125),new T.Matrix4().makeRotationY(Math.PI).setPosition(0,1.25,-.125)];S.add(tags);
NPCS.filter(n=>n.tag).forEach(n=>{n.labs=TAGM.map(()=>{let m=new T.Mesh(tagGeo,tagMat);m.matrixAutoUpdate=false;tags.add(m);return m})});
// 繪製：所有 NPC 的方塊共用一個 InstancedMesh（一次繪製）；離玩家 120 m 外不畫。部位 [顏色槽,寬,高,深,x,y,z]，槽：0 上衣 1 短褲 2 皮膚 3 頭髮 4 鞋
const BODY=[[0,.42,.56,.24,0,1.2,0],[1,.42,.22,.26,0,.88,0],[2,.24,.25,.24,0,1.63,0],[3,.26,.08,.26,0,1.77,0]],LEG=[[2,.14,.8,.14,0,-.4,0],[1,.16,.3,.16,0,-.12,0],[4,.16,.1,.28,0,-.82,.05]],ARM=[[2,.11,.62,.11,0,-.31,0],[0,.13,.2,.13,0,-.08,0]];
const SLOTS=[...BODY,...LEG,...LEG,...ARM,...ARM].map(b=>b[0]),PER=SLOTS.length,boxM=([,w,h,d,x,y,z])=>new T.Matrix4().makeTranslation(x,y,z).multiply(new T.Matrix4().makeScale(w,h,d)),BODYM=BODY.map(boxM),LEGM=LEG.map(boxM),ARMM=ARM.map(boxM);
const crowd=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshLambertMaterial(),NPCS.length*PER);crowd.castShadow=true;crowd.frustumCulled=false;crowd.visible=false;S.add(crowd);
NPCS.forEach((n,i)=>SLOTS.forEach((c,j)=>crowd.setColorAt(i*PER+j,n.cols[c])));
// 起跑隊形：每排 5 人、排距 1.8 m 排在拱門後（-3 到 -13.8 m），玩家在最後面（-16.5 m）
function resetNpcs(){NPCS.forEach((n,i)=>{n.s=-3-Math.floor(i/5)*1.8;n.off=(i%5-2)*2.2;n.stun=0})}
const _R=new T.Matrix4(),_L=new T.Matrix4(),_M=new T.Matrix4(),_q=new T.Quaternion(),_e=new T.Euler(0,0,0,'YXZ'),_p=new T.Vector3(),_one=new T.Vector3(1,1,1),ZERO=new T.Matrix4().makeScale(0,0,0);
function npcs(dt){tags.visible=crowd.visible=runMode&&!over;if(!runMode)return;
 NPCS.forEach((n,i)=>{let end=n.r.LEN,moving=n.s<end&&!(cut&&!cut.go)&&!(ko&&ko.n===n);if(moving){n.stun=Math.max(0,n.stun-dt);n.s=Math.min(end,n.s+n.v*(n.stun>0?.35:1)*dt);n.ph+=dt*(6+n.v*.75)}
  let [x,y,ux,uy]=at(n.s,n.r),px=x+uy*n.off,py=y-ux*n.off,k=i*PER;n.x=px;n.y=py;
  if(Math.hypot(px-X,py-Y)>120||(ko&&ko.n===n)){for(let j=0;j<PER;j++)crowd.setMatrixAt(k+j,ZERO);if(n.labs)n.labs.forEach(m=>m.visible=false);return}
  _e.set(moving?.15:0,Math.PI-Math.atan2(ux,uy),n.stun>0?.4*Math.sin(n.stun*38):0);_R.compose(_p.set(px,ground(px,py),-py),_q.setFromEuler(_e),_one);
  for(const m of BODYM)crowd.setMatrixAt(k++,_M.multiplyMatrices(_R,m));if(n.labs)n.labs.forEach((m,j)=>{m.visible=true;m.matrix.multiplyMatrices(_R,TAGM[j])});
  let sw=moving?.8*Math.sin(n.ph):0;
  for(const [x0,a] of [[-.1,sw],[.1,-sw]]){_L.makeRotationX(a).setPosition(x0,.92,0).premultiply(_R);for(const m of LEGM)crowd.setMatrixAt(k++,_M.multiplyMatrices(_L,m))}
  for(const [x0,a] of [[-.28,-sw*.9],[.28,sw*.9]]){_L.makeRotationX(a).setPosition(x0,1.45,0).premultiply(_R);for(const m of ARMM)crowd.setMatrixAt(k++,_M.multiplyMatrices(_L,m))}});
 crowd.instanceMatrix.needsUpdate=true}
// 集章站：每個蓋章點的路線右側站一位工作人員，前面一張蓋章桌，面向跑者
const stations=new T.Group();S.add(stations);stations.visible=false;
for(const [cx,cy] of [CK[0],CK[1]]){let i=0,b=1e9;RP.forEach(([x,y],k)=>{let d=(x-cx)**2+(y-cy)**2;if(d<b){b=d;i=k}});
 let [x,y,ux,uy]=at(CL[i]),put=(o,off)=>{let px=x+uy*off,py=y-ux*off;o.position.set(px,ground(px,py),-py);o.rotation.y=Math.PI-Math.atan2(-uy,ux);stations.add(o)};
 let st=figure('ffd43b','1f2a36','e8bd96','2a1d17');st.g.visible=true;put(st.g,3.4);
 let tb=new T.Mesh(new T.BoxGeometry(1.4,.75,.6),new T.MeshLambertMaterial({color:color('d9262c')}));tb.geometry.translate(0,.375,0);tb.castShadow=true;put(tb,2.5)}

// 拐角指引員：從路線找出轉彎超過 50° 的地方，站在彎外側、面向跑來的人，舉手指向要轉的方向（只在路跑時出現）
const marshals=[];{const P=[];ROUTE.forEach(([x,y])=>{const q=P[P.length-1];if(!q||Math.hypot(x-q[0],y-q[1])>=2)P.push([x,y])});
 const dir=(a,b)=>{const dx=P[b][0]-P[a][0],dy=P[b][1]-P[a][1],l=Math.hypot(dx,dy)||1;return[dx/l,dy/l]},W=6,cand=[];
 for(let i=W;i<P.length-W;i++){const a=dir(i-W,i),b=dir(i,i+W),t=Math.acos(Math.max(-1,Math.min(1,a[0]*b[0]+a[1]*b[1])));if(t>.87)cand.push({i,t,a,b})}
 cand.sort((p,q)=>q.t-p.t);const used=[];
 for(const c of cand){const [x,y]=P[c.i];if(used.some(([u,v])=>Math.hypot(u-x,v-y)<30))continue;used.push([x,y]);
  let ox=c.a[0]-c.b[0],oy=c.a[1]-c.b[1],ol=Math.hypot(ox,oy)||1;ox/=ol;oy/=ol;
  const spot=[4,3,-4,-3].map(k=>[x+ox*k,y+oy*k]).find(([u,v])=>legal(u,v));if(!spot)continue;
  const f=figure('c6f432','1f2a36','e0b48e','2a1d17'),left=c.a[0]*c.b[1]-c.a[1]*c.b[0]>0;  // 螢光背心；left＝跑者要左轉
  f.g.position.set(spot[0],ground(spot[0],spot[1]),-spot[1]);f.g.rotation.y=Math.atan2(-c.a[0],c.a[1]);  // 面向跑來的方向
  f.arms[left?0:1].rotation.z=left?-1.45:1.45;f.arms[left?1:0].rotation.x=-.2;marshals.push(f)}  // 跑者左轉＝指引員的右手
 setInterval(()=>{const on=runMode&&!over;marshals.forEach(m=>m.g.visible=on)},150)}
