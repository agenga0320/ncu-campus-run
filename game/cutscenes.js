// 動畫：開場、頒獎、推體保生被揍
// 開場動畫：主持人在拱門前的小台子上講話（字幕），鏡頭依台詞切換；主角綁鞋帶時槍響，NPC 先跑出去。可跳過
const hostF=figure('e64980','1f2a36','e0b48e','111111');hostF.g.visible=true;{let mic=new T.Mesh(new T.BoxGeometry(.07,.22,.07),new T.MeshLambertMaterial({color:color('222222')}));mic.position.set(0,-.62,.1);hostF.arms[1].add(mic)}
const podium=new T.Mesh(new T.BoxGeometry(2.4,.5,1.8),new T.MeshLambertMaterial({color:color('1c7ed6')}));podium.geometry.translate(0,.25,0);podium.castShadow=true;
const PT=(sv,off,h)=>{let [x,y,ux,uy]=at(sv),px=x+uy*off,py=y-ux*off;return new T.Vector3(px,ground(px,py)+h,-py)};
{let p=PT(3,7,0),q=PT(-8,0,0);podium.position.copy(p);podium.rotation.y=Math.atan2(q.x-p.x,q.z-p.z);hostF.g.position.copy(p).y+=.5;hostF.g.rotation.y=podium.rotation.y;stations.add(podium,hostF.g)}
// 頒獎台：平常比賽中也擺在終點旁的操場內側草地（頒獎動畫用的就是這座）；中間第 1、左邊第 2、右邊第 3，人不能穿過
const AWD=(()=>{let [x,y,ux,uy]=at(15);return {cx:x-uy*24,cy:y+ux*24,fx:uy,fy:-ux,sx:ux,sy:uy}})(),AWSPOT=[null,[0,1.2],[-1.7,.8],[1.7,.5]];
{let {cx,cy,fx,fy,sx,sy}=AWD,rot=Math.PI-Math.atan2(fx,fy),g0=ground(cx,cy);
 [1,2,3].forEach(r=>{let [b,h]=AWSPOT[r],m=new T.Mesh(new T.BoxGeometry(1.6,h,1.4),new T.MeshLambertMaterial({color:color(['','d4a640','c0c4c8','c98a4a'][r])}));m.position.set(cx+sx*b,g0+h/2,-(cy+sy*b));m.rotation.y=rot;m.castShadow=m.receiveShadow=true;stations.add(m)});
 edge([cx-sx*2.5,cy-sy*2.5],[cx+sx*2.5,cy+sy*2.5],1.1)}
const HOSTH=()=>hostF.g.position.clone().setY(hostF.g.position.y+1.6);
const SHIRT='<svg viewBox="0 0 120 110" width="180"><path d="M38 6L8 24l12 24 12-6v62h56V42l12 6 12-24L82 6c-4 10-12 14-22 14S42 16 38 6z" fill="#1c5fa8" stroke="#fff" stroke-width="3"/><text x="60" y="66" fill="#fff" font-size="17" font-weight="bold" text-anchor="middle">NCU</text><text x="60" y="86" fill="#ffd43b" font-size="13" font-weight="bold" text-anchor="middle">中大</text></svg>';
const CUT=[
 {who:'主持人',t:'今天是一年一度的中央大學校園路跑！',cam:p=>[PT(16-4*p,-3,4),PT(-6,0,1.5)]},
 {who:'主持人',t:'只要依照「正門 → 游泳池 → 正門」的順序蓋滿三個印章，跑完兩圈即為完賽！',ov:'<canvas id="cutmap" width="320" height="260"></canvas>',cam:p=>[PT(-1,3.2,2.1),HOSTH()]},
 {who:'主持人',t:'第一名、第二名、第三名都可以獲得悠遊卡一張！',ov:'<div class="prz"><div><i>🥇</i><b>第 1 名</b>悠遊卡</div><div><i>🥈</i><b>第 2 名</b>悠遊卡</div><div><i>🥉</i><b>第 3 名</b>悠遊卡</div></div>',cam:p=>[PT(-1.5,4,1.9),HOSTH()]},
 {who:'主持人',t:'而且只要完賽，都可以獲得中大紀念衫！',ov:'<div class="shirt">'+SHIRT+'<b>中大紀念衫</b></div>',cam:p=>[PT(-1,3.2,2.1),HOSTH()]},
 {who:'主持人',t:'大一新生們要好好跑，沒有完賽的話，體育是會被當掉的喔！',ov:'<div class="fail">體育<b>不及格</b></div>',cam:p=>[PT(-2-2*p,-4.5,1.9),PT(-5,0,1.4)]},
 {who:'主持人',t:'大家加油！',cam:p=>[PT(-3-11*p,-7.5,2.6),PT(-6-8*p,0,1.2)]},
 {who:'我',t:'好，我也要努力了！',me:1,cam:p=>[PT(-14.2,.4,1.75),PT(-16.5,0,1.6)]},
 {who:'我',t:'啊，鞋帶掉了……',me:1,tie:1,cam:p=>[PT(-15.2,1.4,.9),PT(-16.5,0,.45)]},
 {bang:1,dur:2.6,tie:1,cam:p=>[PT(-20,-.8,1.9),PT(-6+10*p,0,1.4)]}];
let cut=null,actx=null;
function bangSound(){if(!actx)return;let n=actx.sampleRate*.6,b=actx.createBuffer(1,n,actx.sampleRate),d=b.getChannelData(0);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.exp(-i/(actx.sampleRate*.06));let src=actx.createBufferSource(),g=actx.createGain();g.gain.value=1.6;src.buffer=b;src.connect(g).connect(actx.destination);src.start()}
function cutShow(i){let c=cut.list[i];cut.i=i;cut.el=0;cut.full=!c.t;$('cutov').innerHTML=c.ov||'';$('sub').style.display=c.bang?'none':'';$('who').textContent=c.who||'';$('line').textContent='';
 document.body.classList.toggle('banging',!!c.bang);if(c.bang){cut.go=true;cut.goT=0;bangSound()}}
function cutStart(list=CUT,end=null){try{actx=actx||new (window.AudioContext||window.webkitAudioContext)()}catch(e){}cut={i:0,el:0,go:false,goT:0,list,end};document.body.classList.add('cut');cutShow(0)}
function cutEnd(){if(!cut)return;if(cut.end){let e=cut.end;cut=null;document.body.classList.remove('cut','banging');return e()}let used=cut.go?cut.goT:0;cut=null;document.body.classList.remove('cut','banging');
 NPCS.forEach(n=>n.s+=n.v*Math.max(0,5-used));t0=performance.now();toast('綁鞋帶慢了 5 秒，大家已經出發了！')}
function cutTick(dt){let c=cut.list[cut.i],dur=c.dur||1.4+c.t.length*.2;cut.el+=dt;if(cut.go)cut.goT+=dt;
 if(c.t&&!c.bang){if(!cut.full&&cut.el/.035>=c.t.length)cut.full=true;$('line').textContent=cut.full?c.t:c.t.slice(0,cut.el/.035|0)}  // 台詞逐字出現，和警衛對話框一樣：點畫面先顯示整句，再點換下一句
 else if(cut.el>=dur)return cutNext()
 c=cut.list[cut.i];let p=Math.min(1,cut.el/(c.dur||1.4+(c.t||'').length*.2)),[cp,lk]=c.cam(p);C.position.copy(cp);C.lookAt(lk);
 let talk=!c.me&&!c.bang;hostF.arms[1].rotation.x=talk?-1.25:-.2;hostF.arms[0].rotation.x=talk?-.5-.35*Math.sin(cut.el*5):0;hostF.legs.forEach(l=>l.rotation.x=0);
 if(c.tie){runner.position.y-=.5;me.legs[0].rotation.x=-1.5;me.legs[1].rotation.x=.6;me.arms.forEach(a=>a.rotation.x=-1.1);runner.rotation.x=.35}
 if(c.ov&&c.ov.includes('cutmap'))drawCutMap(p);if(c.pose)c.pose(cut.el)}
function drawCutMap(p){let cv=$('cutmap');if(!cv)return;let g=cv.getContext('2d'),xs=ROUTE.map(q=>q[0]),ys=ROUTE.map(q=>q[1]),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys),k=Math.min(280/(x1-x0),220/(y1-y0)),
 mx=x=>20+(x-x0)*k+(280-(x1-x0)*k)/2,my=y=>20+(y1-y)*k+(220-(y1-y0)*k)/2;
 g.fillStyle='#0d2a24';g.fillRect(0,0,320,260);g.strokeStyle='#ffd400';g.lineWidth=4;g.lineJoin='round';g.beginPath();ROUTE.forEach(([x,y],i)=>i?g.lineTo(mx(x),my(y)):g.moveTo(mx(x),my(y)));g.closePath();g.stroke();
 g.font='bold 14px sans-serif';g.textAlign='center';g.textBaseline='middle';
 [[CK[0],'1・3 正門'],[CK[1],'2 游泳池']].forEach(([c,l])=>{g.beginPath();g.arc(mx(c[0]),my(c[1]),9,0,7);g.fillStyle='#c8282d';g.fill();g.fillStyle='#fff';g.fillText(l,mx(c[0]),my(c[1])-18)});
 g.beginPath();g.arc(mx(RP[0][0]),my(RP[0][1]),9,0,7);g.fillStyle='#fff';g.fill();g.fillStyle='#fff';g.fillText('起終點',mx(RP[0][0]),my(RP[0][1])+20);
 let [x,y]=at(p*MAIN.LEN);g.beginPath();g.arc(mx(x),my(y),6,0,7);g.fillStyle='#2b6cb0';g.strokeStyle='#fff';g.lineWidth=2;g.fill();g.stroke()}
function cutNext(){if(cut.i+1<cut.list.length)cutShow(cut.i+1);else cutEnd()}
$('cut').onclick=e=>{if(!cut||e.target.id==='skip'||cut.list[cut.i].bang)return;if(!cut.full){cut.full=true;$('line').textContent=cut.list[cut.i].t}else cutNext()};
$('skip').onclick=()=>ko?(ko.t=Math.max(ko.t,5.2),ko.hit=true,koTick(0)):cutEnd();
// 前三名頒獎動畫：操場內草地上的頒獎台（中間第 1、左邊第 2、右邊第 3），主持人、副校長、3 個體保生在台旁；結束才顯示完賽畫面
let award=null;
function awardStart(rank){let {cx,cy,fx,fy,sx,sy}=AWD,  // 頒獎台（往跑道內側 24 m；面向跑道）
 Q=(a,b,h=0)=>{let px=cx+fx*a+sx*b,py=cy+fy*a+sy*b;return new T.Vector3(px,ground(cx,cy)+h,-py)},rot=Math.PI-Math.atan2(fx,fy),g=new T.Group(),G0=ground(cx,cy);
 award=g;S.add(g);g.visible=true;
 const spot=[null,[0,1.2],[-1.7,.8],[1.7,.5]];  // [側向位置, 台高]
 
 const put=(f,a,b,h=0,face=rot)=>{f.g.visible=true;f.g.position.copy(Q(a,b,h));f.g.rotation.set(0,face,0);g.add(f.g);return f};
 // 其他兩個名次：先到終點的 NPC
 let ahead=NPCS.filter(n=>n.s>=n.r.LEN&&!n.tag).slice(0,3),others=rank<=3?[1,2,3].filter(r=>r!==rank):[];
 others.forEach((r,i)=>{let n=ahead[i];put(figure(n?n.c.slice(1):'e8e8e8','1f2a36','e0b48e','111111'),0,spot[r][0],spot[r][1])});
 const top=rank<=3;let [pb,ph]=top?spot[rank]:[-.6,0],pa=top?0:4.5,pp=Q(pa,pb,0);X=pp.x;Y=-pp.z;face=top?rot:rot+Math.PI;  // 沒進前三：體保生站上頒獎台，主角在台下
 const host=put(figure('e64980','1f2a36','e0b48e','111111'),2.2,-4.2,0,rot-.6),vice=put(figure('495057','2b2b2b','e8bd96','9aa0a6'),1.6,-2.8,0,rot-.3);vice.g.visible=false;
 const pros=[0,1,2].map(i=>{let f=top?put(figure('0b7285','f4f4f0',['c99a72','e0b48e','d9a87e'][i],'111111'),1.2+i*.9,4.2+i*.5,0,rot+.9):put(figure('0b7285','f4f4f0',['c99a72','e0b48e','d9a87e'][i],'111111'),0,spot[i+1][0],spot[i+1][1],rot);TAGM.forEach(m=>{let t=new T.Mesh(tagGeo,tagMat);t.applyMatrix4(m);f.g.add(t)});return f});
 const talk=(f,el)=>{f.arms[1].rotation.x=-.4-.5*Math.abs(Math.sin(el*4));f.arms[0].rotation.x=-.2*Math.sin(el*5)},rest=f=>f.arms.forEach(a=>a.rotation.x=0);
 const head=(a,b,h)=>Q(a,b,h),meH=()=>Q(pa,pb,ph+1.6);
 const pose=(who)=>el=>{[host,vice,...pros].forEach(rest);runner.position.y+=ph;
  if(who==='host'){talk(host,el);host.arms[1].rotation.x=-1.25}if(who==='vice')talk(vice,el);
  if(who==='pros')pros.forEach((f,i)=>{f.arms[0].rotation.x=-1.6-.3*Math.sin(el*6+i);f.arms[1].rotation.x=-1.6-.3*Math.sin(el*6+i+1)});
  if(who==='prosSad')pros.forEach(f=>{f.g.rotation.x=.25;f.arms.forEach(a=>a.rotation.x=.2)});else pros.forEach(f=>f.g.rotation.x=0);
  if(who==='me'){me.arms[0].rotation.x=-2.6;me.arms[1].rotation.x=-.3}if(who==='meWorry'){me.arms.forEach(a=>a.rotation.x=-.9)}
  vice.g.visible=who==='vice'||vice.shown;if(who==='vice')vice.shown=true};
 const wide=p=>[Q(15-3*p,0,4.5),Q(0,0,1.8)],onPros=top?p=>[Q(6,8+p,2.3),Q(1.5,5,1.4)]:p=>[Q(6.5-.5*p,1.5,2.6),Q(0,0,2)],onMe=top?p=>[Q(3.4-.4*p,pb+.6,ph+2.1),meH()]:p=>[Q(pa+2.6-.3*p,pb-1.6,2),meH()],onHost=p=>[Q(5.5,-6.5,2.1),Q(2.2,-4.2,1.6)],onVice=p=>[Q(5.6-.6*p,-4.6,2),Q(1.6,-2.8,1.6)];
 const L=!top?[{who:'主持人',t:'辛苦各位同學了！各位同學都非常努力，表現得非常好。不過果然最厲害的還是體保生們呢！',cam:wide,pose:pose('host')},
  {who:'體保生三人',t:'那肯定了！我們可是把所有時間都奉獻給體育了，怎麼可能輸給一般生呢？',cam:onPros,pose:pose('pros')},
  {who:'主持人',t:'我們有請校長來進行頒獎！',cam:onHost,pose:pose('host')},
  {who:'主持人',t:'咦？校長不在⋯⋯',cam:onHost,pose:pose('hostLook')},
  {who:'主持人',t:'那有請副校長進行頒獎！',cam:onHost,pose:pose('host')},
  {who:'副校長',t:'各位同學們辛苦了！中央大學相當在意同學們的體能，千萬不能只會讀書，平時一定要多運動才行。',cam:onVice,pose:pose('vice')},
  {who:'副校長',t:'各位千萬不能覺得自己不是體保生就不用運動了。副校長相信只要你們好好努力，也是不會輸給體保生的！',cam:wide,pose:pose('vice')},
  {who:'體保生三人（心想）',t:'別開玩笑了，怎麼可能嘛。',cam:onPros,pose:pose('prosSmug')}]
 :[{who:'主持人',t:`恭喜同學獲得第 ${rank} 名！得到了悠遊卡一張！`,cam:wide,pose:pose('host')},
  {who:'體保生三人',t:'這不可能啊！怎麼可能有普通學生跑得贏我們？這一定有問題！',cam:onPros,pose:pose('pros')},
  {who:'我',t:'哈哈哈，一定沒人發現我作弊，太好了！',me:1,cam:onMe,pose:pose('me')},
  {who:'主持人',t:'我們有請校長來進行頒獎！',cam:onHost,pose:pose('host')},
  {who:'主持人',t:'咦？校長不在⋯⋯',cam:onHost,pose:pose('hostLook')},
  {who:'主持人',t:'那有請副校長進行頒獎！',cam:onHost,pose:pose('host')},
  {who:'副校長',t:'各位同學們辛苦了！中央大學相當在意同學們的體能，千萬不能只會讀書，平時一定要多運動才行。',cam:onVice,pose:pose('vice')},
  {who:'副校長',t:'今天頒獎台上有不是體保的同學，副校長我非常開心！',cam:wide,pose:pose('vice')},
  {who:'體保生三人',t:'可惡⋯⋯',cam:onPros,pose:pose('prosSad')},
  {who:'我',t:'如果被人懷疑⋯⋯我該怎麼辦呢？',me:1,cam:onMe,pose:pose('meWorry')}];
 L.forEach(c=>c.me=1);  // 不套用開場主持人的手勢
 cutStart(L,()=>{S.remove(award);award=null;out:for(let r=1;r<20;r+=.5)for(let k=0;k<24;k++){let a=X+r*Math.cos(k*.262),b=Y+r*Math.sin(k*.262);if(legal(a,b)){X=a;Y=b;break out}}  /* 站在頒獎台上會卡住，移到旁邊空地 */toast($('donet').innerText.replace(/\n/g,'　'))})}  // 頒獎完不結束遊戲，可以繼續自由走動
// 推了體保生：他停下來轉身罵人 → 一拳揍過來（碰！）→ 主角倒地休息 15 秒 → 爬起來繼續跑
let ko=null;
function koStart(n){if(ko)return;let f=figure('0b7285','f4f4f0','d9a87e','111111');f.g.visible=true;TAGM.forEach(m=>{let t=new T.Mesh(tagGeo,tagMat);t.applyMatrix4(m);f.g.add(t)});
 ko={n,f,t:0,hit:false};hype=0;keys={};padFwd=false;$('fwdbtn').classList.remove('on');if(document.pointerLockElement)document.exitPointerLock();
 document.body.classList.add('cut','ko');$('cutov').innerHTML='';$('sub').style.display='';$('who').textContent='體保生';{let s='體保生你也敢推啊！',n=0;$('line').textContent='';let t=setInterval(()=>{$('line').textContent=s.slice(0,++n);if(n>=s.length)clearInterval(t)},35)}}
function koTick(dt){let k=ko,t=(k.t+=dt),n=k.n,f=k.f,g=ground(n.x,n.y),dx=X-n.x,dy=Y-n.y,a=Math.PI-Math.atan2(dx,dy);
 f.g.position.set(n.x,g,-n.y);f.g.rotation.set(0,a,0);f.legs.forEach(l=>l.rotation.x=0);
 let arm=t<2.4?0:t<2.8?.9*(t-2.4)/.4:t<3.05?.9-2.6*(t-2.8)/.25:t<3.6?-1.7:-1.7+(t-3.6)*2;f.arms[1].rotation.x=Math.max(-1.7,Math.min(.9,arm));f.arms[0].rotation.x=t<2.4?-.3*Math.sin(t*9):0;
 if(t>=2.4&&!k.sub){k.sub=1;$('sub').style.display='none'}
 if(t>=3.05&&!k.hit){k.hit=true;document.body.classList.add('banging');bangSound();setTimeout(()=>document.body.classList.remove('banging'),900)}
 let fall=Math.max(0,Math.min(1,(t-3.1)/.6));runner.rotation.set(-1.45*fall,Math.PI-Math.atan2(-dx,-dy),0,'YXZ');runner.position.set(X,ground(X,Y)+.25*fall,-Y);swing(me,0,0);
 let mx=(X+n.x)/2,my=(Y+n.y)/2,d=Math.hypot(dx,dy)||1,px=-dy/d,py=dx/d,shake=t>3.05&&t<3.5?(Math.random()-.5)*.25:0;
 C.position.set(mx+px*5.5+shake,ground(mx,my)+2.1+shake,-(my+py*5.5));C.lookAt(mx,ground(mx,my)+1+.4*(1-fall),-my);
 if(t>=3.6){document.body.classList.add('resting');let r=Math.ceil(18.6-t);$('sub').style.display='';$('who').textContent='';$('line').textContent=`被體保生打了一拳⋯⋯休息中 ${r} 秒`}  // 倒地休息 15 秒後爬起來繼續跑，不結束遊戲
 if(t>=18.6){S.remove(f.g);ko=null;document.body.classList.remove('cut','ko','banging','kodone','resting');toast('休息完了，繼續跑！')}}
$('kob').onclick=()=>menu(true);
