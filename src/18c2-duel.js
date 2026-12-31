// ---------- the exchange: Gladion's blades against a Force, both bodies one scene made in Blender (08i2, tools/motion-blender/duel_blade.py) ----------
// The scene is cut into beats, every press of the attack button is the next one. At the end of a beat the enemy strikes back: the press then is what dodges or
// parries (DUG: from t on he waits for it, the enemy's own clock goes on slowly until his blow lands at hit). Without it Gladion is struck; the stick takes him out.
// The last cut goes through the waist and the Force comes apart (weak enough, balExec), else it strikes his front and he is thrown back.
// State 'atkG' with P.due on Gladion, 'held' with the same P.due on the enemy. X.t / X.te: clocks of the two, X.o: where the scene stands, X.f0: which way it runs
const DUG=[{t:.80,hit:1.06,rate:.42,dmg:90,react:'head',off:1.24},{t:2.19,hit:2.62,rate:.5,dmg:150,react:'body',off:2.86},{t:3.68}];
const DUE={near:5.3,far:13,gap:3.95,hitA:.5667,go:.12,end:4.92,T:6.49,back:1.2,b0:4.14,b1:4.36,cut:4.385};
const _duQ=new Q4(),_duR=new Q4(),_duE=new THREE.Euler(),_duM=new THREE.Matrix4(),_duN=new THREE.Matrix4(),_duI=new THREE.Matrix4(),_duA=new V3(),_duB=new V3(),_duC=new V3(),_duS=new Float32Array(51),_duU=new Q4();
// a point of the scene in the world: x to Gladion's right, z ahead of him (units of his size)
function dueW(X,x,y,z,o){const c=Math.cos(X.f0),n=Math.sin(X.f0),s=X.s;return(o||new V3()).set(X.o.x+(x*c+z*n)*s,X.o.y+y*s,X.o.z+(z*c-x*n)*s)}
function dueSmp(R,t){const q=clamp(t*60,0,DUEL.n-1),i=Math.min(DUEL.n-2,q|0),u=q-i,o=_duS,a=i*51,b=a+51;for(let j=0;j<51;j++){const v=R[a+j],d=R[b+j]-v;o[j]=v+(j>5&&Math.abs(d)>PI?0:d*u)}return o}
const dueAt=(R,t,j)=>{const q=clamp(t*60,0,DUEL.n-1),i=Math.min(DUEL.n-2,q|0),a=R[i*51+j];return a+(R[i*51+51+j]-a)*(q-i)};
// the leap at the start is as long as the way to the enemy is; one who stands too near is driven back a step while he winds up
function dueZ(X,E,t){const z=dueAt(E?DUEL.E:DUEL.A,t,1);if(E)return z-X.sh*(1-ss(0,.27,t))+(X.fatal?0:DUE.back*ss(DUE.b0,DUE.b1,t));if(t>=DUE.hitA)return z;const a=dueAt(DUEL.A,0,1),b=dueAt(DUEL.A,DUE.hitA,1);return z+X.dz*(1-clamp((z-a)/(b-a),0,1))}
function dueFree(X,z,r){const p=dueW(X,0,0,z,_duA);if(Math.abs(groundAt(p.x,p.z,X.o.y+1)-X.o.y)>.3)return false;return hldFree(p.x,p.z,X.o.y,r*X.s,X.s)}
function dueTry(F){const P=F.P,s=F.H.HSC;if(F!==FIGHTERS[0]||F.type!=='speed'||G.free||G.state!=='fight'||CB.on&&CB.tr||P.hp<=0||P.wasAir||P.K<.95||P.armLost||P.legLost)return false;
  const f=fwd(F);let T=null,bs=1e9;for(const E of opponentsOf(F)){const e=E.P;if(e.hp<=0||!/^g/.test(E.type)||e.mode!=='robot'||e.K<.95||/^(down|getup|held|stun|dash)$/.test(e.state)||e.thr||e.held||e.due||e.emb||e.rid||e.armLost||e.legLost||e.climbW>0||e.wasAir||e.inv>0||e.conc>0||!E.H.root.visible||E.wreck||E.split||Math.abs(e.pos.y-P.pos.y)>.3)continue;
    const dx=e.pos.x-P.pos.x,dz=e.pos.z-P.pos.z,d=Math.hypot(dx,dz)/s,c=(dx*f.x+dz*f.z)/(d*s||1);if(d>DUE.far||d<1)continue;const q=d+(1-c)*5;if(q<bs){bs=q;T=E}}
  if(!T)return false;const t=T.P,dx=t.pos.x-P.pos.x,dz=t.pos.z-P.pos.z,d=Math.hypot(dx,dz)/s,D=Math.max(d,DUE.near),ze=dueAt(DUEL.E,0,1),za=dueAt(DUEL.A,0,1);
  const X={A:F,T,s,t:0,te:0,f0:Math.atan2(dx,dz),o:new V3(),sh:D-d,dz:ze-D-za,g:0,b:0,ev:new Set(),fatal:false,wait:null,D:Math.min(1,Math.max(.55,5.4/Math.max(.1,D-DUE.gap)))};
  const n=(ze-(D-d))*s;/* the enemy stands where he stands */X.o.set(t.pos.x-Math.sin(X.f0)*n,P.gy??P.pos.y,t.pos.z-Math.cos(X.f0)*n);
  for(let z=ze-D;z<=5.4;z+=1.7)if(!dueFree(X,z,1.25))return false;
  P.state='atkG';P.st=0;P.due=X;P.queued=false;P.hitDone=false;P.step=0;P.pin=P.grab=P.act=null;P.vel.set(0,0,0);P.blade=true;P.bladeT=3.2;P.ms=1;
  t.state='held';t.held=null;t.hold=null;t.due=X;t.psT=0;t.st=0;t.vel.set(0,0,0);t.vy=0;t.kb=0;t.queued=false;t.landT=0;t.fireT=0;t.can=t.blade=t.gun=false;t.act=null;for(const Y of[F,T])dueSnap(Y);X.pa=P.pos.clone();return true}
// where a body is before the scene has it
function dueSnap(F){const O=mbones(F.H);F.duS=O.map(o=>{const a=F.H.AN.get(o);return a?new Q4().setFromEuler(_duE.set(a.x,a.y,a.z)):new Q4()});F.duH=[F.hxC||0,F.hyCur,F.hzC||0,F.vf??F.P.face];F.duT=0}
// out of the scene: the joints rest where they are and go over into what comes next (19)
function dueOff(F,st){const P=F.P;P.due=null;if(st&&(P.state==='atkG'||P.state==='held')){P.state=st;P.st=0;P.step=0}for(const o of mbones(F.H)){const a=F.H.AN.get(o);if(!a)continue;_duE.setFromQuaternion(_duQ.setFromEuler(_duE.set(a.x,a.y,a.z,'XYZ')),'XYZ');a.x=_duE.x;a.y=_duE.y;a.z=_duE.z;a.vx=a.vy=a.vz=0}F.hxV=F.hyV=F.hzV=0;F.xfK=null;F.vf=P.face;F.vfV=0;if(st){P.vel.set(0,0,0);P.kb=0;P.inv=0}P.queued=false}
// pose targets: the joints exactly as they were made
function duePose(F,dt){const X=F.P.due,E=F!==X.A,H=F.H,v=dueSmp(E?DUEL.E:DUEL.A,E?X.te:X.t),O=mbones(H),w=ss(0,.15,F.duT);F.duT+=dt;
  F.hxC=v[3];F.hyCur=H.HIP+v[4];F.hzC=v[5];if(w<1){const h=F.duH;F.hxC=lerp(h[0],F.hxC,w);F.hyCur=lerp(h[1],F.hyCur,w);F.hzC=lerp(h[2],F.hzC,w)}
  for(let j=0;j<15;j++){const a=H.AN.get(O[j]),k=6+j*3;if(!a)continue;a.x=v[k];a.y=v[k+1];a.z=v[k+2];a.vx=a.vy=a.vz=0;if(w<1){_duQ.copy(F.duS[j]).slerp(_duR.setFromEuler(_duE.set(a.x,a.y,a.z,'XYZ')),w);_duE.setFromQuaternion(_duQ,'XYZ');a.x=_duE.x;a.y=_duE.y;a.z=_duE.z}}}
function duePut(F,X){const P=F.P,E=F!==X.A,t=E?X.te:X.t,R=E?DUEL.E:DUEL.A,y=P.pos.y;dueW(X,dueAt(R,t,0),0,dueZ(X,E,t),P.pos);P.pos.y=E?groundAt(P.pos.x,P.pos.z,X.o.y+1):y;const a=X.f0+dueAt(R,t,2);P.face=F.duT<.15?lerpAng(F.duH[3],a,ss(0,.15,F.duT)):a}
const dueBl=(X,q,k)=>X.A.H.bn.el[q].localToWorld(new V3(.25*q,-k,0));
const dueD=(X,x,y,z)=>{const c=Math.cos(X.f0),n=Math.sin(X.f0);return[x*c+z*n,y,z*c-x*n]};
function dueSpk(X,p,x,y,z,n,sp){const d=dueD(X,x,y,z);if(sp)sparks2(p.x,p.y,p.z,d[0],d[1],d[2],n,sp,.6);else{meleeSparks(p.x,p.y,p.z,d[0],d[1],d[2],n,true,null);sparks2(p.x,p.y,p.z,d[0]*.6,d[1]*.6,d[2]*.6,n/7|0,13,.8)}}
function dueSnd(k,b){try{if(k==='clash'){clank(b,0,.22);clank(b*1.51,.02,.12);clank(b*.5,0,.16);sfx.hit()}else if(k==='cut'){bladeSfx(2);clank(b,0,.16);sfx.hit();sfx.slam()}else if(k==='wh')sfx.swing()}catch(e){}}
// what happens when, on the clock of the scene: [time, what]. The enemy is hurt here (never the last blow before the end, he is still needed)
const DUV=[[.34,X=>dueSnd('wh')],
  [.5667,X=>{const p=dueW(X,.73,4.2,.56);dueSpk(X,p,.3,.3,.3,120);dueSnd('clash',310);hitstop=Math.max(hitstop,.05);shake=Math.max(shake,.3);dueHurt(X,8,p)}],
  [.95,X=>dueSnd('wh')],
  [1.3667,X=>{const p=dueBl(X,-1,2.4);dueSpk(X,p,-.2,.3,-1,60);dueSnd('cut',210);hitstop=Math.max(hitstop,.05);shake=Math.max(shake,.45);dueHurt(X,90,p)}],
  [1.78,X=>{const p=dueBl(X,-1,2.4);dueSpk(X,p,0,.1,-1,24);dueSnd('cut',420);dueHurt(X,30,p)}],
  [2.45,X=>dueSnd('wh')],
  [2.6333,X=>{const p=dueW(X,.2,4.42,.45);dueSpk(X,p,.3,.3,.3,130);dueSnd('clash',280);hitstop=Math.max(hitstop,.07);shake=Math.max(shake,.5);fxDust(X.A.P.pos.x,X.o.y+.05,X.A.P.pos.z,3,.7)}],
  [3.2333,X=>{const p=dueW(X,.2,4.55,.55);dueSpk(X,p,.3,.3,.3,120);dueSnd('clash',360);hitstop=Math.max(hitstop,.04);shake=Math.max(shake,.3)}],
  [3.6167,X=>{const p=dueW(X,.27,3.46,1.72);dueSpk(X,p,-.3,.5,.8,120);dueSnd('cut',270);hitstop=Math.max(hitstop,.05);shake=Math.max(shake,.4);dueHurt(X,75,p)}],
  [3.85,X=>dueSnd('wh')],
  [4.1333,X=>{const p=dueW(X,.53,2.86,2.63);dueSpk(X,p,-.3,.5,.8,120);dueSnd('cut',330);hitstop=Math.max(hitstop,.05);shake=Math.max(shake,.4);dueHurt(X,55,p);
    const T=X.T.P;X.fatal=T.hp<=Math.max(8,balExec(X.T))&&dueFree(X,7.4,1.1)}],
  [4.26,X=>dueSnd('wh')],
  [4.3667,X=>{if(!X.fatal)return;const p=dueBl(X,1,1.8);dueSpk(X,p,-1,.3,.3,110);dueSnd('cut',190);hitstop=Math.max(hitstop,.06);shake=Math.max(shake,.6)}],
  [DUE.cut,X=>{if(X.fatal)return;const F=X.A,T=X.T,p=dueBl(X,1,2.1),d=dueD(X,-.25,0,1),f=new V3(d[0],0,d[2]);dueSpk(X,p,-1,.3,.3,110);dueSnd('cut',190);dueOff(T,'move');T.P.face=X.f0+PI;F.P.thrT=-99;hitFx('none',()=>damage(F,T,120*balBig(T),f,'down',p.x,p.y,p.z,'push'));hitstop=Math.max(hitstop,.09);shake=Math.max(shake,.6)}],
  [DUEL.ts,X=>{if(X.fatal)dueKill(X)}],
  [5.2,X=>dueLand(X,X.T.H.bn.chest,7,1.4)],[5.37,X=>dueLand(X,X.T.H.bn.hips,4,.8)],
  [5.75,X=>dueRest(X)]];
function dueHurt(X,n,p){hldHurt(X.A,X.T,n,p.x,p.y,p.z,fwd(X.A))}
function dueLand(X,b,r,v){if(!X.fatal)return;const p=b.getWorldPosition(new V3()),y=X.o.y;fxDust(p.x,y+.05,p.z,r,1);fxStones(p.x,y,p.z,r*2,8,.15);puff(p.x,y+.3,p.z,r+3,8,1.2);sparks2(p.x,y+.4,p.z,0,.7,0,14,7,.8);shake=Math.max(shake,.4*v);try{sfx.slam();if(v>1)sfx.crash()}catch(e){}}
// cut in two: he is dead, nothing bursts; both pieces go on along the scene
function dueKill(X){const T=X.T,P=T.P;P.hp=0;P.deathT=0;P.exploded=true;P.burnT=0;T.split=true;X.A.P.combo=X.A.P.comboT>0?X.A.P.combo+1:1;X.A.P.comboT=1.3;shake=Math.max(shake,.5);
  if(CB.on)X.cam=Math.atan2(camera.position.x-P.pos.x,camera.position.z-P.pos.z);if(!G.squadBattle)koEvent(T)}
// both lie: nobody walks through them
function dueRest(X){if(!X.fatal)return;const T=X.T,y=X.o.y,s=X.s;T.halves=[[T.H.bn.hips,1.0],[T.H.bn.chest,1.35]].map(([b,r])=>{const p=b.getWorldPosition(new V3());return{grp:new THREE.Object3D(),fp:{x:p.x,z:p.z,ux:Math.sin(X.f0),uz:Math.cos(X.f0),r:r*s,l:.5*s,y}}})}
// Gladion, every step: the clocks of both
function dueUpd(F,dt){const P=F.P,X=P.due,T=X.T,t=T.P,i=F.inp,auto=!F.isPlayer||CB.mov;P.vel.set(0,0,0);P.bladeT=3.2;P.blade=true;P.st=X.t;
  // shoved by a wall or by somebody else: the scene goes along
  X.o.x+=P.pos.x-X.pa.x;X.o.z+=P.pos.z-X.pa.z;
  if(t.due!==X&&!X.done){if(X.t<DUE.cut-.02||X.fatal){dueOff(F,'move');return}X.done=true}
  X.b+=dt;if((i.a||auto)&&X.b>DUE.go)P.queued=true;
  const g=DUG[X.g];let ra=X.t<.5?X.D:1,re=ra;if(X.fatal&&X.t>4.26&&X.t<4.86)ra=re=.62;
  if(g&&X.t>=g.t){
    if(P.queued){X.g++;X.b=0;P.queued=false}
    else if(i.mag>.3||i.j||i.t||i.s||i.b||!g.hit){const f=fwd(F);dueOff(F,'move');if(g.hit)X.solo=g.off;else dueReel(X);if(i.j||i.s||i.b)updRobot(F,dt);return}
    else{ra=X.t<g.t+.03?.12:0;re=g.rate;if(X.te>=g.hit){dueStruck(X,g);return}}}
  // pressed late: his clock catches up with the enemy's before the blow is there
  if(X.te-X.t>.002&&!(g&&X.t>=g.t&&g===DUG[X.g])){/* not while he waits */const h=DUG[X.g-1],l=Math.max(.02,(h&&h.hit||0)-X.te);re=.75;ra=re*(1+(X.te-X.t)/l)}
  const t0=X.te;X.t=Math.min(DUE.T,X.t+ra*dt);X.te=t.due===X?Math.min(DUE.T,X.te+re*dt):X.t;if(X.t>X.te)X.t=X.te;
  duePut(F,X);X.pa.copy(P.pos);dueFx(X,t0,X.te,dt);if(P.due!==X)return;
  // the last beat is over: the stick, any button or the end of the scene gives him back
  if(X.t>=DUE.end&&(X.t>=DUE.T-.4||i.mag>.2||i.a||i.b||i.j||i.t||i.s||G.state==='fight'&&opponentsOf(F).some(E=>E.P.hp>0))){X.solo=9;dueOff(F,'move')}}
// events and what sprays along the way, between two moments of the enemy's clock
function dueFx(X,a,b,dt){if(!X.solo||X.fatal)for(const e of DUV)if(b>=e[0]&&a<e[0]+.2&&!X.ev.has(e)){X.ev.add(e);e[1](X)}
  for(const[R,k]of[[DUEL.stepA,'A'],[DUEL.stepE,'T']])for(const q of R)if(a<q[0]&&b>=q[0]&&!(k==='T'&&(q[0]>4.6||X.T.P.due!==X))&&!(k==='A'&&X.A.P.due!==X)){const p=dueW(X,q[1],0,q[2]);fxDust(p.x,X.o.y+.05,p.z,q[3]?3.2:2.2,q[3]?.9:.6);shake=Math.max(shake,q[3]?.3:.12);sfx.step(!!q[3])}
  if(X.A.P.due!==X)return;const r=k=>Math.random()<k*60*dt,R=()=>Math.random()-.5;
  if(b>.56&&b<.74&&r(.8)){const u=(b-.56)/.18;dueSpk(X,dueW(X,.73-.1*u,4.2-.4*u,.56+.38*u),0,.5,.5,6,9)}
  if(b>1.38&&b<1.8&&r(b<1.44||b>1.6?.8:.2))dueSpk(X,dueBl(X,-1,2.45-.85*Math.min(1,b<1.6?(b-1.367)/.083:(1.8-b)/.2)),R(),.4+Math.random()*.5,-1,5,9);
  if(b>2.66&&b<3.2&&r(.4))dueSpk(X,dueW(X,.2,4,.15),R(),.7,R(),5,10);
  if(X.fatal&&b>4.33&&b<4.47){const u=(b-4.33)/.14;dueSpk(X,dueW(X,.5-u,2.6,3.4),-1,.15,-.2,8,11)}}
// not parried: the blow lands, he reels out of the scene and the enemy finishes his swing alone
function dueStruck(X,g){const F=X.A,T=X.T,P=F.P,p=F.H.bn[g.react==='head'?'head':'chest'].getWorldPosition(new V3()),d=dueD(X,0,0,-1);X.solo=g.off;dueOff(F,'move');const T0=T.P.state;T.P.state='atkH';hitFx('body',()=>damage(T,F,g.dmg,new V3(d[0],0,d[2]),'heavy',p.x,p.y,p.z,g.react));T.P.state=T0;hitstop=Math.max(hitstop,.06);shake=Math.max(shake,.5)}
// he lets go of him in the middle of the chain: the enemy staggers from the cut he has just had
function dueReel(X){const T=X.T,P=T.P,d=dueD(X,0,0,1);dueOff(T,'move');P.state='hurt';P.st=0;P.hurtT=.5;P.react='side';P.reactS=1;P.vel.set(d[0]*9,0,d[2]*9);P.kb=1}
// the enemy, every step
function dueHeld(F,dt){const P=F.P,X=P.due,A=X.A.P,on=A.due===X&&A.state==='atkG';P.vel.set(0,0,0);P.vy=0;P.wasAir=false;
  if(P.hp>0){P.inv=Math.max(P.inv,.1);F.H.CAN.c=appr(F.H.CAN.c,0,dt*8);F.H.BLD.c=appr(F.H.BLD.c,0,dt*6);P.comboT-=dt;P.lag=P.lag>P.hp?Math.max(P.hp,P.lag-dt*(P.comboT>0?60:420)):P.hp}
  if(!on){if(P.hp>0&&(!X.solo||X.te>=X.solo||G.state!=='fight')){dueOff(F,'move');return}const a=X.te;X.te=Math.min(DUE.T,X.te+dt);dueFx(X,a,X.te,dt)}
  duePut(F,X);P.gy=P.pos.y;P.airTop=P.pos.y}
// after the body is posed: once he is cut, everything from the waist up goes its own way. Armour plates hang on the root, so they are taken along one by one
function dueAfter(F){const X=F.P.due,H=F.H,w=H.bn.waist;if(F===X.A||!X.fatal)return;if(X.te<DUEL.ts){(X.W0||(X.W0=new THREE.Matrix4())).copy(w.matrixWorld);return}if(!X.W0)X.W0=w.matrixWorld.clone();
  const tr=DUEL.tr,q=Math.min(DUEL.m-1,(X.te-DUEL.ts)*60),i=Math.min(DUEL.m-2,q|0),u=q-i,a=i*7,b=a+7,v=j=>tr[a+j]+(tr[b+j]-tr[a+j])*u,d=dueD(X,v(0),v(1),v(2)),s=X.s;
  if(!X.up){const up=o=>{for(let z=o;z;z=z.parent)if(z===w)return true;return false};X.up=H.parts.filter(p=>p.g&&up(p.bone)).map(p=>p.g);for(const k of[1,-1])X.up.push(H.root.userData['arm'+k]);X.up=X.up.filter(o=>o&&!up(o))}
  X.W0.decompose(_duA,_duQ,_duB);_duA.x+=d[0]*s;_duA.y+=d[1]*s;_duA.z+=d[2]*s;_duR.set(v(3),v(4),v(5),v(6)).normalize();_duU.setFromAxisAngle(_UP,X.f0+PI);_duQ.premultiply(_duU.clone().multiply(_duR).multiply(_duU.invert()));
  _duN.compose(_duA,_duQ,_duB);_duM.copy(w.matrixWorld).invert().premultiply(_duN);/* from where it hangs to where it is */
  const k=[];for(const o of X.up){o.updateWorldMatrix(true,false);k.push(o.matrixWorld.clone().premultiply(_duM))}
  _duI.copy(w.parent.matrixWorld).invert();_duN.premultiply(_duI);X.ws=X.ws||w.scale.clone();_duN.decompose(w.position,w.quaternion,w.scale);w.scale.copy(X.ws);w.updateMatrixWorld(true);
  X.up.forEach((o,n)=>{const m=k[n].premultiply(_duI.copy(o.parent.matrixWorld).invert());if(o.matrixAutoUpdate)m.decompose(o.position,o.quaternion,o.scale);else o.matrix.copy(m);o.updateMatrixWorld(true)});
  if(X.te<5.7&&X.te>DUEL.ts&&Math.random()<.35*(5.9-X.te))for(const b of[H.bn.hips,w]){const p=b.localToWorld(_duC.set((Math.random()-.5)*.7,b===w?.02:.22,(Math.random()-.5)*.5));sparks2(p.x,p.y,p.z,(Math.random()-.5)*.8,.5,(Math.random()-.5)*.8,2,4,.5)}
  if(X.te>5.22&&X.te<5.75&&Math.random()<.4){const p=H.bn.chest.getWorldPosition(_duC);fxDust(p.x,X.o.y+.05,p.z,2.6,.7);sparks2(p.x,X.o.y+.15,p.z,Math.random()-.5,.5,Math.random()-.5,3,8,.7)}}
// the view: it goes a little to the side and lower while the two are at it, and comes back after. 0..1
let dueCam=0;const dueMid=new V3();
function dueView(dt,P,want){const X=P.due;if(X){if(!X.cs){// the side he is seen from already, unless something stands there
      const a=X.f0+PI,q=Math.sign(angD(a,camYaw))||1,r=k=>rayDist(_duA.copy(P.pos).setY(P.pos.y+4*X.s),_duB.set(Math.sin(a+k*1.2),.07,Math.cos(a+k*1.2)),want*1.2),f=r(q);X.cs=f<want&&r(-q)>f+2?-q:q;balSide=X.cs}
    const t=X.T.P.pos;_duC.set(t.x-P.pos.x,0,t.z-P.pos.z).multiplyScalar(X.T.P.due===X?.2:0);dueMid.lerp(_duC,1-Math.exp(-6*dt))}
  return dueCam=lerp(dueCam,X?1:0,1-Math.exp(-(X?5:2.5)*dt))}
