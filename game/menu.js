// 首頁、暫停、存檔
// Home screen: the campus turns slowly behind it in bird's-eye view; keys are ignored until a mode is picked.
function menu(on,run=false){setPause(false);if(award){releasePeople(award);award=null}if(cut){cut=null;document.body.classList.remove('cut','banging')}if(ko){releasePeople(ko.f.g);ko=null;document.body.classList.remove('cut','ko','banging','kodone','resting')}runMode=run&&!on;padFwd=false;$('fwdbtn').classList.remove('on');document.body.classList.remove('done');clearTimeout(menu.t);$('info').style.display='';if(!on){$('infot').innerHTML=runMode?'W A S D 或方向鍵走路　按住空白鍵跑步<br>靠近其他跑者按 E 推開　拖曳畫面轉動視角':'W A S D 或方向鍵移動　空白鍵奔跑<br>拖曳轉頭　點「自由視角」後按 Esc 退出';menu.t=setTimeout(()=>$('info').style.display='none',10000)}document.body.classList.toggle('run',runMode);document.body.classList.toggle('menu',on);$('menu').style.display=on?'':'none';if(document.pointerLockElement)document.exitPointerLock();overview(on);if(!on)go(HOME)}
addEventListener('keydown',e=>{if(runMode&&e.code==='KeyP'&&!done&&!cut&&!ko){setPause(!paused);e.stopImmediatePropagation()}else if(document.body.classList.contains('menu')||document.body.classList.contains('done')||paused)e.stopImmediatePropagation()},true);
$('view').onclick=()=>menu(false);$('quit').onclick=$('doneb').onclick=()=>menu(true);  // 直接退出：不存檔回首頁
$('back').onclick=()=>menu(true);
$('run').onclick=()=>{menu(false,true);startRun(true)};
// 暫停與存檔：暫停時時間與所有人都停住（計時扣掉暫停的時間）；存檔存在這台裝置的瀏覽器（localStorage），首頁「繼續路跑」可接著跑
const SAVE='ncuRunSave';let pausedAt=0;
function setPause(v){if(v===paused)return;paused=v;document.body.classList.toggle('paused',v);if(v){pausedAt=performance.now();keys={};padFwd=false;$('fwdbtn').classList.remove('on');if(document.pointerLockElement)document.exitPointerLock()}else t0+=performance.now()-pausedAt}
$('pausebtn').onclick=()=>setPause(true);$('resume').onclick=()=>setPause(false);
$('savequit').onclick=()=>{localStorage.setItem(SAVE,JSON.stringify({X,Y,yaw,rk,stamps,lap,away,el:pausedAt-t0,npc:NPCS.map(n=>[n.s,n.off])}));$('cont').disabled=false;menu(true)};
$('cont').disabled=!localStorage.getItem(SAVE);  // 只有一個存檔：沒有存檔時按鈕是灰的
$('cont').onclick=()=>{let d;try{d=JSON.parse(localStorage.getItem(SAVE))}catch(e){}if(!d||d.npc?.length!==NPCS.length){localStorage.removeItem(SAVE);$('cont').disabled=true;return}  // 舊版存檔（NPC 人數不同）不能用
 menu(false,true);startRun();({X,Y,yaw,rk,stamps,lap,away}=d);t0=performance.now()-d.el;NPCS.forEach((n,i)=>[n.s,n.off]=d.npc[i]);$('lap').textContent=lap+'/2';for(let i=0;i<stamps;i++)$('cloth').children[i].classList.add('got');$('toast').classList.remove('show');toast(`已讀取存檔：第 ${lap} 圈、印章 ${stamps}/3`)};
menu(true);
