// 推人、蓋章、完賽、圈數與導引箭頭
// 推人：靠近 NPC（1.8 m 內）按 E／「推」→ NPC 踉蹌 0.5 秒變慢，玩家亢奮 3 秒加速（橘色邊框、視角拉寬）；冷卻 1 秒
let hype=0,pushCd=0;
function nearNpc(){let b=null,bd=1.8;for(const n of NPCS){let d=Math.hypot(n.x-X,n.y-Y);if(d<bd){bd=d;b=n}}return b}
function push(){if(!runMode||done||over||pushCd>0)return;let n=nearNpc();if(!n)return;if(n.tag)return koStart(n);n.stun=.5;hype=3;pushCd=1;toast('推到人了，快跑啊！')}
$('pushhint').onpointerdown=e=>{e.preventDefault();push()};  // 靠近 NPC 時才出現的推按鈕（電腦也可按 E）
function hypeTick(dt){hype=Math.max(0,hype-dt);pushCd=Math.max(0,pushCd-dt);document.body.classList.toggle('hype',runMode&&hype>0);
 let near=runMode&&!done&&!over&&pushCd===0&&!!nearNpc();document.body.classList.toggle('near',near);
 let fov=70+(hype>0?14:0);if(Math.abs(C.fov-fov)>.05){C.fov+=(fov-C.fov)*Math.min(1,dt*14);C.updateProjectionMatrix()}}
function toast(t){let e=$('toast');e.textContent=t;e.classList.remove('show');void e.offsetWidth;e.classList.add('show')}
function checkpoints(){if(done)return;let c=CK[stamps];if(c&&Math.hypot(c[0]-X,c[1]-Y)<16){stamps++;{let e=$('cloth').children[stamps-1];document.querySelectorAll('#cloth .new').forEach(x=>x.classList.remove('new'));e.classList.add('got','new');document.body.classList.add('stamping');clearTimeout(checkpoints.t);checkpoints.t=setTimeout(()=>document.body.classList.remove('stamping'),2400)}  /* 集章布平常不顯示，蓋章時跳出來播蓋章動畫 */toast(`獲得印章：${c[2]}（${stamps}/3）`)}
 let f=Math.hypot(RP[0][0]-X,RP[0][1]-Y);if(f>30)away=true;else if(away&&f<10){away=false;if(stamps<3)toast(`還差 ${3-stamps} 個印章，繼續跑！`);else{done=true;keys={};let t=Math.round((performance.now()-t0)/1000);let rank=1+NPCS.filter(n=>n.s>=n.r.LEN).length;$('donet').innerHTML=`<b style="font-size:30px">第 ${rank} 名</b>（共 ${NPCS.length+1} 人）<br>集滿 3 個印章　用時 ${Math.floor(t/60)} 分 ${t%60} 秒`;let got=awardRun(rank);$('prize').innerHTML=got.length?'<p>獲得新獎品！</p>'+got.map((g,i)=>`<div class="pz" style="animation-delay:${.3+i*.5}s">${g}</div>`).join('')+'<small>到首頁「倉庫」可以查看獎品、換上紀念衫</small>':'';$('done').classList.toggle('wait',got.length>0);awardStart(rank);localStorage.removeItem(SAVE);$('cont').disabled=true}}}
// 進度只在目前位置附近往前找，田徑場出入口兩段路交會時才不會跳圈；離太遠才全段重找
// 第二圈：路線把校園外圈畫了兩次。正門、游泳池兩個章還沒拿到時，跑到第二份外圈也要算回第一圈的對應位置（同地點、往前退一整圈）
let KOFF=0,I2=CL.findIndex(c=>c>=LAP2),IPOOL=0;{let i2=I2,b=1e9;for(let i=0;i<i2-50;i++){let d=(RP[i][0]-RP[i2][0])**2+(RP[i][1]-RP[i2][1])**2;if(d<b){b=d;KOFF=i2-i}}let bp=1e9;for(let i=0;i<i2;i++){let d=(RP[i][0]-CK[1][0])**2+(RP[i][1]-CK[1][1])**2;if(d<bp){bp=d;IPOOL=i}}}
function guide(){let n=RP.length,best=1e9,bi=rk,d=(i)=>(RP[i][0]-X)**2+(RP[i][1]-Y)**2;for(let j=-10;j<=30;j++){let i=(rk+j+n)%n;if(d(i)<best){best=d(i);bi=i}}
 // 離開路線視窗（例如繞路、回頭）就全線重找最近點，不只往前找；外圈畫了兩次，再依印章判斷是哪一圈
 if(best>144){for(let i=0;i<n;i++)if(d(i)<best){best=d(i);bi=i}if(stamps>=2&&bi>=I2-KOFF&&bi<IPOOL)bi+=KOFF}
 if(stamps<2&&bi>=I2&&bi<I2+KOFF)bi-=KOFF;  // 只有第二份外圈要退回；最後回操場那段不動
 rk=bi;let l=stamps>=2&&CL[rk]>=LAP2?2:1;if(l!==lap){lap=l;$('lap').textContent=lap+'/2';if(lap==2)toast(`第 2 圈`)}let on=best<400;$('guide').style.display=on?'block':'none';if(on){let [tx,ty]=RP[(rk+5)%n];$('guide').style.transform=`rotate(${Math.atan2(tx-X,ty-Y)-yaw}rad)`}}
