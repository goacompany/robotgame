// ---------- the mind of the robots the player does not steer (V411) ----------
// Each has a plan (F.ai.pl) for a second or several, and changes it when something happens:
//   gun  keeps his distance, goes sideways and fires in bursts, only with a clear line (Slabshot: the shoulder cannon)
//   in   goes for the hero, on a curve while he is looked at, firing on the way; waits outside the reach of a blow that is under way
//   off  after his own attack, or when he is pressed: back out of reach, guns up
// Who may go in is still decided by squadTurn (SQT.e); the others stand to both sides of the hero and shoot from there.
// He sees a blow, a car, a shot or the concrete coming and steps aside at times (aiDodge), and he goes in when the hero has missed or is staggered.
const MIND={gun:{melee:[1.6,2.9],ranged:[3.4,5.6],hero:[.6,1.3],mixer:[1.8,3.4]},// seconds of the gun plan
  far:{melee:12,ranged:16,hero:9,mixer:11},// distance he shoots from, in his own sizes
  dodge:[0,.42,.34,.28],// how often he steps out of a blow, by the number of enemies
  leap:.5,// how often he comes in with a leap (flying kick, with blades the chop from above), at most every few seconds
  burst:[.55,1.05],rest:[.45,1.05]};
// both arms gone: he fights on with his feet (Slabshot with the shoulder charge)
const kickOnly=F=>!!F.isAI&&!F.isPlayer&&F.P.armLost>1&&!F.P.legLost;
const _amO=new V3(),_amD=new V3(),aiR=(a,b)=>a+Math.random()*(b-a);
// (off: now and then he turns on his heel and runs clear instead of stepping back, a.run)
function aiPlan(a,k,t){if(k==='in'&&a.pl!=='in')a.jw=time>(a.jwT||0)&&Math.random()<MIND.leap;a.pl=k;a.plT=t;a.near=false;if(k==='off'&&time>(a.runT||0)){a.runT=time+aiR(4,7);a.run=time+t+.25;a.plT=t+.25}else if(k!=='off')a.run=0}
// he has shaken off a chain of blows (balUp, nothing staggers him for a moment): either straight back at the hero, or out of it to where his guns tell
function aiUp(F){const a=F.ai;a.esc=F.kit!=='mixer'&&!(F.P.armLost>1)&&!F.P.legLost&&Math.random()<(BAL.n<2?.6:.4);if(a.esc){a.runT=0;aiPlan(a,'off',1);if(SQT.e===F)SQT.e=null}else aiPlan(a,'in',2)}
const aiKind=F=>F.kit==='mixer'?'mixer':F.type==='speed'?'hero':'melee';
// can he see the hero: 0 yes, 1 a comrade is in the line, 2 a wall is (looked up five times a second)
function aiSight(F,O,d,ux,uz,foes){const a=F.ai,P=F.P;if(time<a.seeT&&time>a.seeT-1)return a.see;a.seeT=time+.17+Math.random()*.06;a.see=0;const h=3*F.H.HSC;
  _amO.set(P.pos.x,P.pos.y+h,P.pos.z);_amD.set(ux*d,O.P.pos.y+2.6*O.H.HSC-P.pos.y-h,uz*d);const l=_amD.length()||1;_amD.multiplyScalar(1/l);if(d<60&&rayDist(_amO,_amD,l)<l-2.2)return a.see=2;
  if(foes)for(const E of foes)if(E!==F){const x=E.P.pos.x-P.pos.x,z=E.P.pos.z-P.pos.z,f=x*ux+z*uz;if(f>1&&f<d-1&&Math.abs(x*uz-z*ux)<1.5*E.H.HSC&&Math.abs(E.P.pos.y-P.pos.y)<4)return a.see=1}
  return 0}
// something is coming at him. Every blow, car and round is judged once, a moment after it began: a robot needs time to see it, too
function aiDodge(F,O,d,ux,uz){const P=F.P,Q=O.P,a=F.ai,s=F.H.HSC;if(P.state!=='move'||P.K<.97||P.legLost||P.wasAir)return;
  let key=null,wait=0,p=0,sx=-uz,sz=ux;const fx=Math.sin(Q.face),fz=Math.cos(Q.face),at=-(fx*ux+fz*uz);
  if(Q.mode==='car'&&Q.carSpd>16&&d<Q.carSpd*.75&&at>.8){key='car';p=.5;sx=-fz;sz=fx}
  else if(Q.mode==='robot'&&/^atk[HS]$|^dash|^ultAtk/.test(Q.state)&&at>.5&&d<(Q.rm?16:5.6)*s){key=Q.state+(Q.mv||'')+(Q.step||0);wait=.1;p=MIND.dodge[BAL.n]}
  if(!key)for(const b of blobs)if(b.F.isPlayer!==F.isPlayer&&b.F!==F){const x=P.pos.x-b.m.position.x,z=P.pos.z-b.m.position.z,l=Math.hypot(x,z);if(l<34&&x*b.v.x+z*b.v.z>0){key='conc'+b.m.id;p=.5;break}}
  if(!key){if(time-(a.dgS||0)>.3)a.dgK=null;return}
  a.dgS=time;if(a.dgK!==key){a.dgK=key;a.dgW=time+wait+Math.random()*.08;a.dgP=Math.random()<p&&time-(a.dgL||-9)>1.6}
  if(!a.dgP||time<a.dgW)return;a.dgP=false;a.dgL=time;
  if(F.H.MIX){if(key.startsWith('conc')||d<9*s){a.gT=.7+Math.random()*.5;return}}
  const k=a.strafe;a.dg={t:F.H.MIX?.34:.26,x:sx*k-ux*.36,z:sz*k-uz*.36};if(P.av)a.strafe=-k}
function aiThink(F,dt){const P=F.P,O=opp(F),Q=O.P,a=F.ai,i=F.inp;F.isAI=true;i.a=i.b=i.j=i.t=i.s=0;i.ah=false;i.boost=false;a.gT=(a.gT||0)-dt;i.bh=a.gT>0;
  if(G.state!=='fight'||P.hp<=0||(P.armLost>1&&P.legLost>1)){i.x=i.z=i.mag=0;a.pl=null;return}
  const dx=Q.pos.x-P.pos.x,dz=Q.pos.z-P.pos.z,d=Math.hypot(dx,dz)||1,ux=dx/d,uz=dz/d,s=F.H.HSC,kd=aiKind(F),mv=P.state==='move',atk=/^atk[HS]$/.test(P.state);
  let foes=null;if(O.isPlayer){foes=FIGHTERS.filter(E=>E!==O&&E.P.hp>0&&E.H.root.visible&&E.P.pos.z<50000);if(foes.length<2)foes=null}
  a.ranged=!!foes&&kd==='ranged'&&!legArm(F)&&!(P.armLost>1);// a shooter leaves the blows to the others as long as there are any
  if(P.mode==='car'){i.x=ux;i.z=uz;i.mag=1;i.boost=d>34;if(d<(kd==='mixer'?22:27)&&P.K<.05){if(d>11&&Math.random()<.4)i.j=1;else i.t=1}/* now and then he leaps out of the car */return}
  if(d>(F.isPlayer?26:52)&&mv&&Math.random()<dt*(F.isPlayer?1:.6)){if(Math.random()<.4){i.j=1;a.jtT=time+.12+Math.random()*.15}else i.t=1;return}/* or jumps and shuts in the air */
  if(a.jtT&&time>a.jtT){a.jtT=0;if(P.wasAir&&P.K>=1&&P.state==='move'){i.t=1;return}}
  const reach=(kd==='mixer'?4.4:3.9)*s+(guardFront(F,O)?2*O.H.HSC:0),armed=!(P.armLost>1),kick=kickOnly(F),guns=kd!=='mixer'&&kd!=='hero'&&armed&&!legArm(F),see=aiSight(F,O,d,ux,uz,foes),
    down=/^down|^getup|^held/.test(Q.state),weak=/^hurt|^stun/.test(Q.state)||Q.conc>0,qAtk=/^atk|^dash|^ultAtk/.test(Q.state),
    turn=!foes||SQT.e===F||CB.tr&&see===1&&!a.ranged,hold=O.isPlayer&&Q.state==='atkG'&&!dueSolo(Q);
  if(bigOut(F,O,d,ux,uz))return;
  // off the ground for a leap at the hero: towards him, and the blow on the way down (Slabshot: hvAI)
  if(a.leap>0){a.leap-=dt;const up=P.wasAir||P.pos.y>(P.gy||0)+.3;if(!mv||P.hp<=0||a.leap<1.1&&!up)a.leap=0;else{i.x=ux;i.z=uz;i.mag=d>2.4*s?1:0;if(P.pos.y>(P.gy||0)+1.8*s&&(P.vy<F.S.jump*.3||d<4*s)){i.a=1;a.leap=0}return}}
  // ---- what now ----
  a.plT=(a.plT||0)-dt;a.cd=Math.max(0,(a.cd||0)-dt);const G1=MIND.gun[kd],low=P.hp<F.S.hp*.3;
  if(a.wasAtk&&!atk){a.lastA=time;a.cd=.35+Math.random()*.4;if(SQT.e===F&&mv)SQT.e=null;aiPlan(a,'off',.55+Math.random()*.5)}a.wasAtk=atk;
  if(a.qA&&!qAtk&&d<9*s&&!down&&turn&&mv&&Math.random()<.6)aiPlan(a,'in',1.6);a.qA=qAtk&&d>reach*.7;// he has struck at the air
  if(!a.pl)aiPlan(a,'gun',aiR(...G1)*.6);
  if(!(P.psT>time))a.esc=false;if(P.psT>time&&a.pl!=='in'&&!a.esc)aiPlan(a,'in',P.psT-time);// he has shaken off the blows (18d)
  else if(a.pl==='gun'){
    if(weak&&turn&&d<15*s&&!a.wk){a.wk=true;if(Math.random()<.75)aiPlan(a,'in',2.2)}
    else if(d<5.6*s&&!a.near){a.near=true;if(turn&&Math.random()<(low?.35:.6))aiPlan(a,'in',1.6);else aiPlan(a,'off',.5+Math.random()*.4)}
    else if(a.plT<=0){if(turn&&!down&&!a.ranged)kd==='mixer'&&a.cT<1.2&&P.ucd<1.2&&(a.xT=(a.xT||0)+1)<4?a.plT=.7:aiPlan(a,'in',2.6);else a.plT=.5}}
  else if(a.pl==='in'){if(!turn&&!(P.psT>time)&&d>reach||a.plT<=0||down)aiPlan(a,'off',down?.9:.4)}
  else if(a.plT<=0)aiPlan(a,'gun',aiR(...G1)*(low?1.6:1)*(foes&&SQT.e===F?.45:1));
  if(kick&&a.pl==='gun'&&a.plT>.7)a.plT=.7;if(kick&&kd==='mixer'&&a.pl==='in'&&mv&&d<4*s)aiPlan(a,'off',.9);
  if(!weak)a.wk=false;a.wait=a.pl!=='in'&&(a.pl==='off'||!turn);
  // ---- where to ----
  if(P.av)a.avT=(a.avT||0)+dt;else a.avT=0;if(a.avT>.7||Math.random()<dt*.28){a.strafe=-a.strafe;a.avT=0}
  const shotAt=Q.fireT>0||Q.state==='ult';if(shotAt&&Math.random()<dt*1.4)a.strafe=-a.strafe;
  let mx=0,mz=0,k=1;const side=(q,f)=>{mx=-uz*a.strafe*q+ux*f;mz=ux*a.strafe*q+uz*f};
  if(a.pl==='in'){const w=qAtk&&Q.state!=='atkT'&&d>reach&&d<8*s&&!(P.psT>time)&&-(Math.sin(Q.face)*ux+Math.cos(Q.face)*uz)>.4;
    if(w){side(1,d<6.2*s?-.5:0);k=.7}else if(d>reach*.8)side(d>7*s?shotAt?.75:.5:0,1)}
  else if(a.pl==='off'){side(.55,d<10*s?-1:0);if(d>=10*s)k=.7}
  else{const w=MIND.far[kd]*s*(low?1.3:1)*(CB.tr?.8:1),e=d-w;side(1,see===2?.9:clamp(e/(4*s),-1,1));k=shotAt||Math.abs(e)>5*s||see===2?1:.72;
    // of several: spread out to both sides of the hero, so that he never has all of them before him
    if(foes&&!turn&&!CB.tr&&SQT.e&&SQT.e!==F&&a.fl&&d<34*s){const c=SQT.e.P.pos,b=Math.atan2(c.x-Q.pos.x,c.z-Q.pos.z)+a.fl*1.15+Math.sin(time*.55+a.fl)*.22,x=Q.pos.x+Math.sin(b)*w-P.pos.x,z=Q.pos.z+Math.cos(b)*w-P.pos.z,l=Math.hypot(x,z);
      if(see!==2&&!(P.av&&l>3*s)){if(l<1.4*s)mx=mz=0;else{mx=x/l;mz=z/l;k=l<6*s&&!shotAt?.7:1}if(d<6.5*s){mx-=ux*1.1;mz-=uz*1.1}}}}
  if(foes)for(const E of foes)if(E!==F){const ex=P.pos.x-E.P.pos.x,ez=P.pos.z-E.P.pos.z,ed=Math.hypot(ex,ez),R0=5*s;if(ed<R0&&ed>.01){const q=(1-ed/R0)*1.6;mx+=ex/ed*q;mz+=ez/ed*q}}
  aiDodge(F,O,d,ux,uz);if(a.dg){a.dg.t-=dt;if(a.dg.t<=0||!mv)a.dg=null;else{mx=a.dg.x;mz=a.dg.z;k=1}}
  const m=Math.hypot(mx,mz);i.x=m?mx/m:0;i.z=m?mz/m:0;i.mag=m>.08?Math.min(1,k):0;
  if(!i.mag&&mv&&!(P.aimW>0))P.face=lerpAng(P.face,Math.atan2(dx,dz),1-Math.exp(-7*dt));
  if(a.gT>0&&mv&&F.H.MIX&&P.K>.9){i.b=1;return}
  // ---- hands ----
  const shoot=guns&&mv&&(!hold||Q.due)&&!a.dg&&(a.pl!=='in'||d>8*s);
  if(guns&&mv&&P.K>.97){// guns out, or away (Gladion has only his swords)
    const want=a.pl!=='in'||d>9*s;
    if(want&&!P.can&&(d>7*s||a.run>time)||a.pl==='in'&&P.can&&d<(a.jw?11:6.5)*s)i.b=1}
  if(P.can&&shoot){a.bT=(a.bT||0)-dt;if(a.bT<=0){a.bOn=!a.bOn&&!see&&!down;a.bT=a.bOn?aiR(...MIND.burst):aiR(...MIND.rest)*(foes?.7+.5*foes.length:1)}
    if(see||down)a.bOn=false;P.aimT=Math.max(P.aimT||0,.2);if(a.bOn&&d<50&&!(d<4.6*s))i.ah=true}
  if(kd==='mixer'&&mv&&armed&&!hold&&!i.b){// his cannon: aimed, one round, and if it holds the hero fast he is on his way at once
    a.cT=(a.cT??1.2)-dt;if(a.pl!=='in'&&a.cT<=0&&P.ucd<=0&&!see&&!down&&!weak&&d>5*s&&d<50){a.cT=1+Math.random()*2.5;a.xT=0;i.s=1;return}
    if(shotAt&&d<35&&d>8*s&&Math.random()<dt*.5)a.gT=.8+Math.random()*.9;
    if(Q.conc>0&&turn)a.hvT=Math.min(a.hvT??4,.25)}
  if(a.jw&&a.pl==='in'&&kd!=='mixer'&&mv&&!CB.tr&&!P.legLost&&!P.can&&!P.gun&&!P.wasAir&&!see&&!P.av&&!down&&!hold&&!a.dg&&Q.mode==='robot'&&d>4.6*s&&d<8*s&&Math.abs(Q.pos.y-P.pos.y)<2){
    a.jw=false;a.jwT=time+aiR(5,9);a.leap=1.4;i.j=1;i.a=0;return}
  if(a.pl==='in'&&(armed&&d<reach||kick&&(kd==='mixer'?d<9*s&&d>4*s&&i.mag>.9:d<3.6*s))&&mv&&!down&&(a.cd<=0||P.psT>time||SQT.F===F)){if(bigTry(F,O,d,ux,uz,see,1,dt))return;i.a=1}
  else if(mv&&turn&&!down&&!hold&&bigTry(F,O,d,ux,uz,see,0,dt))return;
  if(P.state==='atkH'&&Math.random()<dt*(F.isPlayer?7:G.squadBattle?BAL.comb[BAL.n]:2.6))i.a=1;
  if((P.state==='atkS'||dueSolo(P))&&Math.random()<dt*7)i.a=1;
  hvAI(F,d,dt);if(kd==='hero'&&P.ucd<=0&&d<4*s&&(mv||dueSolo(P))&&!down&&Math.random()<dt*.5)i.b=1;/* Gladion's great blow */
  // he has one of them in his hands: the others hold their blows and fire until he lets go
  if(hold){i.a=i.s=0;i.ah=false}}
