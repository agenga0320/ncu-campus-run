// 每一格畫面的更新
function resize(){C.aspect=innerWidth/innerHeight;C.updateProjectionMatrix();R.setSize(innerWidth,innerHeight)}onresize=resize;resize();
let prev=performance.now(),lastX=1e4,lastY=1e4;
function frame(now){let dt=paused?0:Math.min(.08,(now-prev)/1000);prev=now;npcs(dt);hypeTick(dt);
let f=Number(!!(keys.KeyW||keys.ArrowUp))-Number(!!(keys.KeyS||keys.ArrowDown)),s=Number(!!(keys.KeyD||keys.ArrowRight))-Number(!!(keys.KeyA||keys.ArrowLeft)),len;if(!f&&padFwd&&touchUI.matches)f=1;len=(paused||cut||ko)&&runMode?0:Math.hypot(f,s);
const sprint=keys.Space||(touchUI.matches&&padRun),running=runMode&&len&&sprint;runner.visible=arch.visible=stations.visible=runMode&&!over;if(!runMode||over)$('guide').style.display='none';
if(!over&&len){if($('place').value!=='')$('place').value='';let d=dt*(riding?3*(runMode?8:9):sprint?(runMode?8:9):4.5)*(hype>0?1.5:1)/len,dx=(Math.sin(yaw)*f+Math.cos(yaw)*s)*d,dy=(Math.cos(yaw)*f-Math.sin(yaw)*s)*d;
const n=Math.ceil(Math.hypot(dx,dy)/.25);for(let i=0;i<n;i++){if(hallStep(X+dx/n,Y))X+=dx/n;if(hallStep(X,Y+dy/n))Y+=dy/n}steps+=dt*10}  // 分小步檢查碰撞，畫面卡頓時一步太大也不會穿過薄圍籬
ovLabels();
// 鳥瞰時把近裁切面拉遠（高度的 1/4），深度精度才夠，道路和草地不會互相閃爍；回步行改回 0.08
let nr=over?Math.max(1,ovDist()/12):.08;if(C.near!==nr){C.near=nr;C.updateProjectionMatrix()}
if(over)OC.update();
else if(runMode){let g=ground(X,Y);if(len){let a=Math.PI-(yaw+Math.atan2(s,f)),d=Math.atan2(Math.sin(a-face),Math.cos(a-face));face+=d*Math.min(1,dt*12)}
 ph+=dt*(len?(running?12:8.5):0)*(hype>0?1.5:1);
 if(riding){for(let i=0;i<2;i++){me.legs[i].rotation.x=-1.1+.4*Math.sin(ph+i*Math.PI);me.arms[i].rotation.x=-1.05}runner.rotation.set(0,face,0,'YXZ');runner.position.set(X,g+.42,-Y)}else{  // 騎車：坐在車上踩踏板
 swing(me,ph,len?(running?.95:.45):0);
 runner.rotation.set(running?.18:0,face,0,'YXZ');runner.position.set(X,g+(running?.06*Math.abs(Math.sin(ph)):len?.02*Math.abs(Math.sin(ph)):0),-Y)}
 let e=Math.max(.06,Math.min(1.2,.32-pitch*.8)),D=riding?4.8:3.2,cx=X-Math.sin(yaw)*D*Math.cos(e),cy=Y-Math.cos(yaw)*D*Math.cos(e);
 C.position.set(cx,Math.max(g+(riding?2.4:1.5)+D*Math.sin(e),ground(cx,cy)+.5),-cy);C.lookAt(X,g+(riding?2.9:2.1),-Y);guide();checkpoints();radar()}
else{C.position.set(X,ground(X,Y)+1.68+(len?.025*Math.sin(steps):0),-Y);C.rotation.set(pitch,-yaw,0,'YXZ')}
if(Math.hypot(X-lastX,Y-lastY)>10){sun.position.set(X+75,135,-Y+55);sun.target.position.set(X,ground(X,Y),-Y);sun.target.updateMatrixWorld();lastX=X;lastY=Y}
ctx.drawImage(base,0,0);
// 路跑：小地圖標出印章地點。已拿到灰色、之後要去的白底紅框、下一個要去的紅色並閃動（正門兩次同位置，下一個畫在最上面）
if(runMode){ctx.beginPath();ROUTE.forEach(([x,y])=>ctx.lineTo(mx(x),my(y)));ctx.strokeStyle='#1f6fd1';ctx.lineWidth=2.5;ctx.lineJoin='round';ctx.stroke();  // 跑步路線
 ctx.font='bold 15px sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
 for(let [[x,y],k] of CK.map((c,i)=>[c,i<stamps?0:i>stamps?1:2]).sort((a,b)=>a[1]-b[1])){ctx.beginPath();ctx.arc(mx(x),my(y),k==2?13+2*Math.sin(now/180):12,0,7);ctx.fillStyle=['#9aa39d','#fff','#c8282d'][k];ctx.strokeStyle=k==1?'#c8282d':'#fff';ctx.lineWidth=3;ctx.fill();ctx.stroke();ctx.fillStyle=k==1?'#c8282d':'#fff';ctx.fillText('印',mx(x),my(y)+1)}
 for(const n of NPCS){ctx.beginPath();ctx.arc(mx(n.x),my(n.y),6,0,7);ctx.fillStyle=n.c;ctx.strokeStyle='#000';ctx.lineWidth=2;ctx.fill();ctx.stroke()}
 // 終點：黑底白字「終」
 ctx.beginPath();ctx.arc(mx(RP[0][0]),my(RP[0][1]),12,0,7);ctx.fillStyle='#111';ctx.strokeStyle='#fff';ctx.lineWidth=3;ctx.fill();ctx.stroke();ctx.fillStyle='#fff';ctx.fillText('終',mx(RP[0][0]),my(RP[0][1])+1)}
ctx.save();ctx.translate(mx(X),my(Y));ctx.rotate(yaw);ctx.beginPath();ctx.moveTo(0,-15);ctx.lineTo(10,10);ctx.lineTo(0,6);ctx.lineTo(-10,10);ctx.closePath();ctx.fillStyle='#db5739';ctx.strokeStyle='white';ctx.lineWidth=3;ctx.fill();ctx.stroke();ctx.restore();
if(cut&&runMode&&!over)cutTick(dt);if(ko&&runMode&&!over)koTick(dt);R.render(S,C);requestAnimationFrame(frame)}
$('load').remove();requestAnimationFrame(frame);
