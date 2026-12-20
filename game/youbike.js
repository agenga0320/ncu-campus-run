// YouBike：走進站（離站體外框 2.5 m 內）出現「借車」／騎車時出現「還車」；要有悠遊卡（倉庫裡的獎品）才能借。騎車速度是跑步的 3 倍（loop.js）
let riding=false;
// 路跑時看得到的自己的單車：掛在 runner 底下，騎車時以腳踏軸為基準計算膝踝角度
const myBike=new T.Group();{const M=c=>new T.MeshLambertMaterial({color:color(c)}),Y=M('ffbd09'),K=M('242c34'),W=M('faf8ee');
 const add=(geo,m,x,y,z,rx=0,ry=0)=>{const o=new T.Mesh(geo,m);o.position.set(x,y,z);o.rotation.set(rx,ry,0);myBike.add(o)};
 for(const z of [-.52,.52])add(new T.TorusGeometry(.29,.035,8,32),K,0,.325,z,0,Math.PI/2);
 add(new T.BoxGeometry(.06,.06,.9),Y,0,.5,0,-.15);add(new T.BoxGeometry(.06,.6,.06),Y,0,.62,-.18,-.25);add(new T.BoxGeometry(.06,.75,.06),W,0,.68,.42,.3);
 add(new T.BoxGeometry(.18,.06,.26),K,0,.95,-.22);add(new T.BoxGeometry(.56,.04,.04),K,0,1.05,.36);add(new T.BoxGeometry(.34,.18,.3),W,0,.85,.6)}
// 連接車架與踏板軸。
{const tube=new T.Mesh(new T.CylinderGeometry(.019,.019,.188,9),new T.MeshLambertMaterial({color:0xfbb721}));
 tube.position.set(0,.438,.15);myBike.add(tube)}
const bikeCrank=new T.Group();bikeCrank.position.set(0,.36,.15);myBike.add(bikeCrank);
for(const k of [-1,1]){
 const crank=new T.Mesh(new T.BoxGeometry(.023,.155,.026),new T.MeshLambertMaterial({color:0x494849}));
 crank.position.set(k*.076,-k*.0775,0);
 const pedalAxle=new T.Mesh(new T.CylinderGeometry(.017,.017,.09,8),crank.material);
 pedalAxle.rotation.z=Math.PI/2;pedalAxle.position.set(k*.102,-k*.155,0);
 bikeCrank.add(crank,pedalAxle)
}
myBike.visible=false;runner.add(myBike);
function setRiding(on){riding=on;myBike.visible=on;document.body.classList.toggle('riding',on);padRun=false;keys.Space=false;toast(on?'借到 YouBike 了！':'已還車')}
{const btn=document.createElement('button');btn.id='ubbtn';btn.className='actbtn';document.body.append(btn);
 const inStation=()=>(D.youbike||[]).some(([x0,y0,x1,y1])=>Math.hypot(Math.max(x0-X,0,X-x1),Math.max(y0-Y,0,Y-y1))<2.5);
 btn.onclick=()=>{if(riding)return setRiding(false);if(!owned.includes('card'))return talkStart([['我','可惜沒有悠遊卡⋯⋯']]);setRiding(true)};
 setInterval(()=>{btn.textContent=riding?'還車':'借車';btn.style.display=!over&&!talkLines&&!cut&&!ko&&inStation()?'block':'none'},150)}
