// 所有路跑角色共用。公尺、Y 朝上、+Z 朝前。截面依髖、膝、踝、肩、肘分配骨骼權重。
// 柔和的接觸陰影補足遠距方向光在鞋底附近的解析度。
const contactShadow=(()=>{
 const canvas=document.createElement('canvas');canvas.width=canvas.height=64;
 const ctx=canvas.getContext('2d'),fade=ctx.createRadialGradient(32,32,0,32,32,32);
 fade.addColorStop(0,'rgba(23,18,28,.38)');fade.addColorStop(.5,'rgba(23,18,28,.16)');fade.addColorStop(1,'rgba(23,18,28,0)');
 ctx.fillStyle=fade;ctx.fillRect(0,0,64,64);
 const mesh=new T.Mesh(new T.PlaneGeometry(.74,.59),new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1}));
 mesh.position.set(0,.014,.025);mesh.rotation.x=-Math.PI/2;return mesh
})();
const peopleMaterial=new T.MeshPhongMaterial({vertexColors:true,skinning:true,specular:0x090909,shininess:16});
const jerseyAssets=new Map(),personGeometry=new Map();
const micHandle=new T.Mesh(new T.CylinderGeometry(.017,.013,.18,10),new T.MeshPhongMaterial({color:0x25262a}));
const micTop=new T.Mesh(new T.SphereGeometry(.035,14,9),new T.MeshPhongMaterial({color:0x494a51}));
function figure(shirt,shorts,skin,hair,role='runner',id=0){
 const g=new T.Group(),bones=[],abs=[],legs=[],knees=[],feet=[],arms=[],elbows=[];
 const slim=role==='host'||role==='staff'||(role!=='vice'&&role!=='guard'&&id%4===1);
 const guard=role==='guard',suit=role==='vice',vest=role==='marshal',formal=guard||suit;
 const width=slim?.91:role==='pro'?1.06:1,hipX=slim?.097:.095,shoulder=.19*width;
 function joint(name,parent,x,y,z=0){
  const b=new T.Bone();b.name=name;b.slot=bones.length;bones.push(b);
  const p=new T.Vector3(x,y,z);abs.push(p);b.position.copy(p);
  if(parent){b.position.sub(abs[parent.slot]);parent.add(b)}
  return b
 }
 const hip=joint('hips',null,0,.94),chest=joint('spine',hip,0,1.02),head=joint('head',chest,0,1.515);
 for(const k of [-1,1]){
  const l=joint('thigh'+k,hip,k*hipX,.94),n=joint('knee'+k,l,k*hipX,.51);
  legs.push(l);knees.push(n);feet.push(joint('foot'+k,n,k*hipX,.09));
  const a=joint('upperArm'+k,chest,k*shoulder,1.422);
  arms.push(a);elbows.push(joint('elbow'+k,a,k*shoulder,1.12))
 }
 const key=[shirt,shorts,skin,hair,role,id].join('/');
 let data=personGeometry.get(key);
 if(!data){
  const pos=[],rgb=[],ix=[],far=[],weights=[],indices=[],cloth=[],tau=2*Math.PI;
  const tone=(v,f=1)=>(typeof v==='string'?color(v):v).clone().multiplyScalar(f);
  const face=tone(skin,1.02),shade=tone(skin,.74),clothDark=tone(shirt,.72),edge='e1e7e6',black='20242a';
  function vtx(x,y,z,c,b,t=1){
   pos.push(x,y,z);const pair=typeof b==='function'?b(y,x,z):[b],w=pair[2]||0;
   indices.push(pair[0].slot,(pair[1]||pair[0]).slot,0,0);weights.push(1-w,w,0,0);
   if(c===shirt&&role==='player')cloth.push(rgb.length,t);
   const col=typeof c==='string'?color(c):c;rgb.push(col.r*t,col.g*t,col.b*t);
  }
  // 遠景共用位置、法線及骨架。只重排索引，略去指尖、五官和細飾。
  function distantRings(start,n,rows){
   if(!rows.some(row=>row[1]>.021||row[2]>.03))return;
   const step=n>=18?3:2,first=[],last=[],count=Math.ceil(n/step);
   let previous;
   for(let j=0;j<rows.length;j++){
    if(rows.length>6&&j%2===1&&j<rows.length-1)continue;
    const base=start+j*n;
    for(let i=0;i<count;i++){
     const a=i*step,b=((i+1)%count)*step;
     if(!j)first.push(base+a);
     if(j===rows.length-1)last.push(base+a);
     if(j)far.push(previous+a,previous+b,base+a,previous+b,base+b,base+a)
    }
    previous=base
   }
   for(let i=1;i<count-1;i++)far.push(first[0],first[i+1],first[i],last[0],last[i],last[i+1])
  }
  // 共用相鄰橢圓環頂點，讓輪廓、法線與關節彎曲平滑連續。
  function loft(b,c,x,rows,n=12,shape=null){
   const start=pos.length/3;
   for(let j=0;j<rows.length;j++){
    const [y,w,d,z=0,dx=0]=rows[j];
    for(let i=0;i<n;i++){
     const a=tau*i/n,u=Math.sin(a),v=Math.cos(a),p=[x+dx+w*u,y,z+d*v,1];
     if(shape)shape(p,u,v,j,a);vtx(p[0],p[1],p[2],c,b,p[3]);
     if(j){const l=start+(j-1)*n+i,r=start+(j-1)*n+(i+1)%n;ix.push(l,r,l+n,r,r+n,l+n)}
    }
   }
   distantRings(start,n,rows);
   const top=start+(rows.length-1)*n;
   for(let i=1;i<n-1;i++)ix.push(start,start+i+1,start+i,top,top+i,top+i+1);
  }
  function oval(b,c,x,y,z,w,h,d,n=10,m=6,tilt=0){
   const rows=[];for(let j=0;j<=m;j++){const a=(j/m-.5)*3.115,r=Math.cos(a);rows.push([y+h*Math.sin(a),w*r,d*r,z])}
   loft(b,c,x,rows,n,tilt?(p)=>{p[1]+=(p[0]-x)*tilt}:null)
  }
  function rod(b,c,a,d,r,n=7){
   const A=new T.Vector3(...a),D=new T.Vector3(...d),w=D.clone().sub(A).normalize(),
    u=w.clone().cross(Math.abs(w.y)<.94?new T.Vector3(0,1,0):new T.Vector3(1,0,0)).normalize(),v=w.clone().cross(u),s=pos.length/3;
   for(const q of [A,D])for(let i=0;i<n;i++){
    const t=tau*i/n,p=q.clone().addScaledVector(u,r*Math.cos(t)).addScaledVector(v,r*Math.sin(t));vtx(p.x,p.y,p.z,c,b)
   }
   for(let i=0;i<n;i++){let l=s+i,h=s+(i+1)%n;ix.push(l,h,l+n,h,h+n,l+n)}
   for(let i=1;i<n-1;i++)ix.push(s,s+i+1,s+i,s+n,s+n+i,s+n+i+1)
  }
  const smooth=(a,b)=>Math.min(1,Math.max(0,a/b));
  const spine=y=>[hip,chest,smooth(y-.94,.18)];
  const waist=slim?.135:formal?.176:.154;
  // 運動服略收腰，胸、肩和領口分別取截面。
  loft(spine,shirt,0,[[.922,.18,.126],[.95,.178,.123],[.977,.169,.116],[1.005,.174,.115],[1.05,.166,.11],[1.11,waist,.108],[1.2,waist+.009,.114],[1.285,.185*width,.119,.004],[1.35,.198*width,.12,.004],[1.405,.211*width,.109],[1.442,.207*width,.092],[1.467,.167*width,.08],[1.495,.077,.071]],24,
   (p,u,v,j,a)=>{p[3]=j===0?.72:j===2?.84:1;if(j<6)p[2]+=.003*Math.cos(7*a+j*.33);if(Math.abs(u)>.94&&j<9)p[3]*=.75});
  loft(chest,formal?edge:clothDark,0,[[1.478,.096,.079],[1.493,.081,.075],[1.503,.069,.068]],20);
  loft(chest,shade,0,[[1.47,.063,.06],[1.555,.052,.054],[1.607,.061,.059]],16);
  loft(hip,shorts,0,[[.827,.134,.083,-.004],[.868,.166,.104,-.004],[.914,.174,.115,-.005],[.968,.163,.102]],18);
  if(formal)loft(hip,black,0,[[.921,.181,.128],[.965,.181,.128]],20);
  for(let i=0;i<2;i++){
   const k=i?1:-1,l=legs[i],n=knees[i],x=hipX*k,foot=feet[i],a=arms[i],e=elbows[i],ax=shoulder*k;
   const leg=y=>y>.817?[l,hip,smooth(y-.817,.144)]:[n,l,smooth(y-.445,.13)];
   const arm=y=>y>1.368?[a,chest,smooth(y-1.368,.145)]:[e,a,smooth(y-1.07,.108)];
   loft(leg,formal?shorts:skin,x,[[.068,.034,.039],[.11,.037,.046],[.18,.036,.041],[.283,.047,.056,-.012],[.357,.057,.068,-.014],[.432,.053,.059,-.006],[.49,.05,.056,.006],[.525,.053,.06,.006],[.582,.058,.069],[.698,.072,.086],[.793,.074,.083],[.897,.07,.079]],12,
    (p,u,v,j)=>{if(formal){p[0]+=.014*u;p[2]+=.014*v;p[3]=j===1||j===5?.78:1}});
   if(!formal){
    const hem=role==='pro'?.722:.655+.018*(id%3);
    loft(leg,shorts,x,[[hem,.087,.098],[hem+.024,.085,.097],[.794,.088,.108],[.87,.093,.113,-.005],[.928,.083,.102,-.005]],14);
    loft(leg,edge,x,[[hem+.008,.088,.099],[hem+.016,.088,.099]],14);
    const h=.161+.019*(id%4);
    loft(n,'ecece5',x,[[.075,.041,.043],[.13,.04,.047],[h,.042,.049]],12);
    loft(n,shorts,x,[[h-.019,.043,.05],[h-.009,.043,.05]],12)
   }
   loft(foot,formal?black:'dfdeda',x,[[.002,.048,.119,.047],[.014,.058,.135,.05],[.034,.059,.136,.05]],14,(p,u,v)=>{p[1]+=.016*Math.max(0,v)**3});
   loft(foot,formal?'242326':id%2?'343e50':'d9dee3',x,[[.028,.058,.135,.05],[.061,.056,.131,.051],[.078,.054,.107,.028],[.112,.047,.067,-.004],[.119,.046,.059,-.009]],14);
   if(!formal){
    for(const side of [-1,1])rod(foot,shirt,[x+side*.051,.055,-.002],[x+side*.056,.069,.064],.009);
    for(let j=0;j<3;j++)rod(foot,edge,[x-.03,.108-j*.009,.059+j*.021],[x+.03,.108-j*.009,.059+j*.021],.004)
   }
   loft(arm,formal?shirt:skin,ax,[[.856,.026,.024],[.903,.029,.032],[1.014,.039,.043],[1.08,.041,.044],[1.116,.034,.038],[1.154,.036,.041],[1.244,.047,.051],[1.348,.05,.055],[1.404,.044,.049],[1.437,.027,.034]],12,
    (p,u,v)=>{if(formal){p[0]+=.012*u;p[2]+=.012*v}});
   const sleeve=vest?'27364a':shirt;
   loft(arm,sleeve,ax,[[1.249,.059,.068],[1.277,.061,.068],[1.389,.066,.078],[1.435,.063,.071,0,-.007*k],[1.467,.036,.045,0,-.026*k]],14);
   loft(arm,formal?edge:vest?edge:clothDark,ax,formal?[[.855,.041,.042],[.88,.041,.043]]:[[1.249,.061,.069],[1.265,.062,.07]],12);
   // 手掌、拇指與微彎指節
   loft(e,skin,ax,[[.776,.022,.034],[.808,.027,.041],[.85,.023,.03],[.88,.022,.023]],10);
   for(let j=0;j<4;j++){
    const z=.024-j*.017,dy=[.006,0,.004,.014][j];
    oval(e,skin,ax-.006*k,.767+dy,z,.014,.033,.011,7,4);
    oval(e,skin,ax-.021*k,.746+dy,z,.015,.013,.01,6,4)
   }
   oval(e,skin,ax-.022*k,.807,.031,.015,.039,.016,8,5,k*.45);
   if(!formal){
    rod(chest,edge,[k*.084,1.493,.025],[k*.189*width,1.459,.024],.006);
    rod(chest,edge,[k*.084,1.493,-.024],[k*.189*width,1.459,-.024],.006)
   }
  }


  // 臉部截面從下巴、下顎到顴骨與額頭，正面略平、後腦向後延伸。
  const jaw=(slim?.93:1)+.022*(id%5-2),fw=(slim?.97:1)+.011*((id*3)%5-2);
  loft(head,face,0,[[1.517,.023,.03,.048],[1.525,.042*jaw,.049,.033],[1.544,.059*jaw,.067,.018],[1.574,.072*jaw,.081,.006],[1.608,.081,.091,-.001],[1.631,.082,.094,-.008],[1.653,.081,.096,-.007],[1.69,.081,.093,-.007],[1.721,.072,.083,-.008],[1.746,.048,.057,-.009],[1.756,.016,.024,-.009]],24,
   (p,u,v,j)=>{p[0]*=fw;if(v>0){p[2]+=(.022+.008*(fw-1))*u*u*v;p[3]=j===5?.89:j===0?.68:j===1?.89:1}else p[3]=.87});
  const lip=tone(skin,.54);lip.g*=.62;lip.b*=.78;
  for(const k of [-1,1]){
   oval(head,skin,k*.08*fw,1.61,-.004,.013,.027,.016);
   oval(head,shade,k*.084*fw,1.61,.004,.008,.017,.011);
   const x=k*.032;
   oval(head,'56352b',x,1.628,.082,.017,.0064,.004,12,5,k*.105);
   oval(head,'e6d7c7',x,1.6265,.083,.0148,.0048,.0039,12,5,k*.095);
   oval(head,'38241e',x,1.627,.086,.0055,.005,.0026);
   oval(head,'191518',x,1.627,.087,.0037,.004,.002);
   oval(head,'fff8ec',x-.0016,1.629,.089,.0013,.0012,.0009,6,4);
   oval(head,hair,k*.032,1.646,.083,.022,.0038,.0046,12,5,k*.12);
   oval(head,hair,k*.052,1.646,.074,.01,.0027,.003,8,5,-k*.25);
   if(slim)oval(head,'edbd73',k*.084,1.588,.006,.004,.006,.005,7,4)
  }
  loft(head,skin,0,[[1.586,.007,.01,.088],[1.592,.015,.012,.092],[1.598,.011,.016,.095],[1.611,.008,.011,.089],[1.639,.006,.005,.084]],12);
  for(const k of [-1,1])oval(head,shade,k*.007,1.591,.101,.0035,.002,.002,7,4);
  oval(head,lip,0,1.564,.088,.021,.0038,.0032,14,5);
  const lower=tone(skin,.86);lower.g*=.79;
  oval(head,lower,0,1.559,.087,.017,.0041,.0037,12,5);
  for(const k of [-1,1])rod(head,lip,[k*.016,1.564,.088],[k*.024,1.567,.085],.0018);
  // 沿額角、耳際與頸後裁切髮際。長短髮、髮束與灰鬢角依角色固定。
  const style=id%5,part=style%2?1:-1;
  const rows=Array.from({length:8},(_,j)=>[j,1,1]);
  loft(head,hair,0,rows,30,(p,u,v,j,a)=>{
   const fringe=slim?.026:style===2?.031:.017;
   const base=v<0?1.61+.061*v:1.61+.072*Math.pow(v,.45)-fringe*Math.max(0,1-Math.abs(u*part-.42)*2.2);
   const y=base+(1.783-base)*j/7;
   const r=Math.sqrt(Math.max(.001,1-Math.pow((y-1.647)/.138,2)));
   p[0]=u*r*(slim?.098:.096)*fw+part*.008*(j/7)**3;
   p[1]=y+(j===0?.006*Math.sin(7*a):0);
   p[2]=-.012+v*r*(v>0?.12:.119);
   p[3]=.82+.26*Math.cos(a*11+j*.28)+(j>3?.18:0)
  });
  if(slim){
   oval(head,hair,0,1.624,-.117,.056,.05,.05,12);
   if(id%3===1||role==='host'||vest||role==='staff'){
    loft(head,hair,0,[[1.378,.014,.02,-.159],[1.43,.039,.032,-.152],[1.505,.046,.039,-.136],[1.577,.042,.042,-.136],[1.641,.032,.03,-.133]],14);
    oval(head,clothDark,0,1.607,-.138,.043,.011,.039)
   }else oval(head,hair,0,1.701,-.108,.052,.063,.056)
  }else if(style!==0&&!guard&&!vest){
   for(let i=0;i<5;i++)oval(head,tone(hair,.87+.09*i),part*(i-2)*.022,1.715+.007*Math.sin(i),.052-.005*Math.abs(i-2),.029,.044,.037,9,5,part*.64)
  }
  if(!slim&&!guard&&!suit&&!vest&&style===0){
   // 短髮往側邊梳，髮束沿額頭延展。
   for(let i=0;i<5;i++)oval(head,tone(hair,.78+.085*i),-.039+.015*i,1.711+.004*i,.058+.004*i,.042,.036,.034,11,6,.41)
  }
  if(suit||(!guard&&id%9===4)){
   for(const k of [-1,1]){
    for(let j=0;j<14;j++){
     const p=t=>[k*(.033+.024*Math.cos(t)),1.626+.016*Math.sin(t),.096-.005*Math.cos(t)];
     rod(head,'343336',p(j*tau/14),p((j+1)*tau/14),.00185,5)
    }
    rod(head,black,[k*.057,1.632,.091],[k*.085,1.632,-.003],.002)
   }
   rod(head,black,[-.01,1.632,.101],[.01,1.632,.101],.002)
  }
  if(guard||vest||role==='staff'){
   const cap=guard?'182943':vest?'e2f853':'f5bd35';
   loft(head,cap,0,[[1.666,.101,.123,-.01],[1.69,.104,.126,-.01],[1.742,.099,.117,-.006],[1.786,.07,.084],[1.801,.03,.039]],20);
   oval(head,cap,0,1.677,.109,.096,.009,.075,16,4);
   oval(head,guard?'d7b36a':edge,0,1.714,.116,.017,.019,.004)
  }
  if(formal){
   for(const k of [-1,1]){
    rod(chest,guard?'1a2b40':'dddeda',[.055*k,1.49,.057],[.089*k,1.408,.098],.015);
    if(suit){
     rod(chest,'343943',[.094*k,1.451,.066],[.065*k,1.385,.124],.017);
     rod(chest,'343943',[.065*k,1.385,.124],[.014*k,1.256,.123],.018)
    }
    if(guard)rod(chest,black,[.091*k,1.46,0],[.19*k,1.443,0],.012)
   }
   if(suit)loft(chest,'843443',0,[[1.19,.002,.007,.12],[1.21,.022,.009,.122],[1.398,.011,.01,.117],[1.428,.018,.009,.107]],6);
   else {
    oval(chest,'e1b468',.098,1.356,.111,.022,.026,.006);
    rod(chest,edge,[-.12,1.353,.102],[-.067,1.353,.119],.007);
    for(let j=0;j<6;j++)oval(chest,'a4aeb4',0,1.066+j*.066,.113+.012*Math.sin(j*.52),.005,.005,.005,7,4);
    oval(hip,'afada5',0,.944,.129,.033,.018,.006)
   }
  }
  if(vest){
   for(const y of [1.09,1.19])loft(spine,'e4e7df',0,[[y,waist+.013,.117],[y+.038,waist+.016,.121]],18);
   for(const k of [-1,1])for(const z of [-1,1]){
    rod(chest,'e4e7df',[k*.113,1.21,z*.096],[k*.113,1.399,z*.102],.017);
    rod(chest,'e4e7df',[k*.113,1.399,z*.102],[k*.113,1.482,0],.017)
   }
  }
  if(role==='staff'||role==='host'){
   for(const k of [-1,1]){
    rod(chest,'202f41',[k*.078,1.466,.071],[k*.053,1.393,.12],.005);
    rod(chest,'202f41',[k*.053,1.393,.12],[k*.012,1.268,.136],.005)
   }
   loft(chest,'faf5e6',0,[[1.18,.036,.006,.133],[1.27,.036,.006,.133]],8);
   rod(chest,'278795',[-.029,1.251,.14],[.029,1.251,.14],.008)
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
  geo.setAttribute('skinIndex',new T.Uint16BufferAttribute(indices,4));
  geo.setAttribute('skinWeight',new T.Float32BufferAttribute(weights,4));
  geo.setIndex(ix);geo.computeVertexNormals();geo.boundingSphere=new T.Sphere(new T.Vector3(0,1,0),1.65);
  const distant=new T.BufferGeometry();
  for(const [name,attr] of Object.entries(geo.attributes))distant.setAttribute(name,attr);
  distant.setIndex(far);distant.boundingSphere=geo.boundingSphere;
  data={geo,distant,cloth};personGeometry.set(key,data)
 }
 const mesh=new T.SkinnedMesh(data.geo,peopleMaterial);
 mesh.name=role+'-'+id;mesh.add(hip);mesh.bind(new T.Skeleton(bones));mesh.castShadow=true;mesh.frustumCulled=true;
 const shadow=contactShadow.clone();g.add(mesh,shadow);g.visible=false;S.add(g);
 const scale=role==='player'?1:role==='host'?.957:role==='vice'?.973:.935+((id*13+3)%12)*.009;
 const build=role==='runner'?((id*7)%9-4)*.023:0;
 g.scale.set(scale*(1+build),scale,scale*(1+build));
 const f={g,hip,chest,head,legs,knees,feet,arms,elbows,mesh,role,id,data,shadow,cloth:data.cloth};
 if(role==='pro')jersey(f,'體保生','ffffff');
 if(role==='player')jersey(f,'NCU','ffd43b');
 if(role==='host'){
  const m=new T.Group(),grip=micHandle.clone(),top=micTop.clone();
  top.position.y=.108;m.add(grip,top);m.position.set(-.015,-.328,.016);m.rotation.x=1.99;elbows[1].add(m);f.mic=m
 }
 swing(f,0,0);return f
}


// 字樣用弧面貼合胸背，跟著軀幹轉動，並與換裝共用。
function jersey(f,text,ink){
 const key=text+ink;
 if(!jerseyAssets.has(key)){
  const cv=document.createElement('canvas');cv.width=512;cv.height=160;
  const ctx=cv.getContext('2d');ctx.fillStyle='#'+ink;ctx.textAlign='center';ctx.textBaseline='middle';
  ctx.font='bold 124px Microsoft JhengHei, sans-serif';ctx.fillText(text,256,81);
  const map=new T.CanvasTexture(cv);map.encoding=T.sRGBEncoding;
  const geo=new T.PlaneGeometry(.302,.094,14,2),p=geo.attributes.position;
  for(let i=0;i<p.count;i++){const x=p.getX(i);p.setZ(i,.131*Math.sqrt(1-(x/.204)**2))}
  jerseyAssets.set(key,[geo,new T.MeshBasicMaterial({map,transparent:true,depthWrite:false})])
 }
 f.labels=[1,-1].map(k=>{const t=new T.Mesh(...jerseyAssets.get(key));t.rotation.y=k===1?0:Math.PI;
  t.position.set(0,.297,.004);f.chest.add(t);return t})
}
// 兩段腿部逆運動學。腳底為 y=0，踝離鞋底 9 公分。
function plantFoot(f,i,z,y,pitch=0){
 const h=f.hip.position.y-y,d=Math.hypot(h,z),a=.43,b=.42;
 const bend=Math.acos(Math.max(-1,Math.min(1,(d*d-a*a-b*b)/(2*a*b))));
 const thigh=-Math.atan2(z,h)-Math.atan2(b*Math.sin(bend),a+b*Math.cos(bend));
 f.legs[i].rotation.x=thigh;f.knees[i].rotation.x=bend;f.feet[i].rotation.x=pitch-thigh-bend
}
function swing(f,ph,amp){
 f.shadow.visible=f.mesh.geometry===f.data.geo;
 const run=amp>.55,moving=amp>0,s=moving?Math.sin(ph):0,c=moving?Math.cos(ph):0;
 const lean=run?.19:moving?.066:0;
 f.hip.position.set(0,moving?(run?.856+.039*Math.cos(2*ph):.91+.014*Math.cos(2*ph)):.94,0);
 f.chest.rotation.set(lean,.13*s*amp,.025*c*amp,'YXZ');
 f.head.rotation.set(-lean*.73,-s*.11*amp,0);
 for(let i=0;i<2;i++){
  const k=i?1:-1,angle=ph+i*Math.PI;
  const reach=Math.cos(angle),lift=Math.max(0,-Math.sin(angle)),back=Math.max(0,-Math.cos(angle));
  const z=(run?.348:.223)*reach-(run?.14:.035)*lift;
  const pitch=run?lift*(.7+back*.8):lift*(.35+back*.42);
  const minH=Math.sqrt(Math.max(0,.849*.849-z*z));
  if(moving)plantFoot(f,i,z,Math.max(.09+(run?.241:.098)*lift*(.55+back)+.15*Math.sin(pitch),f.hip.position.y-minH),pitch);
  else plantFoot(f,i,0,.09);
  f.arms[i].rotation.set(moving?(run?.37:.097)+(run?.74:.4)*reach:.088,0,k*(run?.14:.105));
  f.elbows[i].rotation.set(run?-1.37-.16*reach:moving?-.37-.14*reach:-.183,0,0)
 }
}
// 靜止時輕微呼吸、轉頭，避免改動導航員的指向或玩家的移動座標。
function personIdle(f,t){
 const phase=t*1.85+f.id*1.621;
 f.chest.rotation.x=.018+.014*Math.sin(phase);
 f.head.rotation.y=.106*Math.sin(.67*phase);
 f.head.rotation.x=-.018+.026*Math.cos(.92*phase);
 f.head.rotation.z=.035*Math.sin(.81*phase)
}
function personDetail(f,distance){
 const far=distance>15;
 f.shadow.visible=!far;
 f.mesh.geometry=far?f.data.distant:f.data.geo;
 if(f.labels)for(const t of f.labels)t.visible=!far
}
function hostPose(f,t,talking){
 swing(f,0,0);
 f.head.rotation.set(.035*Math.cos(t*5),.12*Math.sin(t*1.5),0);
 if(talking){
  f.arms[1].rotation.set(-.695,0,-.19);f.elbows[1].rotation.set(-2.21,0,-.306);
  f.arms[0].rotation.set(-.33-.24*Math.sin(t*4),0,-.31);
  f.elbows[0].rotation.x=-.91-.3*Math.sin(t*4);
 }
}
// 綁鞋帶與扶車把的目標以人物局部座標給定。兩個動作都只沿 X 軸俯身。
function reachHand(f,i,x,y,z){
 const tilt=f.chest.rotation.x,arm=f.arms[i].position;
 const dx=x-arm.x,dy=y-f.hip.position.y-f.chest.position.y-arm.y*Math.cos(tilt);
 const dz=z-f.hip.position.z-arm.y*Math.sin(tilt);
 const upper=-f.elbows[i].position.y,lower=.326;
 const bend=-Math.acos(T.MathUtils.clamp((dx*dx+dy*dy+dz*dz-upper*upper-lower*lower)/(2*upper*lower),-1,1));
 const length=upper+lower*Math.cos(bend);
 const side=Math.asin(T.MathUtils.clamp(dx/length,-1,1));
 const angle=Math.atan2(-lower*Math.sin(bend),length*Math.cos(side))-Math.atan2(dz,-dy);
 f.arms[i].rotation.set(angle-tilt,0,side);
 f.elbows[i].rotation.x=bend
}
function tieShoes(f,t){
 swing(f,0,0);f.hip.position.set(0,.488,-.15);f.chest.rotation.x=1.445;f.head.rotation.x=.14;
 plantFoot(f,0,.47,.09);plantFoot(f,1,-.362,.233,1.15);
 for(let i=0;i<2;i++){
  const tug=Math.sin(9*t+i*Math.PI);
  reachHand(f,i,-.095+(i?1:-1)*(.044+.012*tug),.12+.01*tug,.398+.014*tug)
 }
}
function pedal(f,t){
 bikeCrank.rotation.x=t;
 swing(f,0,0);f.hip.position.set(0,1.046,-.205);f.chest.rotation.x=.46;f.head.rotation.x=-.34;
 for(let i=0;i<2;i++){
  const a=t+i*Math.PI;
  plantFoot(f,i,.305+.155*Math.sin(a),.47+.155*Math.cos(a),.065);
  reachHand(f,i,i?.22:-.22,1.05,.36)
 }
}
function releasePeople(group){
 group.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.dispose()});
 S.remove(group)
}


// 警衛的勤務帽、襯衫、長褲和徽章由同一骨架建立。
const guards=[];
for(const [x,y,dx,dy] of D.guards||[]){
 const id=guards.length,rot=Math.atan2(dx,-dy);
 const f=figure('2c3e66','1f2a36',['e0b48e','d9a87e','e8bd96'][id%3],'202127','guard',id);
 guards.push({f,x,y,rot});f.g.position.set(x,ground(x,y),-y);f.g.rotation.y=rot
}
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
const me=figure('2b6cb0','1f2a36','e8bd96','2a1d17','player'),runner=me.g;let ph=0,face=0;
