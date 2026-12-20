// 倉庫：紀念衫、悠遊卡
// 倉庫：完賽拿到的中大紀念衫（可以換上）＋前三名拿到的悠遊卡（都存在這台裝置的瀏覽器 localStorage）
const TEES=[['run','中大紀念衫','1c5fa8','ffd43b']];
const teeSVG=(c,t,w=90)=>`<svg viewBox="0 0 120 110" width="${w}"><path d="M38 6L8 24l12 24 12-6v62h56V42l12 6 12-24L82 6c-4 10-12 14-22 14S42 16 38 6z" fill="#${c}" stroke="#fff" stroke-width="3"/><text x="60" y="66" fill="#${t}" font-size="17" font-weight="bold" text-anchor="middle">NCU</text><text x="60" y="86" fill="#${t}" font-size="13" font-weight="bold" text-anchor="middle">中大</text></svg>`;
const cardSVG=(w=90)=>`<svg viewBox="0 0 120 110" width="${w}"><rect x="6" y="22" width="108" height="68" rx="9" fill="#2a9d8f" stroke="#fff" stroke-width="3"/><rect x="6" y="36" width="108" height="10" fill="#ffffff55"/><circle cx="94" cy="72" r="9" fill="#ffd43b"/><text x="16" y="76" fill="#fff" font-size="16" font-weight="bold">悠遊卡</text></svg>`;
let owned=[],wearing='';try{owned=JSON.parse(localStorage.getItem('ncuTees'))||[];wearing=localStorage.getItem('ncuWear')||'';if(localStorage.getItem('ncuVouchers')){if(!owned.includes('card'))owned.push('card');localStorage.setItem('ncuTees',JSON.stringify(owned));localStorage.removeItem('ncuVouchers')}}catch(e){}  // 舊版拿過禮券＝進過前三名，換成悠遊卡
function wearLook(){
 const t=TEES.find(t=>t[0]===wearing&&owned.includes(t[0])),c=color(t?t[2]:'2b6cb0');
 const attribute=me.mesh.geometry.attributes.color,arr=attribute.array;
 for(let i=0;i<me.cloth.length;i+=2){
  const j=me.cloth[i],k=me.cloth[i+1];arr[j]=c.r*k;arr[j+1]=c.g*k;arr[j+2]=c.b*k
 }
 attribute.needsUpdate=true;me.labels.forEach(o=>o.visible=!!t)
}
function wardDraw(){$('wardopts').innerHTML='';
 const card=(html,name,on,click)=>{let b=document.createElement('button');b.className='tee'+(on?' on':'');b.innerHTML=html+`<span>${name}</span>`;if(click)b.onclick=click;else b.disabled=true;$('wardopts').append(b)};
 card(teeSVG('2b6cb0','ffffff'),'原本的運動服',!wearing,()=>{wearing='';localStorage.setItem('ncuWear','');wearLook();wardDraw()});
 TEES.forEach(([id,name,c,t])=>owned.includes(id)?card(teeSVG(c,t),name,wearing===id,()=>{wearing=id;localStorage.setItem('ncuWear',id);wearLook();wardDraw()}):card('<div class="q">?</div>','尚未取得',false,null));
 owned.includes('card')?card(cardSVG(),'悠遊卡',false,()=>toast('前三名的獎品，收在倉庫裡')):card('<div class="q">?</div>','尚未取得',false,null)}
// 完賽：發紀念衫，前三名另發悠遊卡（都是第一次拿到才算新獎品）；回傳要顯示的文字
function awardRun(rank){let got=[];if(!owned.includes('run')){owned.push('run');got.push(teeSVG('1c5fa8','ffd43b',80)+'<b>中大紀念衫</b>')}
 if(rank<=3&&!owned.includes('card')){owned.push('card');got.push(cardSVG(80)+'<b>悠遊卡</b>')}
 localStorage.setItem('ncuTees',JSON.stringify(owned));return got}
$('wardbtn').onclick=()=>{document.body.classList.add('wardrobe');wardDraw()};$('wardok').onclick=()=>document.body.classList.remove('wardrobe');
wearLook();
