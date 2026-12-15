// 方塊人（主角、NPC、主持人共用）
// 方塊人：腿、手臂掛在髖、肩的支點上才能擺動。玩家與 NPC 共用
function figure(shirt,shorts,skin,hair){const g=new T.Group(),part=(c,w,h,d,x,y,z,parent=g)=>{let o=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshLambertMaterial({color:color(c)}));o.position.set(x,y,z);o.castShadow=true;parent.add(o);return o},
 limb=(c,w,h,x,y)=>{let p=new T.Group();p.position.set(x,y,0);g.add(p);part(c,w,h,w,0,-h/2,0,p);return p};
 part(shirt,.42,.56,.24,0,1.2,0);part(shorts,.42,.22,.26,0,.88,0);part(skin,.24,.25,.24,0,1.63,0);part(hair,.26,.08,.26,0,1.77,0);
 const legs=[-.1,.1].map(x=>{let l=limb(skin,.14,.8,x,.92);part(shorts,.16,.3,.16,0,-.12,0,l);part('f4f4f0',.16,.1,.28,0,-.82,.05,l);return l}),
  arms=[-.28,.28].map(x=>{let a=limb(skin,.11,.62,x,1.45);part(shirt,.13,.2,.13,0,-.08,0,a);return a});
 g.visible=false;S.add(g);return{g,legs,arms}}
function swing(f,ph,amp){let sw=amp*Math.sin(ph);for(let i=0;i<2;i++){f.legs[i].rotation.x=i?-sw:sw;f.arms[i].rotation.x=(i?sw:-sw)*.9}}
// 出入口警衛（data/walk114.json 的 guards：[東, 北, 面向東, 面向北]）：深藍制服、長褲、帽子，站著不動
const guards=[];
for(const [x,y,dx,dy] of D.guards||[]){const f=figure('2c3e66','1f2a36','e0b48e','111111');guards.push({f,x,y,rot:Math.atan2(dx,-dy)});
 f.legs.forEach(l=>l.children[0].material.color=color('1f2a36'));
 const cap=new T.Mesh(new T.BoxGeometry(.3,.08,.36),new T.MeshLambertMaterial({color:color('1b2a4a')}));cap.position.set(0,1.83,.04);f.g.add(cap);
 f.g.position.set(x,ground(x,y),-y);f.g.rotation.y=Math.atan2(dx,-dy)}
// 和警衛對話：走到警衛 3.5 m 內出現「對話」按鈕；文字逐字快速出現，點畫面先顯示整句，再點換下一句；說話時警衛轉向玩家
const GUARD_TALK=[['我','想請問為什麼你會站在這裡呢？平常這裡不會有警衛吧？'],['警衛','路跑期間不能讓無關人士進入校園，所以所有出入口都被管制了。'],
 ['我','原來如此，管制到幾點啊？'],['警衛','大約 11:30 吧。再慢的學生，3 個小時總跑得完吧。順道一提，我們可是 6:30 就開始在這裡了喔。'],['我','太辛苦了吧⋯⋯']];
// 對話框（警衛、YouBike 共用）：talkStart([[說話者, 台詞], …], 結束後要做的事)
let talkLines=null,talkEnd=null;
{const ov=document.createElement('div');ov.id='talkov';ov.innerHTML='<div id="talkbox"><b></b><p></p></div>';document.body.append(ov);
 let line=0,shown=0,timer=0;const P=ov.querySelector('p'),full=()=>talkLines[line][1];
 const show=()=>{ov.querySelector('b').textContent=talkLines[line][0];shown=0;P.textContent='';clearInterval(timer);
  timer=setInterval(()=>{P.textContent=full().slice(0,++shown);if(shown>=full().length)clearInterval(timer)},35)};  // 每 35 毫秒一個字
 window.talkStart=(lines,end)=>{talkLines=lines;talkEnd=end;line=0;keys={};show();document.body.classList.add('talking')};
 ov.onclick=()=>{if(!talkLines)return;if(shown<full().length){clearInterval(timer);shown=full().length;P.textContent=full();return}  // 還在打字：先顯示整句
  if(++line<talkLines.length)return show();talkLines=null;document.body.classList.remove('talking');if(talkEnd)talkEnd()}}
{const btn=document.createElement('button');btn.id='talkbtn';btn.className='actbtn';btn.textContent='對話';document.body.append(btn);
 btn.onclick=()=>{let g=guards.find(g=>Math.hypot(g.x-X,g.y-Y)<3.5);if(!g)return;g.f.g.rotation.y=Math.atan2(X-g.x,-(Y-g.y));talkStart(GUARD_TALK,()=>g.f.g.rotation.y=g.rot)};
 setInterval(()=>{const on=runMode&&!over;guards.forEach(g=>g.f.g.visible=on);  // 警衛只在路跑時出現，地圖模式看不到
  btn.style.display=on&&!talkLines&&guards.some(g=>Math.hypot(g.x-X,g.y-Y)<3.5)?'block':'none'},150)}
const me=figure('2b6cb0','1f2a36','e8bd96','2a1d17'),runner=me.g;let ph=0,face=0;
