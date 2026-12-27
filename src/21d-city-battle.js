// ---------- city battle (V353): the squad fight on the grand avenue of map 2, staged like a short film scene ----------
// CB (declared in 09d6d) is the switch. A round: cbStart -> cbIntro (three camera cuts: the enemy column drives out from the tower, the hero
// arrives and transforms, the enemies transform) -> the ordinary squad fight -> cbGame's slow last blow -> the result screen.
// CB.mov: the CPU plays the hero too and cbCam cuts between camera angles (a scene to watch or to film); otherwise the player's own camera runs.
// The black pylons between r 300 and 1600 break (cbHit from breakNear): stump, two big pieces across the road, the top shatters (cbFall).
const CBS=Math.SQRT1_2,cbP=(r,u)=>[OW2X+CBS*r+CBS*u,OW2Z+CBS*r-CBS*u],cbR=(x,z)=>[(x-OW2X+z-OW2Z)*CBS,(x-OW2X-z+OW2Z)*CBS];
const CBK={n:6,hp:110,cut:[[9,.25,.15],[27,-.3,.2],[45,.2,-.25]],py:new Map(),used:[],G:null,I:[],rub:null,R:[],ri:0,cars:null,CL:[]};
// ---- the broken pylon's parts: the model cut by slanted planes, the cuts closed with rough concrete ----
function cbClip(tris,pl,up){const out=[],f=v=>(v[1]-(pl[0]+pl[1]*v[0]+pl[2]*v[2]))*up;
  for(const T of tris){const P=[];for(let i=0;i<3;i++){const a=T[i],b=T[(i+1)%3],fa=f(a),fb=f(b);if(fa>=0)P.push(a);if(fa>=0!==fb>=0){const t=fa/(fa-fb);P.push(a.map((q,k)=>q+(b[k]-q)*t))}}
    for(let i=1;i+1<P.length;i++)out.push([P[0],P[i],P[i+1]])}return out}
function cbCap(pl,up,L){const rect=[[-5.6,6.2,3.7],[-6.7,-5.5,3.2]];if(pl[0]<40)rect.push([6.1,8.4,2.3]);const h=(x,z)=>pl[0]+pl[1]*x+pl[2]*z;
  for(const [x0,x1,zz] of rect){const nx=x1-x0>5?7:1,nz=x1-x0>5?5:2,V=[];for(let i=0;i<=nx;i++)for(let j=0;j<=nz;j++){const x=lerp(x0,x1,i/nx),z=lerp(-zz,zz,j/nz),e=i&&j&&i<nx&&j<nz;V.push([x,h(x,z)+(e?up*(-.2+1.5*Math.abs(Math.sin(i*12.9+j*78.2+pl[0])*43.7%1)):0),z])}
    for(let i=0;i<nx;i++)for(let j=0;j<nz;j++){const a=i*(nz+1)+j,b=a+1,c=a+nz+1,d=c+1;for(const t of[[a,b,c],[c,b,d]])L.push(...V[t[0]],...(up>0?[...V[t[1]],...V[t[2]]]:[...V[t[2]],...V[t[1]]]))}}}
function cbBuild(){if(CBK.G)return;const g=CBK.G=new THREE.Group(),n=CBK.n,C=CBK.cut,
    inst=(geo,m,k,sh)=>{const I=new THREE.InstancedMesh(geo,m,k);I.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(k*3).fill(1),3);for(let i=0;i<k;i++)I.setMatrixAt(i,new THREE.Matrix4().makeScale(0,0,0));I.frustumCulled=false;I.castShadow=sh;I.receiveShadow=true;g.add(I);return I};
  const parts=[[null,C[0]],[C[0],C[1]],[C[1],C[2]],[C[2],null],[C[0],null]/* 4: all above the stump, whole while it falls */];CBK.I=parts.map(()=>[]);
  for(const S of GAV.pm){const geo=S.geometry,at=Object.keys(geo.attributes),ix=geo.index,N=ix?ix.count:geo.attributes.position.count,sz=at.map(k=>geo.attributes[k].itemSize),T=[];at.sort((a,b)=>(b==='position')-(a==='position'));
    const vert=i=>{const v=[];for(const k of at){const A=geo.attributes[k],q=[A.getX(i),A.itemSize>1?A.getY(i):0,A.itemSize>2?A.getZ(i):0,A.itemSize>3?A.getW(i):0],c=(A.array||A.data.array).constructor,d=A.normalized?(c===Uint8Array?255:c===Int8Array?127:c===Uint16Array?65535:32767):1;for(let j=0;j<A.itemSize;j++)v.push(q[j]/d)}return v};
    for(let i=0;i<N;i+=3)T.push([0,1,2].map(j=>vert(ix?ix.getX(i+j):i+j)));
    parts.forEach(([lo,hi],k)=>{if(k===3)return;let t=T;if(lo)t=cbClip(t,lo,1);if(hi)t=cbClip(t,hi,-1);if(!t.length)return;const G2=new THREE.BufferGeometry();let o=0;for(const a of at){const s=geo.attributes[a].itemSize,L=[];for(const tr of t)for(const v of tr)for(let j=0;j<s;j++)L.push(v[o+j]);G2.setAttribute(a,new THREE.Float32BufferAttribute(L,s));o+=s}
      CBK.I[k].push(inst(G2,S.material,n,true))})}
  const mc=new THREE.MeshStandardMaterial({color:0x272421,roughness:1,metalness:0,flatShading:true});
  parts.forEach(([lo,hi],k)=>{if(k===3)return;const L=[];if(lo)cbCap(lo,-1,L);if(hi)cbCap(hi,1,L);const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(L,3));q.computeVertexNormals();CBK.I[k].push(inst(q,mc,n,true))});
  const rk=fxdGeo('lump');
  CBK.rub=inst(rk,new THREE.MeshStandardMaterial({color:0x1b1a19,roughness:1,metalness:0,vertexColors:true}),260,true);for(let i=0;i<260;i++)CBK.R.push({s:0});
  if(PV&&PV.NEAR){CBK.cars=PV.NEAR.map(I=>inst(I.geometry,I.material,4,false));CBK.far=PV.MID.map(g=>inst(g,PV.mFar,4,false));/* the full model close by, its light twin further off; one light car throws all the shadows */CBK.shd=inst(PV.far,new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false}),16,true)}
  g.position.set(OW2X,0,OW2Z);g.visible=false;scene.add(g);g.updateMatrixWorld(true);insOwn(g)}
const _cbM=new THREE.Matrix4(),_cbN=new THREE.Matrix4(),_cbQ=new Q4(),_cbV=new V3(),_cbW=new V3(),_cbZ=new THREE.Matrix4().makeScale(0,0,0),_cbF=new V3(),CBPV=[-6.7,9,0];
function cbSet(k,s,M){for(const I of CBK.I[k]){I.setMatrixAt(s,M);I.instanceMatrix.needsUpdate=true}}
function cbRub(x,y,z,vx,vy,vz,s){const q=CBK.R[CBK.ri];CBK.ri=(CBK.ri+1)%260;Object.assign(q,{s,x,y,z,vx,vy,vz,a:Math.random()*6,w:(Math.random()-.5)*9,ax:new V3(Math.random()-.5,Math.random()-.5,Math.random()-.5).normalize(),on:true,k:.6+Math.random()*.7})}
function cbFloor(x,z){const a=x-OW2X,b=z-OW2Z,u=Math.abs(a-b)*CBS,r=(a+b)*CBS;if(r<GAV.R0||r>GAV.R1)return -900;return GAV.Y0+(u<33?0:u<50.5?.7:-900)}
function cbSmoke(x,y,z,sz,life,v=4,lt=1){const a=Math.random()*6.283,q=Math.random()*v;if(lt>1.5)fxAdd('puff',x,y,z,sz*.9,life*1.3,{v:[Math.cos(a)*q,fxR(.5,2.5),Math.sin(a)*q],c:fxTint(),a:.8,drag:1.3});else fxSmoke(x,y,z,sz*.9,life*1.2,{v:[Math.cos(a)*q,fxR(.6,2.4),Math.sin(a)*q]})}
// ---- a blow on a pylon; true when it was touched ----
function cbHit(x,y,z,rad,dx,dz,pow,by){const [r,u]=cbR(x,z),e=u>0?1:-1,i=Math.round((r-GAV.R0)/GAV.L-.5),R=rad+1.3;if(r<300||r>1600||y<GAV.Y0-1||y>GAV.Y0+61)return 0;
  if(Math.abs(r-(GAV.R0+(i+.5)*GAV.L))>5.2+R||Math.abs(Math.abs(u)-GAV.PX)>7+R)return 0;const k=i*2+(e<0?1:0),q=CBK.py.get(k)||{hp:CBK.hp,i,e};CBK.py.set(k,q);if(q.f)return y<GAV.Y0+9?1:0;
  q.hp-=pow<=12?pow*.5:pow;const n=pow>12?5:1;for(let j=0;j<n;j++)cbRub(x-dx,y,z-dz,-dx*4+(Math.random()-.5)*7,2+Math.random()*6,-dz*4+(Math.random()-.5)*7,.16+Math.random()*.3);if(pow>12)puff(x,y,z,4,4,1.2);
  if(q.hp<=0)cbFall(k,q,by);return 1}
function cbFall(k,q,by){const o=CBK.py.get(k^1);if(q.f||CBK.used.length>=CBK.n||(o&&o.f)){q.hp=CBK.hp;return false}/* never both sides of one bay: the road stays open */
  q.f=1;q.t=0;q.th=.02;q.w=.16;q.s=CBK.used.length;q.by=by;CBK.used.push(q);q.k=k;q.M=GAV.py[k];for(const I of GAV.pm){I.setMatrixAt(k,_cbZ);I.instanceMatrix.needsUpdate=true}
  cbSet(0,q.s,q.M);cbSet(4,q.s,q.M);const C=GAV.pc[k];q.c0=C.map(c=>[c.y0,c.h]);C[1].h=GAV.Y0+9;C[2].y0=-999;C[2].h=-998;C.forEach(physDropCol);
  const [x,z]=cbP(GAV.R0+(q.i+.5)*GAV.L,q.e*(GAV.PX-6));q.x=x;q.z=z;for(let j=0;j<7;j++)cbSmoke(x,GAV.Y0+5+Math.random()*6,z,7+Math.random()*5,1.6+Math.random(),4,1.9);sparks2(x,GAV.Y0+9,z,0,.6,0,50,16,1);
  for(let j=0;j<14;j++)cbRub(x,GAV.Y0+7+Math.random()*4,z,(Math.random()-.5)*16,3+Math.random()*9,(Math.random()-.5)*16,.3+Math.random()*.8);
  try{bnoise(1.6,.5,110,.8);tone(48,1.4,'sawtooth',.12,28)}catch(e){}shake=Math.max(shake,.35);CB.last=q;if(CB.mov&&cbNear(x,z)<130)cbShot('fall');return true}
function cbNear(x,z){const P=FIGHTERS[0].P.pos;return Math.hypot(P.x-x,P.z-z)}
// where a big piece comes to rest, in the pylon's own frame: on its broad face, across the road
const CBREST=[[1,18,-19.9,.07],[2,36,-40.4,-.1]];
function cbFallTick(dt){for(const q of CBK.used){if(q.f===1){q.t+=dt;q.w+=1.5*30/52*Math.sin(q.th)*dt;q.th+=q.w*dt;
      _cbM.makeTranslation(CBPV[0],CBPV[1],0).multiply(_cbN.makeRotationZ(q.th)).multiply(_cbN.makeTranslation(-CBPV[0],-CBPV[1],0));q.F=_cbM.clone();_cbM.premultiply(q.M);cbSet(4,q.s,_cbM);
      if(Math.random()<.5)cbRub(q.x,GAV.Y0+9,q.z,(Math.random()-.5)*8,2+Math.random()*4,(Math.random()-.5)*8,.2+Math.random()*.5);if(q.th>1.68)cbCrash(q)}
    else if(q.f===2){q.t+=dt;const u=Math.min(1,q.t/.75),fy=u*u,b=q.t>.75?Math.max(0,.5*Math.sin((q.t-.75)/.3*PI)*(q.t<1.05?1:0)):0;
      for(const [j,cy,x,yaw] of CBREST){const c=_cbV.set(.3,cy,0).applyMatrix4(q.F),qa=new Q4().setFromRotationMatrix(q.F),qb=_cbQ.setFromRotationMatrix(_cbN.set(0,-1,0,0, 0,0,1,0, -1,0,0,0, 0,0,0,1)).premultiply(new Q4().setFromAxisAngle(_cbW.set(0,1,0),yaw));
        qa.slerp(qb,Math.min(1,u*1.15));c.set(lerp(c.x,x,u),lerp(c.y,3.4,fy)+b,lerp(c.z,0,u));_cbM.makeRotationFromQuaternion(qa).multiply(_cbN.makeTranslation(-.3,-cy,0));const E=_cbM.elements;E[12]+=c.x;E[13]+=c.y;E[14]+=c.z;cbSet(j,q.s,_cbM.premultiply(q.M))}
      if(!q.th2&&q.t>.75){q.th2=1;cbLand(q)}if(q.t>1.1)q.f=3}}
  // struck by the top of a falling pylon he is swept out from under it while it comes down (.75 s), he does not jump there
  for(const F of FIGHTERS){const P=F.P,c=P.cbs;if(!c)continue;const left=.72-c.q.t,[a]=cbR(P.pos.x,P.pos.z),rem=(c.r-a)*c.s;if(rem<=0||left<-.5||c.q.f!==2||P.held){P.cbs=null;continue}
    const v=Math.min(46,rem/Math.max(left,.06));P.thr=null;P.vel.set(CBS*c.s*v,0,CBS*c.s*v)}
  let any=false;const I=CBK.rub;for(let i=0;i<260;i++){const q=CBK.R[i];if(!q.on)continue;any=true;q.vy-=30*dt;q.x+=q.vx*dt;q.y+=q.vy*dt;q.z+=q.vz*dt;q.a+=q.w*dt;const g=cbFloor(q.x,q.z)+q.s*.35;
    if(q.y<g){q.y=g;if(q.vy<-5){q.vy*=-.3;q.vx*=.55;q.vz*=.55;q.w*=.5}else q.on=false}else if(q.y<GAV.Y0-60){q.on=false;q.s=0}
    _cbM.compose(_cbV.set(q.x-OW2X,q.y,q.z-OW2Z),_cbQ.setFromAxisAngle(q.ax,q.a),_cbW.set(q.s,q.s*q.k,q.s*1.2));I.setMatrixAt(i,_cbM)}if(any)I.instanceMatrix.needsUpdate=true}
const cbBay=q=>GAV.R0+(q.i+.5)*GAV.L;
// it strikes the road: the top shatters, dust rolls out, whoever stands under it is floored
function cbCrash(q){q.f=2;q.t=0;cbSet(4,q.s,_cbZ);const r=cbBay(q);
  for(let j=0;j<70;j++){const [x,z]=cbP(r+(Math.random()-.5)*12,q.e*(-3-Math.random()*22));cbRub(x,GAV.Y0+2+Math.random()*7,z,(Math.random()-.5)*26,2+Math.random()*11,(Math.random()-.5)*26,.3+Math.random()*Math.random()*1.5)}
  for(let j=0;j<26;j++){const [x,z]=cbP(r+(Math.random()-.5)*16,q.e*(34-j*2.3));cbSmoke(x,GAV.Y0+1+Math.random()*3,z,9+Math.random()*8,2.6+Math.random()*2,11,2.1)}
  for(const F of FIGHTERS){const P=F.P;if(P.hp<=0)continue;const [a,b]=cbR(P.pos.x,P.pos.z),u=b*q.e;if(Math.abs(a-r)<9.5&&u<34&&u>-25&&P.pos.y<GAV.Y0+12){const s=a>r?1:-1;let A=q.by;if(!A||A===F||(A.isPlayer===F.isPlayer))A=opponentsOf(F)[0]||F;damage(A,F,75*balBig(F),new V3(CBS*s,0,CBS*s),'down',P.pos.x,P.pos.y+5,P.pos.z);if(!P.held&&!P.hold)P.cbs={q,r:r+s*10,s}}}
  const [x,z]=cbP(r,q.e*5);strike(x,GAV.Y0+1,z,16,0,0,22,9);const d=cbNear(x,z);shake=Math.max(shake,clamp(1.5-d/110,.2,1.3));if(d<90)cbSlow(.9,.4);try{bnoise(2.2,.7,90,.7);tone(36,1.2,'sawtooth',.2,22);noise(.9,.5,700)}catch(e){}}
function cbLand(q){for(const [j,cy,x,yaw] of CBREST){const p=cbP(cbBay(q),q.e*(GAV.PX+x));q.fc=q.fc||[];const c=OW2W.rb(p[0],p[1],18.4,14.2,GAV.a+yaw,GAV.Y0-1,GAV.Y0+7.4);q.fc.push(c)}shake=Math.max(shake,.4);try{sfx.slam()}catch(e){}}
function cbMend(){for(const q of CBK.used){for(let j=0;j<5;j++)if(j!==3)cbSet(j,q.s,_cbZ);for(const I of GAV.pm){I.setMatrixAt(q.k,q.M);I.instanceMatrix.needsUpdate=true}GAV.pc[q.k].forEach((c,j)=>{physDropCol(c);[c.y0,c.h]=q.c0[j]});for(const c of q.fc||[]){physDropCol(c);for(const L of OW2W.grid.values()){const i=L.indexOf(c);if(i>=0)L.splice(i,1)}}}
  CBK.used.length=0;CBK.py.clear();for(let i=0;i<260;i++){CBK.R[i]={s:0};CBK.rub&&CBK.rub.setMatrixAt(i,_cbZ)}if(CBK.rub)CBK.rub.instanceMatrix.needsUpdate=true}
// ---- abandoned cars: ordinary movable props, so blows, blasts and robots shove them about ----
function cbCars(on){for(const p of CBK.CL){if(p.rb)physDel(p.rb);const i=props.indexOf(p);if(i>=0)props.splice(i,1)}CBK.CL.length=0;if(!on||!CBK.cars)return;for(const I of[...CBK.cars,...CBK.far])I.userData.of=[];const n=[0,0,0,0,0],K=MSCALE,ex=[1.05*K,.78*K,2.45*K];
  const L=[[1290,-14,.1],[1262,24,3.3],[1240,-27,.5],[1212,15,2.9],[1186,-23,-.4],[1160,27,.2],[1142,-12,1.9],[1118,20,3.5],[1090,-26,.3],[1066,9,-.8],[1040,-17,3],[1016,25,.1],[1310,12,3.2],[1335,-22,.05]];
  L.forEach(([r,u,a],i)=>{const v=i%5;if(n[v]>=4)return;const [x,z]=cbP(r,u),q=new Q4().setFromAxisAngle(new V3(0,1,0),GAV.a+a),m=new THREE.Object3D(),burn=i%5===1,I=CBK.cars[v],id=n[v]++;const gb=(I.geometry.boundingBox||(I.geometry.computeBoundingBox(),I.geometry.boundingBox));const c=new THREE.Color(PV.paint[v]);if(burn)c.multiplyScalar(.12);
    const p={m,col:c,pos:new V3(x,GAV.Y0+ex[1]+.02,z),vel:new V3(),q,w:new V3(),ex,K,hx:Math.max(-gb.min.x,gb.max.x)*K,hz:Math.max(-gb.min.z,gb.max.z)*K,veh:true,r:2.6,mass:2.6,I,id,i,burn};m.position.copy(p.pos);m.quaternion.copy(q);props.push(p);CBK.CL.push(p)})}
// The full model has 24,000 triangles: only the cars close by and not behind the camera are handed over, packed to the front of the list (an unused
// place scaled to nothing would still cost its whole model)
function cbCarDraw(){if(!CBK.CL.length)return;for(const I of CBK.cars)I.count=0;camera.getWorldDirection(_cbF);for(const I of CBK.far)I.count=0;for(const p of CBK.CL){_cbV.copy(p.m.position);_vm.copy(p.m.quaternion);const rk=vehRock(p);if(rk){_cbQ.set(rk.x/2,0,rk.z/2,1).normalize();_vm.premultiply(_cbQ);_cbV.y-=p.ex[1];_cbV.add(_vo.set(0,p.ex[1],0).applyQuaternion(_cbQ))}_cbM.compose(_cbV,_vm,_cbW.set(MSCALE,MSCALE,MSCALE)).multiply(_cbN.makeTranslation(0,-.78,0));_cbM.elements[12]-=OW2X;_cbM.elements[14]-=OW2Z;CBK.shd.setMatrixAt(p.i,_cbM);
    const nr=camera.position.distanceToSquared(p.m.position)<55*55,I=nr?p.I:CBK.far[CBK.cars.indexOf(p.I)];p.nr=nr;
    if(!nr||_cbV.sub(camera.position).dot(_cbF)>-9){const k=I.count++;I.setMatrixAt(k,_cbM);if(I.userData.of[k]!==p.i){I.userData.of[k]=p.i;I.setColorAt(k,p.col);I.instanceColor.needsUpdate=true}}
    if(p.burn&&G.state!=='end'&&Math.random()<.3){fireFx(p.pos.x+(Math.random()-.5)*2,p.pos.y+1,p.pos.z+(Math.random()-.5)*2,2.2+Math.random()*1.4,2.2);if(Math.random()<.2)cbSmoke(p.pos.x,p.pos.y+2.5,p.pos.z,3.5+Math.random()*2.5,2.8,.8)}}
  for(const I of[...CBK.cars,...CBK.far]){I.visible=I.count>0;if(I.visible)I.instanceMatrix.needsUpdate=true}CBK.shd.instanceMatrix.needsUpdate=true}
// ---- the round ----
function cbPut(F,r,u,face,car){const [x,z]=cbP(r,u);resetFighter(F,x,z,face);const P=F.P;P.pos.set(x,GAV.Y0,z);P.gy=GAV.Y0;if(car){P.mode='car';P.K=0;F.prevK=0}}
function cbMove(F,r,u){const [x,z]=cbP(r,u);F.P.pos.set(x,GAV.Y0,z);F.P.gy=GAV.Y0}
const CBIN=GAV.a+PI,CBOUT=GAV.a;// headings: towards the tower, away from it
function cbStart(mov){if(CB.tr)return tbStart(mov);const A=FIGHTERS[0],E=FIGHTERS.slice(1);dmgWarm(FIGHTERS);clearFx();CB.on=true;CB.mov=!!mov;G.free=false;G.squadBattle=true;G.squadCount=E.length;setArena(true);ARENA_G.visible=false;$('result').classList.add('hide');
  ow2Set(true);ow2WalkInit();OW2W.on=true;cbBuild();cbMend();CBK.G.visible=true;cbCars(true);
  cbPut(A,1290,0,CBIN,true);E.forEach((F,i)=>cbPut(F,800-Math.ceil(i/2)*13,(i%2?1:-1)*Math.ceil(i/2)*8,CBOUT,true));for(const F of FIGHTERS){F.H.root.visible=true;F.ai.av=0}
  G.timer=0;G.state='intro';G.t=0;G.winner=-1;G.scored=false;slowmo=1;CB.sl=0;CB.ev=0;CB.S=null;CB.kills=0;CB.skip=false;CB.bt=0;CB.side=1;CB.won=null;CB.nx=5;
  document.body.classList.remove('free','car');document.body.classList.add('squadBattle','playing','cityb','ow2w');document.body.classList.toggle('cbmov',CB.mov);$('modeT').textContent='자동차';$('bA').textContent='공격1';$('bB').classList.remove('on2');
  $('nm0').textContent=A.S.name+' (나)';$('nm1').textContent=E[0].S.name;camYaw=camYawV=GAV.a;camPitch=camPitchV=.2;banner('')}
function cbStop(){if(!CB.on)return;cbMend();cbCars(false);if(CBK.G)CBK.G.visible=false;CB.on=CB.mov=CB.tr=false;slowmo=1;FIGHTERS[0].isAI=false;OW2W.on=false;document.body.classList.remove('cityb','ow2w','cbmov','cbcut','cbtap');ow2Set(false);camera.fov=60;camera.updateProjectionMatrix()}
function cbSlow(t,k){CB.sl=Math.max(CB.sl||0,t);CB.sv=k}
function cbIntro(){const A=FIGHTERS[0],E=FIGHTERS.slice(1),t=G.t;if(CB.skip&&CB.ev<4){while(CB.ev<3)step(CB.ev++);for(const F of FIGHTERS){if(F.P.mode==='car')toggleTf(F);F.P.carSpd=0}G.t=7.2}
  function step(e){if(e===0){cbMove(A,1262,0);A.P.carSpd=30;cbShot('hero0')}
    else if(e===1){if(A.P.mode==='car')toggleTf(A);shake=.15}
    else{const r=cbR(A.P.pos.x,A.P.pos.z)[0];E.forEach((F,i)=>{cbMove(F,r-64-(i%2)*7,(i-(E.length-1)/2)*(50/Math.max(4,E.length)));F.P.carSpd=24});cbShot('face')}}
  if(CB.ev===0){for(const F of E)F.P.carSpd=46;A.P.carSpd=0;if(t>2.7){CB.ev=1;step(0)}}
  else if(CB.ev===1){A.P.carSpd=30;if(t>3.4){CB.ev=2;step(1)}}
  else if(CB.ev===2){if(t>5.3){CB.ev=3;step(2)}}
  else if(CB.ev===3){for(const F of E)if(F.P.mode==='car')F.P.carSpd=Math.max(F.P.carSpd,14);if(t>5.8){CB.ev=4;for(const F of E)if(F.P.mode==='car')toggleTf(F);banner('FIGHT!','go');sfx.go()}}
  if(G.t>7.2){CB.ev=4;G.state='fight';G.snapCam=true;CB.S=null;CB.bt=0;banner('');const P=A.P;camYaw=camYawV=GAV.a;camPitch=camPitchV=.2;P.inv=.5}}
// extra steering for the CPU: round fallen slabs, pylons and wrecks instead of against them; called after aiThink
function cbThink(dt){if(CB.mov&&G.state==='fight')aiThink(FIGHTERS[0],dt);if(CB.mov)FIGHTERS[0].inp.carCtl=false;if(G.state!=='fight'){if(CB.mov||G.state!=='end'){const i=FIGHTERS[0].inp;i.x=i.z=i.mag=0;i.a=i.b=i.j=i.t=i.s=0;i.ah=i.bh=i.boost=false;i.gas=i.steer=0}return}if(CB.tr)return tbThink();
  for(const F of FIGHTERS){if((F.isPlayer&&!CB.mov)||F.P.hp<=0)continue;const i=F.inp,P=F.P;if(!(i.mag>.1))continue;P.avT=(P.avT||0)-dt;if(P.avT<=0){P.avT=.15;const o=_cbV.set(P.pos.x,P.pos.y+3,P.pos.z),a0=Math.atan2(i.x,i.z),R=P.mode==='car'?26:13,fr=a=>rayDist(o,_cbW.set(Math.sin(a),0,Math.cos(a)),R);
      P.av=0;if(fr(a0)<R-.5){const s=P.avS||1;let b=0,bd=0;for(const d of[.6,1.1,1.6])for(const g of[s,-s]){const f=fr(a0+d*g);if(f>bd+1){bd=f;b=d*g}if(bd>=R-.5)break}P.av=b;if(b)P.avS=Math.sign(b)}}
    if(P.av){const a=Math.atan2(i.x,i.z)+P.av;i.x=Math.sin(a);i.z=Math.cos(a)}}}
function cbGame(dt){const rt=dt/Math.max(slowmo,.01),A=FIGHTERS[0],E=FIGHTERS.slice(1);if(CB.sl>0){CB.sl-=rt;slowmo=CB.sl>0?CB.sv:1}if(!CB.tr)cbFallTick(dt);
  if(G.state==='intro')CB.tr?tbIntro():cbIntro();
  else if(G.state==='fight'){CB.bt+=dt;
    for(const F of FIGHTERS){const P=F.P;if(CB.tr){tbKeep(F,dt);continue}if(P.hp>0){if(P.pos.y<GAV.Y0-6||!isFinite(P.pos.y)){const [r,u]=cbR(P.pos.x,P.pos.z);cbMove(F,clamp(r,320,1580),clamp(u,-28,28));P.vy=0;P.vel.set(0,0,0)}else{const [r,u]=cbR(P.pos.x,P.pos.z);if(r<300||r>1600)cbMove(F,clamp(r,300,1600),u)}}
      // a robot thrown against a pylon breaks something out of it
      P.pyT=(P.pyT||0)-dt;if(P.pyT<=0&&!P.thr&&(P.state==='down'||P.kb)&&Math.hypot(P.vel.x,P.vel.z)>7&&cbHit(P.pos.x,P.pos.y+3,P.pos.z,2.5,0,0,46,F.isPlayer?E[0]:A))P.pyT=1}
    // the scene to watch: now and then a stray shell takes a pylon beside the fight
    if(CB.mov&&!CB.tr&&CB.bt>CB.nx&&!CBK.used.some(q=>q.f<3)){CB.nx=CB.bt+12;const T=opp(A),[r,u]=cbR(T.P.pos.x,T.P.pos.z),i=clamp(Math.round((r-GAV.R0)/GAV.L-.5),3,30),e=u>0?1:-1,k=i*2+(e<0?1:0),q=CBK.py.get(k)||{hp:1,i,e};CBK.py.set(k,q);
      if(!q.f&&cbFall(k,q,A)){deathBoom(q.x,GAV.Y0+10,q.z,3.2);sfx.big()}}
    const n=E.filter(F=>F.P.hp<=0).length;if(n>CB.kills){CB.kills=n;const D=E.filter(F=>F.P.hp<=0).sort((a,b)=>b.P.deathT-a.P.deathT)[0];CB.dead=D;if(n<E.length){cbSlow(CB.mov?1.1:.45,.35);if(CB.mov)cbShot('kill')}}
    if(A.P.hp<=0||n===E.length){CB.won=A.P.hp>0;CB.dead=CB.won?CB.dead:A;G.state='fin';G.t=0;cbSlow(2.1,.25);cbShot('kill');CB.S.L=9;try{sfx.ko()}catch(e){}}}
  else if(G.state==='fin'){{const D=CB.won&&CB.dead;if(D&&D.P.deathT>0&&!D.P.exploded&&!D.split&&G.t>1.6)G.t=1.6}/* the last body lands and bursts before the camera leaves it */if(G.t>2.4&&CB.won&&A.P.mode==='robot'&&A.P.state!=='win'&&A.P.state!=='down'){A.P.state='win';A.P.st=0;cbShot('hero')}if(G.t>5){G.state='fight';finishSquadBattle(CB.won);if(CB.mov){$('resT').textContent='장면 끝';$('resS').textContent='다시 누르면 새 장면이 시작돼.'}}}}
// ---- the film camera ----
const CBC={p:new V3(),l:new V3()};
function cbShot(k){CB.S={k,t:0,L:k==='fall'?4.2:k==='kill'?2.2:2.4+Math.random()*1.8,cut:true,a:Math.random()*6.283};CB.shots=(CB.shots||0)+1}
// a robot right in front of the lens
function cbClose(p){for(const F of FIGHTERS)if(F.H.root.visible&&Math.hypot(F.P.pos.x-p.x,F.P.pos.y+4-p.y,F.P.pos.z-p.z)<9.5)return true;return false}
// Nobody is cut off by the frame or the black bars: the two the shot is about, and everyone else who would stand across an edge, are fitted in whole.
// First the lens turns, then it backs away (as far as the way behind it is free), then it opens.
const CBAR=.077,_cfP=[],_cfE=[0,0,0,0,0],_cfB=new V3(),_cfF=new V3(),_cfR=new V3(),_cfU=new V3();
function cbPts(F){const H=F.H,P=F.P,r=H.root.position,L=[];if(P.mode==='car'&&P.K<.05){L.push([P.pos.x,P.pos.y+1.1,P.pos.z,2.6*H.HSC]);return L}
  for(const b of H.POSB){if(!b.visible)continue;const e=b.matrixWorld.elements,m=H.root.matrixWorld.elements,x=e[12]-m[12],y=e[13]-m[13],z=e[14]-m[14];if(x*x+y*y+z*z<200*H.HSC*H.HSC)L.push([r.x+x,r.y+y,r.z+z,(b===H.bn.head?1.15:b===H.bn.sh[1]||b===H.bn.sh[-1]?1.3:.8)*H.HSC])}
  if(H.MIX&&L.length){const e=H.bn.chest.matrixWorld.elements,m=H.root.matrixWorld.elements;for(const k of[2,3.7])L.push([r.x+e[12]-m[12]-e[8]*k,r.y+e[13]-m[13]-e[9]*k+.6,r.z+e[14]-m[14]-e[10]*k,1.4*H.HSC])}/* the drum on the back */return L}
// extents of a robot in the picture, as tangents: left, right, down, up, nearest depth
function cfExt(L,E){E[0]=E[2]=1e9;E[1]=E[3]=-1e9;E[4]=1e9;for(const q of L){const x=q[0]-camera.position.x,y=q[1]-camera.position.y,z=q[2]-camera.position.z,d=x*_cfF.x+y*_cfF.y+z*_cfF.z;E[4]=Math.min(E[4],d-q[3]);const w=Math.max(d,.5),a=(x*_cfR.x+z*_cfR.z)/w,b=(x*_cfU.x+y*_cfU.y+z*_cfU.z)/w,r=q[3]/w;E[0]=Math.min(E[0],a-r);E[1]=Math.max(E[1],a+r);E[2]=Math.min(E[2],b-r);E[3]=Math.max(E[3],b+r)}return E}
function cfAim(y,p){const c=Math.cos(p);_cfF.set(Math.sin(y)*c,Math.sin(p),Math.cos(y)*c);_cfR.set(-Math.cos(y),0,Math.sin(y));_cfU.crossVectors(_cfR,_cfF)}
const _cfO=new V3();
function cbWay(S,l,dir,max){let s=0;if(S.k==='high'&&dir.y>.1)s=Math.min(max*.9,Math.max(0,(GAV.Y0+13-l.y)/dir.y));return s+rayDist(_cfO.copy(l).addScaledVector(dir,s),dir,max-s)}
function cbFit(S,l,fov,dt,main){const cut=S.fit===undefined;
  // the lens swings round the scene no faster than a camera crane, also when the two run past each other
  {const v=_cfB.copy(camera.position).sub(l),d=v.length()||1;v.multiplyScalar(1/d);if(cut)S.dir=v.clone();else{const a=S.dir.angleTo(v),m=1.3*dt;if(a>m)S.dir.lerp(v,Math.min(1,m/a)).normalize();else S.dir.copy(v)}
    const r=cbWay(S,l,S.dir,d+1.2)-1.2;camera.position.copy(l).addScaledVector(S.dir,CB.tr?d:Math.max(7,Math.min(d,r)));if(!CB.tr)camera.position.y=Math.max(camera.position.y,cbFloor(camera.position.x,camera.position.z)+1.5,GAV.Y0+1.5)}
  if(cut){S.fit=0;S.ay=S.ap=S.af=0;S.inc=new Set()}
  const live=F=>F.H.root.visible&&!F.P.exploded&&!F.split,B=_cfB.copy(camera.position),bx=B.x-l.x,by=B.y-l.y,bz=B.z-l.z,d0=Math.hypot(bx,by,bz)||1,y0=Math.atan2(-bx,-bz),p0=Math.asin(clamp(-by/d0,-1,1));camDir.set(bx/d0,by/d0,bz/d0);
  const free=Math.max(d0,Math.min(92,cbWay(S,l,camDir,92)-1.2)),fl=CB.tr?-1e9:GAV.Y0+1.5,T0=Math.tan(fov*PI/360),asp=camera.aspect;let pull=0,ay=0,ap=0,k=1;
  const place=q=>{const d=d0+q;camera.position.set(l.x+camDir.x*d,Math.max(l.y+camDir.y*d,Math.min(B.y,fl),CB.tr?-1e9:cbFloor(l.x+camDir.x*d,l.z+camDir.z*d)+1.5),l.z+camDir.z*d)};
  const solve=(fix,q)=>{pull=q;k=1;ay=ap=0;for(let n=0;n<7;n++){place(pull);cfAim(y0+ay,p0+ap);const lx=T0*asp*.95*k,ly=T0*(1-2*CBAR)*.95*k,E=cfExt(_cfP,_cfE);
      if(!fix&&E[4]<3&&d0+pull<free){pull=Math.min(free-d0,pull+3-E[4]);continue}
      const w=E[1]-E[0],h=E[3]-E[2],m=Math.max(w/(2*lx),h/(2*ly));if(m>1.01){if(!fix&&d0+pull<free-.05)pull=Math.min(free-d0,pull+(m-1)*Math.max(E[4]+2,5));else k=Math.min(k*m,1.75/T0>1?Math.min(1.75,.95/T0):1.2)}
      ay-=w>2*lx?(E[0]+E[1])/2:E[1]>lx?E[1]-lx:E[0]<-lx?E[0]+lx:0;ap=clamp(ap+(h>2*ly?(E[2]+E[3])/2:E[3]>ly?E[3]-ly:E[2]<-ly?E[2]+ly:0),-1.2-p0,1.2-p0)}};
  const fill=()=>{_cfP.length=0;for(const F of FIGHTERS)if(live(F)&&(main.includes(F)||S.inc.has(F)))_cfP.push(...cbPts(F))};
  for(let g=0;g<4;g++){fill();if(_cfP.length)solve(false,0);else{place(0);cfAim(y0,p0)}let more=false;const lx=T0*asp*k,ly=T0*(1-2*CBAR)*k;
    for(const F of FIGHTERS){if(main.includes(F)||S.inc.has(F)||!live(F)||F.P.mode==='car'&&F.P.K<.05||Math.hypot(F.P.pos.x-B.x,F.P.pos.z-B.z)>170)continue;const E=cfExt(cbPts(F),_cfE);if(E[4]<-1.5||E[1]<-lx||E[0]>lx||E[3]<-ly||E[2]>ly)continue;if(E[4]<1||E[0]<-lx||E[1]>lx||E[2]<-ly||E[3]>ly){S.inc.add(F);more=true}}
    if(!more)break}
  if(!_cfP.length){pull=ay=ap=0;k=1}const e=cut?1:1-Math.exp(-dt*(pull>S.fit?18:2.5));S.fit+=(pull-S.fit)*e;const was=S.fit;S.fit=Math.min(S.fit,free-d0);const snap=!cut&&(was-S.fit>2||S.wd&&d0<S.wd-4);S.wd=d0;if(_cfP.length)solve(true,S.fit);
  // no room behind the lens to get everyone in: another shot, at once or after a moment
  {const E=_cfP.length?(cfAim(y0+ay,p0+ap),cfExt(_cfP,_cfE)):null,bad=E&&(k>1.22||E[4]<1||E[1]-E[0]>2.06*T0*asp*k||E[3]-E[2]>2.06*T0*(1-2*CBAR)*k);S.no=bad?(S.no||0)+dt:0;
    const kl=S.k==='kill';
    // a fallen slab between the lens and the two of them is no better than an edge
    let hid=false;if((G.state==='fight'||cut&&G.state==='fin')&&!CB.tr&&main.length)for(const F of main){if(!live(F))continue;_cbW.set(F.P.pos.x,F.P.pos.y+3.4*F.H.HSC,F.P.pos.z).sub(camera.position);const d=_cbW.length();if(rayDist(camera.position,_cbW.multiplyScalar(1/d),d)<d-1.5)hid=true}
    S.hd=hid?(S.hd||0)+dt:0;if((bad||snap||hid&&(cut||S.hd>.5))&&(G.state==='fight'||kl||G.state==='fin'&&cut)){if((cut||S.t>.4&&(snap||S.no>.1||S.hd>.5))&&(S.try||0)<8){const n=S.try||0,L=CB.tr?['rear','front','orbit','side']:['orbit','wide','high','high'],fn=G.state==='fin';cbShot(kl||fn?S.k:n>3?(CB.tr?'rear':'high'):L[n]);CB.S.try=n+1;CB.S.n=n;if(kl||fn){CB.S.L=S.L-S.t;CB.S.a=S.a+(n%2?-1:1)*(n+1)*.75;CB.S.da=(n%2?-1:1)*(n+2>>1)*.6}return CB.tr?tbCam(0):cbCam(0)}}}
  const c=cut?1:1-Math.exp(-dt*16);S.ay+=(ay-S.ay)*c;S.ap+=(ap-S.ap)*c;S.af+=(k-1-S.af)*c;
  place(S.fit);cfAim(y0+S.ay,p0+S.ap);_cbW.copy(camera.position).add(_cfF);
  if(!SET.shake)shake=0;if(shake>0){for(const q of['x','y','z']){const j=(Math.random()-.5)*Math.min(shake,.5)*.5;camera.position[q]+=j;_cbW[q]+=j}shake=Math.max(0,shake-dt*1.8)}
  camera.lookAt(_cbW);fov=Math.atan(T0*(1+S.af))*360/PI;if(Math.abs(camera.fov-fov)>.01){camera.fov=fov;camera.updateProjectionMatrix()}return true}
function cbCam(dt){const A=FIGHTERS[0],st=G.state,run=st==='intro'||st==='fin'||(CB.mov&&(st==='fight'||st==='end'));document.body.classList.toggle('cbcut',run&&st!=='end');if(!run)return false;if(CB.tr)return tbCam(dt);
  if(!CB.S)cbShot(st==='intro'?'column':'wide');let S=CB.S;S.t+=dt;const E=opp(A),dead=CB.dead;
  if(st==='fight'&&S.t>S.L){const L=['low','shoulder','hero','wide','orbit','foe'].filter(k=>k!==S.k);if(CB.shots%4===0)CB.side*=-1;cbShot(L[Math.random()*L.length|0]);S=CB.S}
  if(st==='end'&&S.k!=='hero'&&S.k!=='kill')cbShot('hero');
  const h=A.P.pos,e=E&&E.P.hp>0&&E.H.root.visible?E.P.pos:_cbV.set(h.x-CBS*14,h.y,h.z-CBS*14).clone(),D=Math.min(60,Math.hypot(e.x-h.x,e.z-h.z)),dx=(e.x-h.x)/(D||1),dz=(e.z-h.z)/(D||1),sd=CB.side,nx=-dz*sd,nz=dx*sd,mx=(h.x+e.x)/2,mz=(h.z+e.z)/2,Y=GAV.Y0,p=_cl,l=camT;let fov=50;
  const at=(v,x,y,z)=>v.set(x,y,z);
  switch(S.k){
    case'column':{const q=FIGHTERS[1].P.pos,[r]=cbR(q.x,q.z),a=cbP(r+24-S.t*2,9),b=cbP(r-8,0);at(p,a[0],Y+2.6,a[1]);at(l,b[0],Y+8.5,b[1]);fov=44;break}
    case'hero0':{const [r]=cbR(h.x,h.z),a=cbP(r-17+S.t*1.2,-8+S.t*1.5),b=cbP(r,0);at(p,a[0],Y+2,a[1]);at(l,b[0],h.y+lerp(2.5,5.2,clamp(S.t-.6,0,1)),b[1]);fov=46;break}
    case'face':{const [r,u]=cbR(h.x,h.z),a=cbP(r+15-S.t*.8,u+6.5),b=cbP(r-34,u*.4-3);at(p,a[0],h.y+3.4,a[1]);at(l,b[0],Y+9,b[1]);fov=52;break}
    case'low':at(p,mx+nx*(13+D*.62)+dx*(S.t-1.5)*1.6,Y+1.9,mz+nz*(13+D*.62)+dz*(S.t-1.5)*1.6);at(l,mx,Y+5,mz);fov=46;break;
    case'shoulder':at(p,h.x-dx*13+nx*6,h.y+7.5,h.z-dz*13+nz*6);at(l,e.x,e.y+4,e.z);break;
    case'hero':{const w=st==='fin'||st==='end',f=A.P.face+.45+(S.da||0),R=w?21-Math.min(3,S.t*.6):0;if(w)at(p,h.x+Math.sin(f)*R,h.y+2.4,h.z+Math.cos(f)*R);else at(p,h.x+dx*13+nx*9,h.y+2.2,h.z+dz*13+nz*9);at(l,h.x,h.y+5.4,h.z);fov=44;break}
    case'foe':at(p,e.x-dx*12+nx*10,e.y+2.2,e.z-dz*12+nz*10);at(l,e.x,e.y+5,e.z);fov=46;break;
    case'orbit':{const a=S.a+S.t*.42,R=17+D*.6;at(p,mx+Math.sin(a)*R,Y+6,mz+Math.cos(a)*R);at(l,mx,Y+4.6,mz);break}
    // over the slabs, from the length of the avenue: there is always room up there
    case'high':{const a=(CB.side>0?CBIN:CBOUT)+((S.n||0)%3-1)*.45+S.t*.05,R=17+D*.5;at(p,mx+Math.sin(a)*R,Y+15+D*.4,mz+Math.cos(a)*R);at(l,mx,Y+3.5,mz);fov=48;break}
    case'fall':{const q=CB.last,r=cbBay(q),a=cbP(r+52-S.t*1.5,-q.e*14),b=cbP(r,q.e*lerp(30,12,clamp(S.t/3.5,0,1)));at(p,a[0],Y+3,a[1]);at(l,b[0],Y+lerp(27,8,ss(1,3.6,S.t)),b[1]);fov=56;break}
    case'kill':{const q=(dead||A).P.pos,a=S.a+S.t*.3;at(p,q.x+Math.sin(a)*19,Y+3,q.z+Math.cos(a)*19);at(l,q.x,Math.max(Y,q.y)+4.6,q.z);fov=46;break}
    default:at(p,mx+CBS*(34+D*.7),Y+13,mz+CBS*(34+D*.7));at(l,mx-CBS*6,Y+11,mz-CBS*6);fov=52}
  if(S.cut){CBC.p.copy(p);CBC.l.copy(l)}else{const k=1-Math.exp(-7*dt);CBC.p.lerp(p,k);CBC.l.lerp(l,k)}
  // nothing solid between the lens and what it looks at
  camDir.copy(CBC.p).sub(CBC.l);const d=camDir.length();camDir.multiplyScalar(1/d);const rd=cbWay(S,CBC.l,camDir,d);if(S.cut&&(rd<d*.55||cbClose(CBC.p))&&st==='fight'&&(S.try||0)<5&&S.k!=='fall'&&S.k!=='kill'){const n=S.try||0;cbShot(['orbit','wide','shoulder'][n%3]);CB.S.try=n+1;return cbCam(0)}if(!S.cut&&st==='fight'&&S.t>1&&S.k!=='fall'&&S.k!=='kill'&&(cbClose(camera.position)||rd<Math.min(d*.6,12)))S.t=99;S.cut=false;
  camera.position.copy(CBC.l).addScaledVector(camDir,Math.max(7,rd<d?rd-1.2:d));camera.position.y=Math.max(camera.position.y,cbFloor(camera.position.x,camera.position.z)+1.5,Y+1.5);
  const kk=S.k;return cbFit(S,CBC.l,fov,dt,kk==='column'||kk==='fall'?[]:kk==='kill'?[dead||A]:st!=='fight'||kk==='hero'&&!E?[A]:E&&E.P.hp>0?[A,E]:[A])}
// ---- menu: where to fight, and the scene that plays by itself ----
{const st=document.createElement('style');st.textContent=`#cbPlace{display:flex;gap:8px;margin-bottom:8px}#cbPlace button{flex:1;font:800 14px 'Noto Sans KR',sans-serif;color:#fff;background:#ffffff18;border:2px solid #fff4;border-radius:12px;padding:9px 6px}#cbPlace button.sel{background:#ffcf3f;color:#2a1600;border-color:#ffcf3f}
body.cityb #ow2m,body.cityb #ow2ud,body.cityb #mini{display:none!important}body.cityb #exitBtn{display:block}
body.cbcut #hud,body.cbcut #combo,body.cbcut #pad,body.cbcut #joy,body.cbcut #joyHint,body.cbcut #mode,body.cbcut #hint,body.cbcut #exitBtn,body.cbmov #exitBtn{visibility:hidden!important}body.cbmov.cbtap #exitBtn{visibility:visible!important;bottom:auto!important;top:calc(7.7vh + 8px)!important;z-index:6}
body.cbcut::before,body.cbcut::after{content:'';position:fixed;left:0;right:0;height:7.7vh;/* CBAR */background:#000;z-index:5;pointer-events:none}body.cbcut::before{top:0}body.cbcut::after{bottom:0}`;document.head.appendChild(st);
  let place='city';const bs=$('battleStart');bs.insertAdjacentHTML('beforebegin','<div class="sg">전투 장소</div><div id="cbPlace"><button data-p="city" class="sel">금탑 대로</button><button data-p="train">공중열차 위</button><button data-p="arena">경기장</button></div>');bs.insertAdjacentHTML('afterend','<button class="go alt" id="cbMovie">액션씬 보기 (자동 카메라)</button>');
  document.querySelectorAll('#cbPlace button').forEach(b=>b.addEventListener('click',()=>{place=b.dataset.p;document.querySelectorAll('#cbPlace button').forEach(c=>c.classList.toggle('sel',c===b));$('cbMovie').style.display=place==='arena'?'none':''}));CB.city=()=>place!=='arena';CB.place=()=>place;
  $('cbMovie').addEventListener('click',()=>cbPlay(true));
  document.addEventListener('pointerdown',e=>{if(CB.on&&G.state==='intro'&&G.t>.6&&!(e.target.closest&&e.target.closest('button')))CB.skip=true;
    // the scene to watch has no buttons; a touch brings the way out back for three seconds
    if(CB.mov){document.body.classList.add('cbtap');clearTimeout(CB.tap);CB.tap=setTimeout(()=>document.body.classList.remove('cbtap'),3000)}})}
async function cbPlay(mov){initAudio();goFull();if(BOOT.want)return;if(!BOOT.done.fight){ldSet(.02,'전투 준비 중');$('ld').classList.remove('hide');BOOT.want='fight';try{await bootRun('fight',p=>ldSet(p*.3))}finally{BOOT.want=null}}
  if(!await bootNeed('free2'))return;PREV=null;assignSquad(battleEnemyCount);started=true;$('start').classList.add('hide');CB.tr=CB.place()==='train';cbStart(mov)}
