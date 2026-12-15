// 方塊人（主角、NPC、主持人共用）
// 方塊人：腿、手臂掛在髖、肩的支點上才能擺動。玩家與 NPC 共用
function figure(shirt,shorts,skin,hair){const g=new T.Group(),part=(c,w,h,d,x,y,z,parent=g)=>{let o=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshLambertMaterial({color:color(c)}));o.position.set(x,y,z);o.castShadow=true;parent.add(o);return o},
 limb=(c,w,h,x,y)=>{let p=new T.Group();p.position.set(x,y,0);g.add(p);part(c,w,h,w,0,-h/2,0,p);return p};
 part(shirt,.42,.56,.24,0,1.2,0);part(shorts,.42,.22,.26,0,.88,0);part(skin,.24,.25,.24,0,1.63,0);part(hair,.26,.08,.26,0,1.77,0);
 const legs=[-.1,.1].map(x=>{let l=limb(skin,.14,.8,x,.92);part(shorts,.16,.3,.16,0,-.12,0,l);part('f4f4f0',.16,.1,.28,0,-.82,.05,l);return l}),
  arms=[-.28,.28].map(x=>{let a=limb(skin,.11,.62,x,1.45);part(shirt,.13,.2,.13,0,-.08,0,a);return a});
 g.visible=false;S.add(g);return{g,legs,arms}}
function swing(f,ph,amp){let sw=amp*Math.sin(ph);for(let i=0;i<2;i++){f.legs[i].rotation.x=i?-sw:sw;f.arms[i].rotation.x=(i?sw:-sw)*.9}}
const me=figure('2b6cb0','1f2a36','e8bd96','2a1d17'),runner=me.g;let ph=0,face=0;
