// ---------- Chugo: brutal, weighty moves picked from the situation ----------
// d: length, a: impact, b: earliest chain, s: limb side, reach/hy: hit point ahead / height (x HSC), r: hit radius,
// kind: damage kind, react: how the target reacts, lunge: step-in speed, arm: punch (blade bonus applies), low: aims at the legs
const HMV={
  jab:   {d:.3, a:.09,b:.17,s:1, reach:2.1,hy:3.0,r:1.6,pow:14,dmg:38,kind:'light',react:'head',lunge:6,arm:1},
  cross: {d:.36,a:.12,b:.21,s:-1,reach:2.3,hy:3.0,r:1.8,pow:18,dmg:48,kind:'heavy',react:'head',lunge:8,arm:1},
  hook:  {d:.42,a:.15,b:.26,s:1, reach:2.0,hy:3.0,r:2.1,pow:22,dmg:56,kind:'heavy',react:'side',lunge:6,arm:1},
  knee:  {d:.44,a:.16,b:.28,s:1, reach:1.7,hy:2.0,r:1.8,pow:20,dmg:58,kind:'heavy',react:'body',lunge:8},
  upper: {w:-.03,d:.62,a:.2, b:.42,s:-1,reach:1.9,hy:3.1,r:2.0,pow:22,dmg:84,kind:'down',react:'launch',lunge:5,arm:1},
  round: {w:.03,d:.64,a:.25,b:.44,s:1, reach:2.5,hy:2.9,r:2.4,pow:30,dmg:90,kind:'down',react:'push',lunge:7},
  lowkick:{d:.46,a:.17,b:.3,s:-1,reach:2.2,hy:.9, r:2.1,pow:16,dmg:58,kind:'heavy',react:'side',lunge:6,low:1},
  smash: {d:.7, a:.32,b:.52,s:1, reach:2.1,hy:2.6,r:2.4,pow:30,dmg:96,kind:'down',react:'crush',lunge:6,arm:1},
  rip:   {d:.9, a:.58,b:.86,s:1, reach:2.2,hy:2.8,r:2.2,pow:30,dmg:80,kind:'down',react:'push',lunge:8,arm:1,grab:.14},
  stomp: {d:.56,a:.25,b:.5, s:1, reach:1.9,hy:.5, r:2.2,pow:20,dmg:62,kind:'heavy',react:'stomp',lunge:6,low:1},
  drive: {d:.62,a:.22,b:.44,s:-1,reach:2.7,hy:3.0,r:2.3,pow:34,dmg:92,kind:'down',react:'push',lunge:14,arm:1},/* leaping power straight (superman punch) */
  front: {d:.52,a:.17,b:.36,s:1, reach:2.4,hy:2.4,r:2.0,pow:32,dmg:72,kind:'down',react:'push',lunge:13},
  legHit:{w:-.03,wm:.04,d:.84,a:.36,b:.6, s:1, reach:2.3,hy:2.4,r:2.2,pow:28,dmg:62,kind:'heavy',react:'body',lunge:9,arm:1},/* one leg gone: thrown forward off the knee (19a2) */
  // Slabshot (V403): the whole trunk swings the forearm out, back, then both fists come down. wide: the arm mows down everyone it meets, hold: light and heavy blows do not stop him
  hvSwat:{d:.86,a:.36,b:.56,s:1, reach:2.3,hy:3.1,r:2.5,pow:30,dmg:74,kind:'heavy',react:'side',lunge:9,arm:1,fore:1,wide:1,hold:1},
  hvBack:{d:.84,a:.21,b:.5, s:1, reach:2.3,hy:3.1,r:2.5,pow:32,dmg:80,kind:'heavy',react:'side',lunge:8,arm:1,fore:1,wide:1,hold:1},
  hvSlam:{d:1.3,a:.5, b:1.0,s:1, reach:2.2,hy:2.2,r:2.5,pow:42,dmg:138,kind:'down',react:'crush',lunge:8,arm:1,wide:1,hold:1},
  // the shoulder charge and the wound-up blow (15c); stop: the step in ends in front of him
  hvRam: {d:1.15,a:.6,b:.6, s:-1,reach:2.1,hy:3.1,r:2.2,pow:34,dmg:72,kind:'heavy',react:'body',lunge:0,hold:1},
  // the two of 15d
  hvPin: {d:1.6,a:.3, b:1.25,s:1, reach:1.9,hy:.5,r:2.2,pow:22,dmg:46,kind:'heavy',react:'stomp',lunge:0,low:1,hold:1},
  hvDrop:{d:1.6,a:99,b:9, s:1, reach:2.1,hy:2.2,r:2.5,pow:44,dmg:150,kind:'down',react:'crush',lunge:0,arm:1,hold:1},
  hvPow: {d:1.3,a:.6, b:1.1,s:1, reach:2.5,hy:3.0,r:2.4,pow:44,dmg:215,kind:'down',react:'push',lunge:19,arm:1,hold:1,stop:1},
  air:   {d:.6, a:.1, b:.6, s:1, reach:1.6,hy:1.0,r:2.3,pow:28,dmg:76,kind:'down',react:'push',lunge:0,air:1}};
const HCHAIN={close:[['jab','knee','smash'],['hook','knee','upper']],mid:[['jab','cross','hook','drive'],['jab','cross','lowkick','smash']],far:[['cross','hook','drive'],['front','hook','smash']]};
const HVCH=['hvSwat','hvBack','hvSlam'];
// worth ripping an arm off? (an arm already beaten up, or the robot is nearly finished)
function canRip(O){return false;if(!O||!canSever(O))return false;const LB=limbState(O);return (!LB.arm1.cut&&LB.arm1.d>90)||(!LB['arm-1'].cut&&LB['arm-1'].d>90)||(O.P.hp<O.S.hp*.3&&!(LB.arm1.cut&&LB['arm-1'].cut))}
function startHero(F){F.tgtForce=true;const P=F.P;if(P.K<.9)return;if(P.blade&&!kickOnly(F))return startSword(F);if(!enUse(F,1))return;const O=opp(F),s=F.H.HSC,d=O?Math.hypot(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z)/s:99,air=P.pos.y>(P.gy||0)+1.2,sp=Math.hypot(P.vel.x,P.vel.z);
  let ch;if(air)ch=[F.H.MIX&&!P.legLost?'hvDrop':'air'];else if(O&&(O.P.state==='down'||O.P.state==='getup')&&d<3.6)ch=pinOk(F,O)?['hvPin']:['stomp','stomp'];else if(ramOk(F,d,sp))ch=['hvRam'];else if(ddgStrong(P)&&actOk(F)&&d<9){ch=['gF3'];P.evW=0}else if(actOk(F))ch=actRow(F);else if(!F.H.MIX&&sp>F.S.walk*1.15&&d>3)ch=['front','hook','drive'];else if(O&&O.P.state==='guard')ch=['lowkick',F.H.MIX?'hvSlam':'smash'];
  else if(F.H.MIX)ch=HVCH.slice();
  else{const set=d<2.7?HCHAIN.close:d<4.4?HCHAIN.mid:HCHAIN.far;ch=set[(P.combo|0)%2===0?0:Math.random()<.5?0:1].slice()}
  if(ch[ch.length-1]!=='drive'&&ch.length>2&&canRip(O)&&Math.random()<.65)ch[ch.length-1]='rip';
  if(!air&&kickOnly(F)){if(F.H.MIX&&ch[0]!=='hvRam')return;if(!F.H.MIX)ch=Math.random()<.5?['front','lowkick','knee']:['lowkick','front']}
  if(!air&&legArm(F))ch=['legHit'];P.state='atkH';P.chain=ch;P.step=0;P.mv=ch[0];P.st=0;P.hitDone=false;P.queued=false;P.grab=null;P.hvHit=false;P.hvQ=0;P.rm=null;P.pwH=P.mv==='hvSwat'&&!!F.inp.ah;P.pwK=0;steerFace(F);if(P.mv==='hvRam')ramStart(F);atkSide(F);aimBlow(F);if(F.H.MIX)finStart(F);heroWhoosh(P.mv);if(P.mv==='hvDrop'){P.vy=Math.max(P.vy,7);P.chT=P.slamT=0;P.dpx=null}else if(air){P.vy=Math.min(P.vy,-14)}}
function heroWhoosh(mv){try{const M=HMV[mv];if(M.arm)sfx.swing();else{bnoise(.14,.16,1800,2);tone(150,.12,'sine',.05,90)}}catch(e){}}
function updHero(F,dt){if(F.P.mv==='hvRam'){if(F.P.rm)ramUpd(F,dt);else F.P.state='move';return}if(F.H.MIX&&(finUpd(F,dt)||powUpd(F,dt)))return;const P=F.P,inp=F.inp,s=F.H.HSC,M=HMV[P.mv],O=opp(F),f=fwd(F),/* an enemy's first blow is drawn back long enough to be seen (.3 s); the clip runs on the same clock */tell=CB.on&&!F.isPlayer&&P.step===0&&P.st<M.a&&M.a<.3?M.a/.3:1;P.st+=dt*tell*(P.mv==='hvSlam'&&!P.hvHit&&!F.isPlayer&&P.st>M.a+.08&&P.st<M.b?.5:1);/* an enemy who has struck beside him stays down there a while: the moment to hit him */const u=P.st;
  if(M.air){if(u<.45){P.vel.x=f.x*15*s;P.vel.z=f.z*15*s;P.vy=Math.min(P.vy,-12)}else P.vel.multiplyScalar(Math.pow(.02,dt))}
  else if(ACT[P.mv])actMove(F,dt);
  else if(P.stp&&u<M.b&&stompGo(F,dt,M.a-u)){}
  else if(P.bnc>time)P.vel.multiplyScalar(Math.pow(.02,dt));
  else if(u<(M.grab||M.a)+.03&&M.lunge){const dd=O?O.P.pos.distanceTo(P.pos):99;if(dd>(M.reach+.3)*s||M.lunge>=10&&!M.stop){P.vel.x=f.x*M.lunge*s*tell;P.vel.z=f.z*M.lunge*s*tell}else{P.vel.x*=.6;P.vel.z*=.6}}
  else P.vel.multiplyScalar(Math.pow(.02,dt));
  // grab: seize the enemy and hold it in front of you until the yank
  if(M.grab&&!P.grab&&u>=M.grab&&u<M.grab+.1){for(const T of opponentsOf(F)){const dx=T.P.pos.x-P.pos.x,dz=T.P.pos.z-P.pos.z;if(Math.hypot(dx,dz)<(M.reach+1.6)*s&&T.P.hp>0&&T.P.state!=='down'&&T.P.state!=='getup'&&!(T.P.state==='ult'&&T.P.hp>0)){P.grab=T;try{clank(260,0,.14);clank(180,.04,.12)}catch(e){}break}}
    if(!P.grab){P.mv='hook';P.st=HMV.hook.a-.02;return}}
  if(P.grab&&u<M.a){const T=P.grab,TP=T.P;TP.state='hurt';TP.st=0;TP.hurtT=.6;TP.react='side';TP.vel.set(0,0,0);const gx=P.pos.x+f.x*(M.reach+.2)*s,gz=P.pos.z+f.z*(M.reach+.2)*s;TP.pos.x+=(gx-TP.pos.x)*Math.min(1,dt*14);TP.pos.z+=(gz-TP.pos.z)*Math.min(1,dt*14);TP.face=Math.atan2(-f.x,-f.z);if(Math.random()<.3)burst(gx,P.pos.y+2.8*s,gz,2,5,.6)}
  // active window: the hit lands the first frame it connects
  const uw=u-(M.w||0)-(F.H.MIX&&M.wm||0);// w (wm: Slabshot, on top): how much later (or earlier) than the pose's clock the limb is really there
  if(uw>=M.a&&uw<M.a+(M.air?.4:.08)&&!P.hitDone){const bld=M.arm&&F.H.BLD&&F.H.BLD.c>.8,rch=(M.reach+(bld?.8:0))*s,cx=P.pos.x+f.x*rch,cy=P.pos.y+M.hy*s,cz=P.pos.z+f.z*rch,r=M.r*s*(bld?1.3:1);
    let hit=false;const tg=P.grab?[P.grab]:opponentsOf(F);if(tg.length>1&&M.arm)tg.sort((a,b)=>a.P.pos.distanceToSquared(P.pos)-b.P.pos.distanceToSquared(P.pos));for(const T of tg)if(P.grab||!(hit&&M.arm&&P.mv!=='smash'&&!M.wide)/* one fist, one enemy */&&(P.stp?P.stp.T===T:hitTest(T,cx,cy,cz,r*.85)||M.arm&&guardMeets(F,T,rch))){if(P.mv==='hvSlam')T.P.psT=0;/* nobody stands through that */const bl=!P.grab&&!M.low&&(M.arm?blowBlocked(F,T,cy):segBlocked(T,{x:P.pos.x,y:cy,z:P.pos.z},{x:T.P.pos.x,y:cy,z:T.P.pos.z}));
      if(P.grab){T.P.state='move';limbHit(F,T,new V3(T.P.pos.x,T.P.pos.y+2.8*T.H.HSC,T.P.pos.z),f,999,{arm:1,force:1})}
      if(damage(F,T,M.dmg*(P.mv==='hvPow'?P.pwK:bld?1.3:1),f,bl?'block':M.kind,cx,cy,cz,M.react)){hit=true;if(bl)backLater(F,T,f,2.5*s);else{actReact(F,T,M);if(M.big)bigLand(F,T,M)}}}
    P.grab=null;
    if(hit||(M.air?u>M.a+.38:uw>=M.a+.05)){P.hitDone=true;if(!hit)ddgMiss(F);if(P.mv==='hvSlam'){P.hvHit=hit;P.hvQ=1}const n=strike(cx,cy,cz,r,f.x,f.z,M.pow,M.kind==='down'?9:4);if(bld)bladeSfx(2);
      if(hit){if(M.kind==='down'){hitstop=Math.max(hitstop,.08);shake=Math.max(shake,.45)}else{hitstop=Math.max(hitstop,.05);shake=Math.max(shake,.18)}try{M.arm?sfx.hit():sfx.slam()}catch(e){}}
      else if(n){sfx.hit();hitstop=.04;shake=Math.max(shake,.12)}
      if(P.mv==='smash'||P.mv==='stomp'||P.mv==='gF3'||P.mv==='kS'||P.mv==='kC'){puff(cx,P.pos.y+.3,cz,14,7,1.4);fxStones(cx,P.pos.y,cz,8,8,.11)}}}
  if(P.hvQ&&P.mv==='hvSlam'&&u>M.a+.07){P.hvQ=0;hvQuake(F,P.pos.x+f.x*M.reach*s,P.pos.z+f.z*M.reach*s)}
  if(M.air&&u>.15&&P.pos.y<=(P.gy||0)+.05){puff(P.pos.x,P.pos.y+.3,P.pos.z,10,6,1.2);P.state='move';P.step=0;return}
  if(inp.a&&u>.06)P.queued=true;P.ahT=inp.ah?(P.ahT||0)+dt:0;
  if(u>=M.b&&P.queued&&P.step===P.chain.length-2&&(!ACT[P.mv]||P.ahT>.22)&&hldTry(F,F.H.MIX?'slam':'swing'))return;
  if(u>=M.b&&P.queued&&P.step<P.chain.length-1){P.step++;P.mv=P.chain[P.step];P.st=0;P.hitDone=false;P.queued=false;P.grab=null;steerFace(F);atkSide(F);aimBlow(F);heroWhoosh(P.mv)}
  else if(u>=M.d||actCut(F,u)){P.state='move';P.step=0;P.grab=null}}
// both fists and his whole weight on the road: it cracks and jumps, whoever stands near reels (the one under the fists has had his)
function hvQuake(F,x,z){const s=F.H.HSC,y=groundAt(x,z,F.P.pos.y+1),R=5*s;fxDust(x,y+.05,z,3.4*s,.6);fxStones(x,y,z,14,11,.13);
  for(const T of opponentsOf(F)){const p=T.P.pos,dx=p.x-F.P.pos.x,dz=p.z-F.P.pos.z,d=Math.hypot(dx,dz)||1;if(T.P.hp<=0||d>R||Math.abs(p.y-F.P.pos.y)>1.5||T.P.state!=='move'||T.P.mode!=='robot')continue;hitFx('none',()=>damage(F,T,16,new V3(dx/d,0,dz/d),'heavy',p.x,p.y+.5*T.H.HSC,p.z,'body'))}
  shake=Math.max(shake,F.isPlayer||F.P.pos.distanceTo(FIGHTERS[0].P.pos)<40?.6:.2);try{sfx.slam();bnoise(.35,.4,220,1)}catch(e){}}
// poses: heavy anticipation -> full-body extension -> recovery, guard up in between
function heroPose(F,setT){const P=F.P,M=HMV[P.mv]||HMV.jab,u=P.st,s=P.ms||M.s,o=-s,HIP=F.H.HIP,w=u<M.a,k=!w&&u<M.a+.14;let hy=HIP-.1;
  for(const q of[1,-1]){setT('sh'+q,-1.15,0,q*.1);setT('el'+q,-2.0);setT('th'+q,q===s?.15:-.25,0,q*.07);setT('kn'+q,.35)}setT('chest',.22);setT('neck',-.15);
  switch(P.mv){
    case 'jab':case 'cross':if(w){setT('chest',.2,s*.35);setT('sh'+s,-1.0,0,s*.15);setT('el'+s,-2.1)}else if(k){setT('chest',.35,-s*.6);setT('waist',.1,-s*.25);setT('sh'+s,-1.62,0,s*.02);setT('el'+s,-.04);setT('th'+o,-.5);setT('kn'+o,.5);setT('th'+s,.45);hy=HIP-.16}break;
    case 'hook':if(w){setT('chest',.15,s*.65);setT('sh'+s,-1.25,0,s*1.05);setT('el'+s,-1.4)}else if(k){setT('chest',.3,-s*.85);setT('waist',.1,-s*.35);setT('sh'+s,-1.55,0,-s*.3);setT('el'+s,-1.25);setT('th'+o,-.45)}break;
    case 'upper':if(w){hy=HIP-.35;setT('chest',.4,s*.35);setT('sh'+s,.2,0,s*.2);setT('el'+s,-1.9);for(const q of[1,-1]){setT('kn'+q,.75);setT('th'+q,-.35)}}
      else if(k){hy=HIP+.1;setT('chest',-.3,-s*.4);setT('sh'+s,-2.8,0,s*.05);setT('el'+s,-1.25);setT('neck',.25);setT('kn1',.08);setT('kn-1',.08);setT('ft'+s,-.4)}break;
    case 'knee':if(w){for(const q of[1,-1]){setT('sh'+q,-1.55,0,q*.05);setT('el'+q,-.5)}setT('th'+s,.35);setT('kn'+s,.6)}else if(k){setT('th'+s,-1.8,0,s*.05);setT('kn'+s,2.3);setT('ft'+s,.35);setT('chest',.55);for(const q of[1,-1]){setT('sh'+q,-.9,0,q*.05);setT('el'+q,-1.1)}hy=HIP+.05}break;
    case 'round':if(w){setT('hips',0,s*.5);setT('chest',.05,s*.45);setT('th'+s,-.9,0,s*.6);setT('kn'+s,1.9);setT('kn'+o,.35)}
      else if(k){setT('hips',0,-s*.9);setT('chest',-.1,-s*.5,-s*.45);setT('th'+s,-1.55,0,s*1.15);setT('kn'+s,.12);setT('ft'+s,.4);setT('th'+o,.1);setT('kn'+o,.25);setT('sh'+s,-.3,0,s*.7);setT('el'+s,-.6);setT('sh'+o,-.9,0,o*.6)}break;
    case 'drive':if(w){hy=HIP-.32;setT('chest',.3,s*.55);setT('waist',.1,s*.2);setT('sh'+s,.45,0,s*.25);setT('el'+s,-1.75);setT('sh'+o,-1.35,0,o*.2);setT('el'+o,-1.5);
        setT('th'+o,-.55,0,o*.1);setT('kn'+o,.95);setT('th'+s,.25);setT('kn'+s,.7);setT('ft'+o,-.2)}
      else if(k){hy=HIP+.12;setT('chest',.2,-s*.75);setT('waist',.05,-s*.3);setT('hips',0,-s*.2);setT('neck',-.15);setT('sh'+s,-1.62,0,s*.06);setT('el'+s,-.04);setT('sh'+o,-.6,0,o*.45);setT('el'+o,-1.7);
        setT('th'+o,-.95,0,o*.08);setT('kn'+o,1.25);setT('ft'+o,-.2);setT('th'+s,.75,0,s*.05);setT('kn'+s,.55);setT('ft'+s,.3)}
      else{setT('chest',.15,-s*.35);setT('sh'+s,-1.2,0,s*.1);setT('el'+s,-.6);setT('th'+o,-.4);setT('kn'+o,.6)}break;
    case 'lowkick':if(w){setT('hips',0,s*.35);setT('th'+s,.4,0,s*.25);setT('kn'+s,.9)}else if(k){setT('hips',0,-s*.55);setT('chest',.1,-s*.35);setT('th'+s,-.85,0,s*.45);setT('kn'+s,.15);setT('ft'+s,.2);setT('th'+o,.1)}break;
    case 'smash':if(w){for(const q of[1,-1]){setT('sh'+q,-3.05,0,q*.12);setT('el'+q,-.75)}setT('chest',-.35);setT('waist',-.15);setT('neck',.1);hy=HIP+.05}
      else if(k){for(const q of[1,-1]){setT('sh'+q,-.95,0,q*.06);setT('el'+q,-.2)}setT('chest',.75);setT('waist',.3);setT('neck',-.35);setT('th'+s,-.7);setT('kn'+s,.9);setT('th'+o,.35);setT('kn'+o,.4);hy=HIP-.4}break;
    case 'rip':if(u<M.grab){for(const q of[1,-1]){setT('sh'+q,-1.3,0,q*.05);setT('el'+q,-1.2)}setT('chest',.3)}
      else if(w){for(const q of[1,-1]){setT('sh'+q,-1.5,0,q*.02);setT('el'+q,-.35)}setT('chest',.25,s*.2);setT('th'+o,-.3);setT('kn'+o,.4);hy=HIP-.15}
      else if(k){setT('sh'+s,.55,0,s*.35);setT('el'+s,-1.7);setT('sh'+o,-1.4,0,o*.1);setT('el'+o,-.3);setT('chest',-.35,s*.7);setT('waist',-.1,s*.3);setT('th'+s,.35);setT('th'+o,-.55);setT('kn'+o,.55);hy=HIP-.12}break;
    case 'stomp':if(w){setT('th'+s,-1.5,0,s*.05);setT('kn'+s,2.0);setT('ft'+s,.3);setT('chest',.35);for(const q of[1,-1]){setT('sh'+q,-.5,0,q*.45);setT('el'+q,-1.0)}hy=HIP+.05}
      else if(k){setT('th'+s,-.45);setT('kn'+s,.35);setT('ft'+s,-.1);setT('th'+o,.35);setT('kn'+o,.7);setT('chest',.6);for(const q of[1,-1]){setT('sh'+q,-.3,0,q*.5);setT('el'+q,-.8)}hy=HIP-.3}break;
    case 'front':if(w){setT('th'+s,-1.4);setT('kn'+s,2.0);setT('chest',-.05)}else if(k){setT('th'+s,-1.6);setT('kn'+s,.05);setT('ft'+s,-.5);setT('chest',-.35);for(const q of[1,-1]){setT('sh'+q,.3,0,q*.4);setT('el'+q,-.9)}setT('th'+o,.15);setT('kn'+o,.3)}break;
    case 'air':setT('th'+s,-1.45);setT('kn'+s,.05);setT('ft'+s,-.4);setT('th'+o,-1.3);setT('kn'+o,2.1);setT('chest',-.2);for(const q of[1,-1]){setT('sh'+q,.55,0,q*.6);setT('el'+q,-.5)}hy=HIP;break}
  return hy}
// ---------- Chugo attack 2: blade fighting in the style of the live-action robot films ----------
// heavy coils and full-body follow-through, leaping chops, impaling an enemy and lifting it on the blade
const SMV={
  slashR:{w:.02,d:.56,a:.2, b:.34,s:-1,reach:3.0,hy:2.8,r:2.4,pow:22,dmg:70,kind:'heavy',react:'side',lunge:9,blk:1},
  slashL:{w:.02,d:.56,a:.2, b:.34,s:1, reach:3.0,hy:2.8,r:2.4,pow:22,dmg:70,kind:'heavy',react:'side',lunge:9,blk:1},
  slashDown:{w:.07,d:.8,a:.4, b:.6, s:-1,reach:2.9,hy:2.6,r:2.6,pow:30,dmg:105,kind:'down',react:'push',lunge:11,blk:1,leap:13},
  sweep:{w:-.07,d:.95,a:.36,b:.66,s:1, reach:0,hy:2.6,r:4.9,pow:34,dmg:84,kind:'down',react:'push',lunge:0,aoe:1,spin:1},
  heart:{d:1.0,a:.3, b:.86,s:-1,reach:3.3,hy:3.0,r:1.6,pow:20,dmg:120,kind:'heavy',react:'body',lunge:15,pin:1},
  limb: {d:.6, a:.24,b:.42,s:-1,reach:3.0,hy:1.1,r:1.9,pow:18,dmg:52,kind:'heavy',react:'side',lunge:10,limb:1},
  airSlam:{d:.7,a:99,b:.6,s:-1,reach:2.6,hy:.6,r:5.2,pow:40,dmg:120,kind:'down',react:'push',lunge:0,aoe:1,air:1},
  cleave:{w:.08,d:1.1,a:.5, b:.86,s:-1,reach:2.7,hy:2.5,r:2.5,pow:42,dmg:170,kind:'down',react:'cleave',lunge:6,exec:1,leap:9}};
function resolveSM(mv,O){if(mv==='gB3')return O&&O.P.hp>0&&O.P.hp<=balExec(O)?'gB3x':mv;if(mv==='cleave'&&!(O&&O.P.hp<=balExec(O)))return 'slashDown';return mv}
function startSword(F){F.tgtForce=true;const P=F.P;if(P.K<.9||P.mode!=='robot')return;if(!enUse(F,1.5))return;const O=opp(F),s=F.H.HSC,d=O?Math.hypot(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z)/s:99;
  if(P.pos.y>(P.gy||0)+1.2){if(!P.blade){P.blade=true;bladeSfx(1)}P.state='atkS';P.chain=['airSlam'];P.step=0;P.mv='airSlam';P.st=0;P.hitDone=false;P.queued=false;P.pin=null;P.slamT=0;P.chT=0;P.hitSet=null;P.vy=Math.max(P.vy,6);steerFace(F);P.ms=1;try{sfx.swing()}catch(e){}return}
  if(dueTry(F))return;// Gladion's own strokes (18c2); what follows is for one who has lost a leg
  const around=opponentsOf(F).filter(T=>T.P.hp>0&&Math.hypot(T.P.pos.x-P.pos.x,T.P.pos.z-P.pos.z)<5.4*s).length;let ch;
  if(actOk(F)&&!(O&&(O.P.state==='down'||O.P.state==='getup')))ch=actBlade.slice();
  else if(around>=2)ch=['sweep','slashDown'];
  else if(O&&O.P.hp<=balExec(O)&&d<5)ch=['slashR','cleave'];
  else if(O&&(O.P.state==='down'||O.P.state==='getup'))ch=['slashDown'];
  else if(d>4.6)ch=Math.random()<.6?['heart']:['slashDown','slashR'];
  else{const C=[['slashR','slashL','heart'],['slashR','limb','slashDown'],['slashL','slashR','limb','cleave'],['limb','slashL','heart']];ch=C[hldTry(F,'skew',null,1)?Math.random()<.5?0:3:Math.random()*C.length|0].slice()}/* the hold is ready again: a chain that ends in the thrust */
  if(!P.blade){P.blade=true;bladeSfx(1)}P.bladeT=3.2;
  P.state='atkS';P.chain=ch;P.step=0;P.mv=resolveSM(ch[0],O);P.st=0;P.hitDone=false;P.queued=false;P.leapt=false;P.pin=null;steerFace(F);atkSide(F);aimBlow(F);try{sfx.swing()}catch(e){}}
// does this swing reach T? slashes sample a horizontal arc in front, chops a vertical arc, thrusts a straight line
function swordReach(F,M,T,f){const P=F.P,s=F.H.HSC,ts=T.H.HSC,dx=T.P.pos.x-P.pos.x,dz=T.P.pos.z-P.pos.z,dd=Math.hypot(dx,dz);if(dd>(M.reach+2.5)*s+1.5*ts)return false;
  const r=.95*s,y0=Math.min(P.pos.y,(P.gy??P.pos.y)+1.5*s),fx=f.x,fz=f.z,rx=fz,rz=-fx,R=(M.reach+.5)*s;
  if(M.pin||M.limb){for(let k=0;k<=8;k++){const d=s*.8+(R+.8*s-s*.8)*k/8;for(const o of[-.45,0,.45])if(hitTest(T,P.pos.x+fx*d+rx*o*s,y0+M.hy*s,P.pos.z+fz*d+rz*o*s,r*1.15))return true}return false}
  if(P.mv==='slashDown'||P.mv==='cleave'||M.chop){for(let k=0;k<=8;k++){const a=k/8*PI*.5,d=s+Math.sin(a)*(R-s),y=y0+(.5+4.3*Math.cos(a))*s;if(hitTest(T,P.pos.x+fx*d,y,P.pos.z+fz*d,r*1.1))return true}return false}
  for(let k=0;k<=10;k++){const a=-1.05+2.1*k/10;for(const dist of[R*.55,R]){const x=P.pos.x+(fx*Math.cos(a)+rx*Math.sin(a))*dist,z=P.pos.z+(fz*Math.cos(a)+rz*Math.sin(a))*dist;if(hitTest(T,x,y0+M.hy*s,z,r))return true}}return false}
function updSword(F,dt){const P=F.P,s=F.H.HSC,M=SMV[P.mv],O=opp(F),f=fwd(F),inp=F.inp;P.st+=dt;const u=P.st;P.bladeT=3.2;
  if(M.air){if(!P.hitDone){faceOpp(F,.3);if(u<.22){P.vel.multiplyScalar(Math.pow(.05,dt));P.vy=Math.max(P.vy,2)}else{P.vy=Math.min(P.vy,-48*Math.sqrt(s));/* down in front of him, as far off as the blades reach; the chop is timed to end on the road */const tl=(P.pos.y-(P.gy||0))/-P.vy,v=O&&O.P.hp>0&&tl>.02?clamp((Math.hypot(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z)-AIRD*s)/tl,-6*s,16*s):O?0:7*s;P.vel.x=f.x*v;P.vel.z=f.z*v;
        if(!P.chT&&tl<.19)P.chT=u;if(P.chT)airChop(F,f)}
      if(u>.22&&P.pos.y<=(P.gy||0)+.08){P.hitDone=true;P.slamT=u;airSlamHit(F)}else if(u>3){P.state='move'}}
    else{P.vel.multiplyScalar(Math.pow(.002,dt));if(u-P.slamT>M.d)P.state='move'}return}
  if(M.leap&&!P.leapt&&u>M.a*.35){P.leapt=true;P.vy=M.leap*Math.sqrt(s);puff(P.pos.x,P.pos.y+.2,P.pos.z,8,5,1)}
  if(M.spin){if(u<M.a+.3)P.face+=PI*2/(M.a+.3)*dt;P.vel.multiplyScalar(Math.pow(.03,dt))}
  else if(ACT[P.mv])actMove(F,dt);
  else if(P.bnc>time)P.vel.multiplyScalar(Math.pow(.02,dt));
  else if(u<M.a+.03&&M.lunge){const dd=O?O.P.pos.distanceTo(P.pos):99;if(dd>(M.reach+.3)*s||M.lunge>=14||M.leap){P.vel.x=f.x*M.lunge*s;P.vel.z=f.z*M.lunge*s}else{P.vel.x*=.6;P.vel.z*=.6}}
  else P.vel.multiplyScalar(Math.pow(.02,dt));
  // active window: the blade sweeps a whole arc (or thrust line) over several frames; each enemy is hit once per swing
  const uw=u-(M.w||0);// w: from the pose's clock to the moment the blades are really there
  if(uw<M.a-.05){P.hitSet=null;P.swFx=false}
  if(uw>=M.a-.04&&uw<M.a+(M.spin?.42:.12)&&!P.hitDone){if(!P.hitSet)P.hitSet=new Set();if(uw>=M.a+(M.spin?.4:.1))P.hitDone=true;const rch=M.reach*s,cx=P.pos.x+f.x*rch,cy=P.pos.y+M.hy*s,cz=P.pos.z+f.z*rch;let any=false;
    for(const T of opponentsOf(F)){const tp=T.P,ts=T.H.HSC;if(P.hitSet.has(T)||tp.hp<=0)continue;let hitIt,dir=f;
      if(M.aoe){const dx=tp.pos.x-P.pos.x,dz=tp.pos.z-P.pos.z,dist=Math.hypot(dx,dz);hitIt=dist<M.r*s+1.1*ts&&Math.abs(tp.pos.y-P.pos.y)<4*s&&(!M.spin||bladePass(F,T));if(hitIt&&dist>.01)dir=new V3(dx/dist,0,dz/dist)}
      else hitIt=swordReach(F,M,T,f)||M.blk&&guardMeets(F,T,rch);
      if(!hitIt)continue;P.hitSet.add(T);
      if(M.limb&&canSever(T)){const LB=limbState(T),armOk=!LB.arm1.cut||!LB['arm-1'].cut,arm=armOk&&Math.random()<.5;limbHit(F,T,new V3(tp.pos.x,tp.pos.y+(arm?2.8:.9)*ts,tp.pos.z),f,999,{force:1,arm,low:!arm,blade:1})}
      let dmg=M.dmg;if(M.exec&&tp.hp<=balExec(T))dmg=tp.hp/(T.S.def*(F.S.atk||1))+3;
      const bl=M.blk&&blowBlocked(F,T,cy);
      if(damage(F,T,dmg,dir,bl?'block':M.kind,cx,cy,cz,P.mv==='slashDown'&&(tp.state==='down'||tp.state==='getup')&&!tp.thr?'stomp':M.react)){any=true;if(bl)backLater(F,T,f,3.2*s);else actReact(F,T,M);if(tp.hp<=0&&(M.exec||((/^(slash[RL]|sweep|gB[12])$/.test(P.mv))&&Math.random()<.6))){const E=HITQ.find(e=>e.T===T&&e.A===F&&!e.t)||hitAdd(F,T,dir,M.dmg,tp.pos.x,cy,tp.pos.z);E.go=bisect(T,dir,!M.exec,-(P.ms||1));tp.thr=null;tp.vel.set(0,0,0);tp.vy=0}else if(M.pin&&tp.hp>0&&!P.pin){P.pin=T;P.pk=1;try{clank(700,0,.15);clank(320,.05,.15)}catch(e){}}}}
    if(!P.swFx&&u>=M.a){P.swFx=true;strike(cx,cy,cz,M.r*s,f.x,f.z,M.pow,M.kind==='down'?9:4);bladeSfx(2);if(M.leap)puff(cx,P.pos.y+.3,cz,14,7,1.5)}
    if(any){hitstop=Math.max(hitstop,M.kind==='down'||M.pin?.09:.05);shake=Math.max(shake,M.kind==='down'?.55:.28);try{sfx.hit()}catch(e){}}}
  // impaled: the enemy hangs on the blade, gets lifted, then the blades are ripped out
  if(P.pin&&P.pk){P.pk=0;if(hldTry(F,'skew',P.pin))return}// over his head and down behind him (18c); without room for it the enemy is only lifted
  if(P.pin){const T=P.pin,tp=T.P;if(u<.74&&tp.hp>0){const lift=ss(M.a,.66,u)*2.2*s,bx=P.pos.x+f.x*(M.reach-.2)*s,bz=P.pos.z+f.z*(M.reach-.2)*s;
      tp.state='hurt';tp.st=0;tp.hurtT=.4;tp.react='body';tp.vel.set(0,0,0);tp.vy=0;tp.wasAir=true;tp.pos.x+=(bx-tp.pos.x)*Math.min(1,dt*16);tp.pos.z+=(bz-tp.pos.z)*Math.min(1,dt*16);tp.pos.y=(P.gy||P.pos.y)+lift;tp.face=Math.atan2(-f.x,-f.z);
      if(Math.random()<.12)burst(bx,P.pos.y+3*s+lift,bz,2,5,.6)}
    else{tp.hurtT=0;if(tp.hp>0)damage(F,T,40,f,'down',tp.pos.x,tp.pos.y+2*T.H.HSC,tp.pos.z,'push');try{sfx.slam()}catch(e){}shake=Math.max(shake,.4);P.pin=null}}
  if(inp.a&&u>.08)P.queued=true;P.ahT=inp.ah?(P.ahT||0)+dt:0;if(P.mv==='gB2'&&u>=M.b&&P.queued&&P.ahT>.22)P.chain[2]='heart';/* held: the thrust */
  if(u>=M.b&&P.queued&&!P.pin&&P.step<P.chain.length-1){P.step++;P.mv=resolveSM(P.chain[P.step],O);P.st=0;P.hitDone=false;P.queued=false;P.leapt=false;steerFace(F);atkSide(F);aimBlow(F);try{sfx.swing()}catch(e){}}
  else if(u>=M.d||actCut(F,u)){P.state='move';P.step=0;P.pin=null}}
// the jumping strike lands: one blade driven into the ground, shockwave, stones and a few sparks all around
// the blow out of the air: whoever the falling blades touch is cut by them (sparks on both cuts, 15b); the others near the landing are thrown by the ground (airSlamHit)
const AIRD=2.35;
function airChop(F,f,land){const P=F.P,s=F.H.HSC,g=F.edg,M=SMV.airSlam;if(!P.hitSet)P.hitSet=new Set();if(!cutArm(F))return;for(const T of opponentsOf(F)){const t=T.P,ts=T.H.HSC,dx=t.pos.x-P.pos.x,dz=t.pos.z-P.pos.z,d=Math.hypot(dx,dz);if(P.hitSet.has(T)||t.hp<=0||d>4.2*s+ts||dx*f.x+dz*f.z<.3*d)continue;
    let on=land&&d<(AIRD+.7)*s&&Math.abs(t.pos.y-P.pos.y)<3*s;if(!on&&g&&g.n&&g.n.blade1)for(const q of[1,-1])if(bodyNear(T,g.n['blade'+q].a,g.n['blade'+q].b,.5*ts).p){on=true;break}
    if(!on)continue;P.hitSet.add(T);const cy=t.pos.y+3.4*ts,bl=blowBlocked(F,T,cy);if(damage(F,T,M.dmg*1.4,f,bl?'block':'down',t.pos.x,cy,t.pos.z,'push')){if(bl)backLater(F,T,f,3.2*s);hitstop=Math.max(hitstop,.09);shake=Math.max(shake,.5);bladeSfx(2);try{sfx.hit()}catch(e){}}}}
function airSlamHit(F){airChop(F,fwd(F),1);const P=F.P,s=F.H.HSC,f=fwd(F),M=SMV.airSlam,cx=P.pos.x+f.x*.8*s,cz=P.pos.z+f.z*.8*s,cy=P.pos.y;let any=false;
  for(const T of opponentsOf(F)){const tp=T.P,dx=tp.pos.x-cx,dz=tp.pos.z-cz,d=Math.hypot(dx,dz);if(F.P.hitSet&&F.P.hitSet.has(T)||tp.hp<=0||d>M.r*s+1.1*T.H.HSC||Math.abs(tp.pos.y-cy)>4*s)continue;
    const dir=d>.01?new V3(dx/d,0,dz/d):f;const near=d<2.4*s;if(hitFx('none',()=>damage(F,T,M.dmg*(near?1.4:1),dir,'down',tp.pos.x,tp.pos.y+1.5*T.H.HSC,tp.pos.z,'push'))/* the ground throws him, no blade touches him */){any=true;tp.vy=Math.max(tp.vy,10)}}
  strike(cx,cy+.5,cz,3*s,f.x,f.z,M.pow,10);if(!cutArm(F))sparks2(cx,cy+.3,cz,0,.5,0,18,8,.9);fxWave(cx,cy+.05,cz,5);fxStones(cx,cy,cz,12,9,.14);
  
  hitstop=Math.max(hitstop,any?.09:.05);shake=Math.max(shake,.75);try{sfx.slam();bladeSfx(2);bnoise(.4,.35,300,1)}catch(e){}}
// a robot cut by both blades (15b): three clipped copies of it fall apart as rigid bodies. horiz: across chest and waist; else down through both shoulders
// It is copied as it stands when the blow lands and stays whole to the eye until both blades have been through it: the function it returns lets it fall apart
function bisect(T,f,horiz,sd){try{const H=T.H,pos=T.P.pos,s=H.HSC;if(!PHYS.ok||T.split)return;H.root.updateMatrixWorld(true);
  {const B=RB.F.get(T);if(B)for(const r of B.R)if(r.on)rbOff(B,r)}// parts that are drawn in groups (20d) are switched off one by one: on again, or the pieces would be copied unseen
  const PC=twinPlanes(T,f,horiz,sd),orig=[];H.root.traverse(o=>{if(o.isMesh)orig.push(o)});
  // centre and size of every mesh; null: hidden
  const at0=orig.map(o=>{let v=o;while(v&&v!==H.root){if(!v.visible)return null;v=v.parent}const g=o.geometry;if(!g.boundingSphere&&g.computeBoundingSphere)g.computeBoundingSphere();
    const bs=g.boundingSphere;return{c:bs?bs.center.clone().applyMatrix4(o.matrixWorld):o.getWorldPosition(new V3()),r:bs?bs.radius*o.matrixWorld.getMaxScaleOnAxis():0}});
  renderer.localClippingEnabled=true;
  const parts=[];for(const pc of PC){const ud=[];H.root.traverse(o=>{ud.push(o.userData);o.userData={}});/* three copies userData as JSON, textures and all: that froze the game for most of a second */let g;try{g=H.root.clone(true)}finally{let q=0;H.root.traverse(o=>{o.userData=ud[q++]})}
    const PL=pc.h.map(h=>new THREE.Plane(h.n.clone(),-h.d)),CM=new Map();let k=0,used=false;
    g.traverse(o=>{if(!o.isMesh)return;const src=orig[k],a=at0[k++];wearCopy(o,src);if(src.onBeforeRender===MECH_ON){o.onBeforeRender=MECH_ON;o.onAfterRender=src.onAfterRender}
      // wholly on this side of a cut, wholly beyond it, or crossed by it: then the plane clips it. Always two planes, so there is one kind of shader
      let out=!a,x=0;if(a)pc.h.forEach((h,i)=>{const d=h.n.dot(a.c)-h.d,r=a.r*.55;if(Math.abs(d)<r)x|=1<<i;else if(d<0)out=true});if(out){o.visible=false;return}if(!x)return;used=true;
      const pl=x===3?PL:x===1?[PL[0],PL[0]]:[PL[1],PL[1]],cl=m=>{const q=m.uuid+x;let c=CM.get(q);if(!c){c=m.clone();c.clippingPlanes=pl;c.side=THREE.DoubleSide;CM.set(q,redetail(c))}return c};o.material=Array.isArray(o.material)?o.material.map(cl):cl(o.material)});
    scene.add(g);g.updateMatrixWorld(true);
    // the cut planes ride with the piece (clipping planes are in world space, so they are re-placed every frame)
    const iv=new THREE.Matrix4().copy(g.matrixWorld).invert();parts.push([g,pc,used?PL.map(plane=>({plane,local:plane.clone().applyMatrix4(iv)})):null])}
  H.root.visible=false;T.split=true;T.halves=[];const R=()=>Math.random()-.5,at=pos.clone();for(const[g,pc,cut]of parts){const nd={grp:g,small:true,phys:true,t:-2,h:1,kind:'frag',cut,sg:pc.k,keep:true};T.halves.push(nd);rbAdd(nd,{root:g,wear:T.H.wear},true)}
  const HV=T.halves;return()=>{if(T.halves!==HV)return;/* taken away in between */try{HV.forEach((nd,i)=>{const[g,pc,cut]=parts[i],k=pc.k,n=pc.n;g.position.addScaledVector(n,k*.12*s);g.updateMatrixWorld(true);if(cut)cutRide(nd);const B=localBox(g),gy=groundAt(g.position.x,g.position.z,g.position.y+2);if(g.position.y+B.min.y<gy+.05){g.position.y=gy+.05-B.min.y;g.updateMatrixWorld(true)}
    DEBRIS.push(nd);const w=horiz?[-2.5,3,6][k+1]:0,v=horiz?[.6,4.4,7.5][k+1]:0;
    physAdd(nd,'deb',{p:g.position,q:g.quaternion,shapes:[boxShape(B,.42,1)],v:horiz?{x:f.x*v+f.z*k*1.2,y:[0,2.2,5][k+1],z:f.z*v-f.x*k*1.2}:{x:n.x*k*4+f.x*(k?1.5:3),y:k?2.6:1.5,z:n.z*k*4+f.z*(k?1.5:3)},w:horiz?{x:f.z*w,y:R()*2,z:-f.x*w}:k?{x:-f.x*k*5,y:R()*.6,z:-f.z*k*5}:{x:f.z*2.4,y:R()*.6,z:-f.x*2.4},ccd:true,gm:6,rad:2,temp:true,fr:.9,rs:.05,ld:.1,ad:.6,grp:PG_H,sync:cut?(r=>{grpSync(g)(r);g.updateMatrixWorld(true);cutRide(nd)}):grpSync(g)}).retT=7});
  // sparks all along both cuts
  const c=new V3();for(const q of[PC[0].h[0],PC[2].h[0]]){if(horiz){c.copy(at);c.y=(Math.abs(q.d)-(q.n.y<0?-1:1)*(q.n.x*at.x+q.n.z*at.z))/Math.abs(q.n.y);for(let i=0;i<7;i++){const a=i/7*6.283;fxSparks(c.x+Math.cos(a)*1.1*s,c.y,c.z+Math.sin(a)*1.1*s,Math.cos(a),.25,Math.sin(a),7,11,.5,.032)}fxSparks(c.x,c.y,c.z,f.x,.3,f.z,34,16,.8,.035)}
    else for(let i=0;i<5;i++){const y=(.7+i*.85)*s,w=(q.d-q.n.y*(at.y+y)-q.n.x*at.x-q.n.z*at.z)/(q.n.x*q.n.x+q.n.z*q.n.z);fxSparks(at.x+q.n.x*w-f.x*.6*s,at.y+y,at.z+q.n.z*w-f.z*.6*s,q.n.x*.6-f.x*.6,.35,q.n.z*.6-f.z*.6,12,12,.6,.033)}}
  hitstop=Math.max(hitstop,.06);shake=Math.max(shake,.7);try{clank(1000,0,.2);clank(1500,.04,.15);sfx.crash();sfx.slam()}catch(e){}}catch(e){}}}catch(e){}}
// dual arm-blade poses (blades run along the forearms past the fists). Built from two-sword guards: the crossed
// "X" guard, the open guard and the high/low/side guards, with fanning two-blade sweeps, twin chops and twin thrusts.
// Anatomy: elbows only bend one way, knees only forward, lunges put the bent front knee over the foot and the back leg long,
// twists come from hips+waist+chest together. No kicks: the legs only carry weight.
function swordPose(F,setT){const P=F.P,M=SMV[P.mv]||SMV.slashR,u=P.st,s=P.ms||M.s,o=-s,HIP=F.H.HIP,w=u<M.a,k=!w&&u<M.a+.16;let hy=HIP-.28;
  const arm=(q,x,out,e)=>{setT('sh'+q,x,0,q*out);setT('el'+q,e)},both=(x,out,e)=>{arm(1,x,out,e);arm(-1,x,out,e)},
    lunge=(fr,d)=>{setT('th'+fr,-.6-.45*d,0,fr*.12);setT('kn'+fr,.7+.55*d);setT('ft'+fr,-.15-.2*d);setT('th'+(-fr),.25+.4*d,0,-fr*.14);setT('kn'+(-fr),.45-.25*d);setT('ft'+(-fr),.1+.25*d)},
    squat=(d)=>{for(const q of[1,-1]){setT('th'+q,-.35-.5*d,0,q*.24);setT('kn'+q,.6+.9*d);setT('ft'+q,-.2-.3*d)}};
  if(M.air){if(!P.hitDone){// both blades cocked high behind the head, knees tucked
      both(-2.9,.18,-.35);setT('chest',-.4);setT('waist',-.15);setT('neck',.2);for(const q of[1,-1]){setT('th'+q,-1.0,0,q*.18);setT('kn'+q,1.6);setT('ft'+q,-.3)}return HIP}
    // landed: one knee down, both blades driven into the ground in front
    both(-1.05,.12,-.05);setT('chest',.85);setT('waist',.35);setT('neck',-.4);
    setT('th'+s,-1.35,0,s*.15);setT('kn'+s,2.0);setT('ft'+s,-.55);setT('th'+o,.4);setT('kn'+o,1.6);setT('ft'+o,-.2);return HIP-.95}
  // base: crossed-blade guard (X in front of the chest), low wide stance, lead foot forward
  lunge(s,.25);setT('chest',.18,s*.2);setT('waist',.06);setT('neck',-.2);both(-1.15,-.5,-1.0);
  switch(P.mv){
    case 'slashR':case 'slashL':// fanning double sweep: both blades wind to one side, then whip across together
      if(w){hy=HIP-.35;setT('chest',.12,s*.95);setT('waist',.05,s*.4);setT('hips',0,s*.25);arm(s,-1.25,1.2,-.12);arm(o,-1.3,-.75,-.4);lunge(o,.35)}
      else if(k){hy=HIP-.42;setT('chest',.25,-s*1.05);setT('waist',.1,-s*.45);setT('hips',0,-s*.35);arm(s,-1.4,-.6,-.06);arm(o,-1.25,1.15,-.1);lunge(s,.75)}
      else{setT('chest',.2,-s*.55);arm(s,-1.1,-.4,-.35);arm(o,-1.0,.8,-.3);lunge(s,.5)}break;
    case 'slashDown':// twin overhead chop with a leap
      if(u<M.a*.35){hy=HIP-.5;squat(.7);setT('chest',.45);both(.35,.25,-.35)}
      else if(w){hy=HIP-.05;setT('chest',-.35);setT('waist',-.12);setT('neck',.18);both(-2.85,.15,-.25);for(const q of[1,-1]){setT('th'+q,-.7,0,q*.12);setT('kn'+q,1.25)}}
      else if(k){hy=HIP-.55;setT('chest',.85);setT('waist',.35);setT('neck',-.35);both(-.7,.14,-.05);lunge(s,1)}
      else{setT('chest',.45);both(-.85,.25,-.25);lunge(s,.7)}break;
    case 'sweep':// spinning wheel: arms snap from the X guard out wide and level
      if(u<M.a*.5){hy=HIP-.45;squat(.5);both(-1.1,-.6,-.6);setT('chest',.4)}
      else{hy=HIP-.4;both(-.2,1.5,0);squat(.45);setT('chest',.15);setT('waist',.05)}break;
    case 'heart':// twin thrust: both blades pulled to the hips, driven straight in, the enemy lifted, then ripped out with a step back
      if(w){hy=HIP-.38;setT('chest',.12,s*.15);both(.35,.22,-1.9);lunge(s,.2);setT('th'+o,.1);setT('kn'+o,.85)}
      else if(u<M.a+.12){hy=HIP-.5;setT('chest',.4);setT('waist',.12);both(-1.5,-.06,-.02);lunge(s,1)}
      else if(P.pin||u<.74){hy=HIP-.25;setT('chest',-.22);setT('neck',.15);both(-2.1,.05,-.1);lunge(s,.55)}
      else{hy=HIP-.3;setT('chest',.15);both(-.6,.65,-.95);lunge(s,.15);setT('th'+o,.35);setT('kn'+o,.7)}break;
    case 'limb':// drop to one knee and scissor both blades low across the legs
      if(w){hy=HIP-.55;setT('chest',.45,s*.6);arm(s,.3,.6,-.4);arm(o,-.6,-.5,-.6);setT('th'+o,-.85,0,o*.1);setT('kn'+o,1.1);setT('th'+s,.35);setT('kn'+s,.6)}
      else if(k){hy=HIP-.9;setT('chest',.8,-s*.6);setT('waist',.3);arm(s,-.7,-.55,-.05);arm(o,-.4,.9,-.1);setT('th'+o,-1.25,0,o*.1);setT('kn'+o,1.6);setT('th'+s,.55);setT('kn'+s,1.4);setT('ft'+s,.3)}
      else{hy=HIP-.6;setT('chest',.55);arm(s,-.8,-.3,-.3);arm(o,-.6,.6,-.3);setT('th'+o,-1.0);setT('kn'+o,1.2);setT('th'+s,.4);setT('kn'+s,.9)}break;
    case 'cleave':// execution: both blades high overhead, one huge vertical X-cut through the body
      if(w){hy=HIP+.05;setT('chest',-.55);setT('waist',-.2);setT('neck',.2);both(-2.8,-.12,-.3);for(const q of[1,-1]){setT('th'+q,-.55,0,q*.12);setT('kn'+q,1.0)}}
      else if(k){hy=HIP-.6;setT('chest',1.0);setT('waist',.45);setT('neck',-.45);both(-.55,.35,-.05);lunge(s,1)}
      else{setT('chest',.55);both(-.75,.45,-.25);lunge(s,.75)}break}
  return hy}
function startA(F){const P=F.P;if(P.K<.9)return;return startHero(F)/* every robot fights with the same martial-arts moveset */;P.state='atkA';P.st=0;P.step=0;P.hitDone=false;P.queued=false;steerFace(F);sfx.swing()}
function startDash(F){const P=F.P,i=F.inp;if(!enUse(F,1.5))return;P.dsQ=0;P.bCd=DSH.cd;P.state='dash';P.st=0;P.hitDone=P.queued=false;P.dsA=i.mag>.25?Math.atan2(i.x,i.z):P.face;{const l=aftLead(F)||1;P.dsM=(Math.hypot(P.vel.x,P.vel.z)>6?-l:l)<0}/* from a stand the foot in front leads, out of a run the one behind comes through */P.dsF=0;
  sfx.dash();fxDust(P.pos.x,P.pos.y+.05,P.pos.z,2.4,.7);puff(P.pos.x,P.pos.y+.2,P.pos.z,7,6)}
// Gladion's dash (V468, his button next to the attack): where the stick points, or straight on. One low bound off the rear foot (clip `dash`), then he runs on. It
// also takes him out of a stroke. v: speed at the start, in his own running speeds; t: length, the clip's own; cd: until the next one; q: a press is kept that long; w, g: how far to the side an enemy is passed, how far before him he stops (sizes of both)
const DSH={v:2.4,t:.4,cd:.5,q:.3,w:1.0,g:1.7};
function dashUpd(F,dt){const P=F.P,i=F.inp,u=P.st+=dt,on=i.mag>.25,k=ss(.1,1,u/DSH.t);P.face=lerpAng(P.face,P.dsA,1-Math.exp(-30*dt));
  if(on&&u>.12)P.dsA=lerpAng(P.dsA,Math.atan2(i.x,i.z),1-Math.exp(-5*dt));let v=F.S.run*lerp(DSH.v,on?1:.35,k)*(P.wet?.5:1);const fx=Math.sin(P.dsA),fz=Math.cos(P.dsA);
  for(const T of opponentsOf(F)){const q=T.P;if(q.hp<=0||q.state==='down'||Math.abs(q.pos.y-P.pos.y)>4)continue;const R=F.H.HSC+T.H.HSC,x=q.pos.x-P.pos.x,z=q.pos.z-P.pos.z,g=x*fx+z*fz;if(g>0&&Math.abs(x*fz-z*fx)<DSH.w*R)v=Math.min(v,Math.max(0,g-DSH.g*R)*14)}/* up to an enemy, not into him */
  P.vel.set(fx*v,0,fz*v);
  if(u>.3&&!P.dsF){P.dsF=1;fxDust(P.pos.x,P.pos.y+.05,P.pos.z,2.2,.6);sfx.step(true)}
  if(u>=DSH.t){P.state='move';P.st=0;P.cyc=P.dsM?.6:.1;F.stm=P.dsM}
  if(P.ulQ>time&&whlOk(F))startWhirl(F);else if(i.a&&u>.1){P.state='move';startA(F)}else if(i.j&&P.pos.y<=(P.gy||0)+.05){P.state='move';P.vy=F.S.jump;sfx.jump()}}
// Gladion's great blow (V471): with burning blades down the street. A rush and the right one across, a rush and both back, a low leap twice round with both arms stretched right out, both down
// crossed, and a long rush behind the crossed blades that tears them open. Whoever is hit is driven on to where the next cut finds him (whShove). The body and the turning are data, 60 frames a
// second (WHD, 08i3, tools/motion-blender/ult_blade.py); all times here are its frames, run `rate` times as fast.
// C: the cuts. h frame, r reach, c how far to the sides (cosine, 1 ahead), d damage, t and q as in 18c2 DUM; way: the stretches in which he goes
// forward, x: how much farther when the enemy is off, D: how far off he wants him; cut: when a blade cuts and how much; sp: twice round; off: the fire goes out
const WHL={rate:1.1,off:150,cancel:146,end:167,q:.4,cost:4,cut:[[14,21,1],[30,37,1],[45,71,.85],[81,88,1],[109,118,1.9]],sp:[45,72],
  C:[{h:17,r:5.2,c:.05,d:34,t:'side',q:1},{h:33,r:5.2,c:.05,d:34,t:'side',q:-1},...[49,55,61,67].map((h,i)=>({h,r:5.4,c:-2,d:22,sp:i+1})),{h:84,r:5.2,c:.1,d:40,t:'dn',q:1},{h:114,d:204,end:1}],
  way:[{a:2,b:22,x:14,D:4.75},{a:24,b:38,x:4,D:4.75},{a:42,b:73,x:4,D:5.15},{a:76,b:90,x:4,D:4.75},/* the last: as far as he stands, and on through him */{a:104,b:113,x:7,thr:1},{a:113,b:133,run:1}]};
const whSide=(s,ts)=>.5*s+2.45*ts;// so far to his left is the one he cuts through: the blade goes through him, the bodies do not
const WHF=[];// cut through: he stands for a moment yet, then he falls (or falls apart)
const whAt=(f,c)=>{const q=clamp(f,0,WHD.n-1),i=Math.min(WHD.n-2,q|0),a=WHD.f[i*WHD.w+c];return a+(WHD.f[(i+1)*WHD.w+c]-a)*(q-i)};
const whlOk=F=>{const P=F.P;return F.type==='speed'&&P.ucd<=0&&P.K>.9&&P.mode==='robot'&&P.hp>0&&G.state==='fight'&&P.pos.y<=(P.gy||0)+.05&&!P.legLost&&!(P.armLost>1)&&!(P.climbW>0)&&!(P.conc>0)};
// whom he goes for: where the stick points, else the nearest
function whlFoe(F){const P=F.P,i=F.inp,s=F.H.HSC,on=i.mag>.3,a=on?Math.atan2(i.x,i.z):P.whD;let T=null,b=1e9;for(const E of opponentsOf(F)){const e=E.P;if(e.hp<=0||E.split||E.wreck||!E.H.root.visible||Math.abs(e.pos.y-P.pos.y)>3*s)continue;const x=e.pos.x-P.pos.x,z=e.pos.z-P.pos.z,d=Math.hypot(x,z)/s,c=Math.abs(angD(a,Math.atan2(x,z)));if(d>19||on&&c>1)continue;const q=d+c*2;if(q<b){b=q;T=E}}return T}
function startWhirl(F){const P=F.P,i=F.inp;if(!enUse(F,WHL.cost))return;P.ulQ=P.dsQ=0;P.act=null;P.skd=false;P.ucd=F.S.ucd;P.state='atkW';P.st=0;P.whA=0;P.hitDone=P.queued=false;P.vel.set(0,0,0);P.kb=0;P.whD=i.mag>.3?Math.atan2(i.x,i.z):P.face;P.whT=whlFoe(F);P.whY=null;dueSnap(F);if(!P.blade)bladeSfx(1);P.blade=true;sfx.dash();whSnd(1.1,.5);fxDust(P.pos.x,P.pos.y+.05,P.pos.z,2.6,.6)}
const whSnd=(v,d=.34)=>{try{bnoise(d,.5*v,420,.7);bnoise(d*.7,.32*v,1500,.8,.02);tone(95,d,'sawtooth',.05*v,48)}catch(e){}};
// he drives the one he has hit before him: l units along (x, z) within T seconds, off at once and running out. Called from his own step while he reels (18)
const whShove=(q,x,z,l,T)=>{q.whS={x,z,l,T,t:0,g:0}};
function whShoved(F,dt){const P=F.P,S=P.whS;S.t+=dt;const u=Math.min(1,S.t/S.T),g=S.l*(1-(1-u)*(1-u)),v=dt>0?(g-S.g)/dt:0;S.g=g;P.vel.x=S.x*v;P.vel.z=S.z*v;P.skd=0;if(u>=1)P.whS=null}
function whirlUpd(F,dt){const P=F.P,i=F.inp,W=WHL,s=F.H.HSC,a0=P.whA,a=P.whA=Math.min(W.end,a0+dt*60*W.rate),past=f=>a0<f&&a>=f,on=i.mag>.3;P.st+=dt;P.bladeT=3.2;P.blade=true;
  // five stretches forward. Where the other one comes to rest is where he goes, as far as that stretch may be drawn out
  let car=0;for(const w of W.way)if(past(w.a)){const o=P.whY;if(o&&o.w.b===w.a&&w.run)car=Math.max(0,o.l-o.g)||0;if(w.run){P.whY={w,g:0};continue}let T=P.whT=w.thr&&P.whT&&P.whT.P.hp>0&&!P.whT.split?P.whT/* he has lined up on him */:whlFoe(F);if(T&&w.a>20&&!on&&Math.abs(angD(P.whD,Math.atan2(T.P.pos.x-P.pos.x,T.P.pos.z-P.pos.z)))>1.7)T=P.whT=null;P.whY={w,g:0}}
  const T=P.whT&&P.whT.P.hp>0&&!P.whT.split?P.whT:null,Y=P.whY;{let d=null;if(T)d=Math.atan2(T.P.pos.x-P.pos.x,T.P.pos.z-P.pos.z);else if(on)d=Math.atan2(i.x,i.z);if(T&&a>87){const q=T.P,r=Math.hypot(q.pos.x-P.pos.x,q.pos.z-P.pos.z);d+=Math.asin(Math.min(.75,whSide(s,T.H.HSC)/Math.max(r,.1)))}if(d!==null&&a<104){const k=(a<14?16:a>87?6:4)*dt;P.whD+=clamp(angD(P.whD,d),-k,k)}}
  let m=0;if(Y&&a>Y.w.a&&a0<Y.w.b){const w=Y.w,z0=whAt(w.a,1),h=whAt(w.b,1)-z0,p0=clamp((whAt(a0,1)-z0)/h,0,1),p=clamp((whAt(a,1)-z0)/h,0,1);if(w.run)Y.l=h+(T?Math.max(0,T.H.HSC/s-1)*5:0);/* a big one falls long: farther out of his reach */else if(w.thr){if(T){const q=T.P,S=q.whS,r=S?S.l-S.g:0;Y.l=clamp(Y.g+((q.pos.x+(S?S.x*r:0)-P.pos.x)*Math.sin(P.whD)+(q.pos.z+(S?S.z*r:0)-P.pos.z)*Math.cos(P.whD))/s-3.9,.3*h,h+w.x)}}else if(T&&T.P.state!=='down'&&!(T.P.whN>time)){const q=T.P,S=q.whS,r=S?S.l-S.g:0,d=Math.hypot(q.pos.x+(S?S.x*r:0)-P.pos.x,q.pos.z+(S?S.z*r:0)-P.pos.z)/s;Y.l=clamp(Y.g+d-w.D*(.75+.25*T.H.HSC/s),.25*h,h+w.x)}
    /* once he drives him on both keep to the step of the motion */if(P.whH){P.whH=0;Y.l=Y.g+(1-p0)*h}const l=Y.l??h;
    m=p0<.999?Math.max(0,l-Y.g)*(p-p0)/(1-p0):0;Y.g+=m;m=(m+car)*s/Math.max(dt,1e-4)}
  P.vel.x=Math.sin(P.whD)*m;P.vel.z=Math.cos(P.whD)*m;P.face=P.whD+whAt(a,2);
  const X=P.pos.x,Y0=P.pos.y,Z=P.pos.z,f=new V3(Math.sin(P.whD),0,Math.cos(P.whD));
  for(const t of[14,30,46,52,58,64,81,109])if(past(t)){sfx.swing();whSnd(t>100?1.25:t>45&&t<70?.6:.85)}
  for(const t of[3,25,43,77,104])if(past(t)){if(t>3)sfx.dash();fxDust(X-f.x*.5*s,Y0+.05,Z-f.z*.5*s,t>90?3.2:2.1,.55)}/* off */
  for(const t of[18,34,73,86,118])if(past(t)){sfx.step(true);fxDust(X+f.x*.8*s,Y0+.05,Z+f.z*.8*s,2.2,.5)}/* and down */
  if(a>117&&a<134)for(const q of[1,-1])if(Math.random()<26*dt){const b=F.H.bn.ft[q].getWorldPosition(new V3());fxAdd('puff',b.x,Y0+.3*s,b.z,s*fxR(.5,.9),fxR(.6,1),{v:[f.x*m*.5+fxR(-1,1),fxR(.4,1.4),f.z*m*.5+fxR(-1,1)],drag:3,a:.24,c:fxTint(),gy:Y0});sparks2(b.x,Y0+.1,b.z,-f.x*.3,.3,-f.z*.3,2,7,.4)}/* he comes to a stop on both feet */
  let any=null;for(const C of W.C)if(past(C.h)){const k=W.C.indexOf(C),N=W.C[k+1];if(C.end)strike(X+f.x*3*s,Y0+2.2*s,Z+f.z*3*s,3.2*s,0,0,30,8);
    for(const E of opponentsOf(F)){const q=E.P,ts=E.H.HSC;if(q.hp<=0||E.split||q.inv>0||q.state==='down')continue;const ex=q.pos.x-X,ez=q.pos.z-Z,d=Math.hypot(ex,ez),y=q.pos.y-Y0;const al=ex*f.x+ez*f.z;if(y>3*s||y<-2*s||(C.end?al>7.5*s||al<-6*s||Math.abs(ex*f.z-ez*f.x)>5*s+.5*ts:d>C.r*s+.5*ts||d>1.2*s&&al/d<C.c))continue;
      const n=d>.01?new V3(ex/d,0,ez/d):f.clone(),cy=q.pos.y+2.6*ts;q.psT=0;/* nobody stands through this one */const bl=blowBlocked(F,E,cy),hx=q.pos.x-n.x*.7*ts,hz=q.pos.z-n.z*.7*ts;
      if(!damage(F,E,C.end&&bl?C.d*.5:C.d,C.end?f.clone():n,bl?C.end?'heavy':'block':C.end&&E.isPlayer?'down':'heavy',hx,cy,hz,C.end?'push':C.sp?C.sp&1?'body':'side':'side'))continue;any=C;
      // his own firmness (18d) does not hold against this
      if(!bl&&!E.isPlayer&&q.hp>0&&q.mode==='robot'&&/^(move|guard|atk[HSA])$/.test(q.state)){q.act=q.whS=null;q.kb=0;q.psT=0;q.st=0;q.react=null;q.state='hurt';q.hurtT=C.end?1.2:.45;if(C.end)q.react='side'}
      if(C.end){if(!bl){bfBurn(E,1.6);let go=null;if(q.hp<=0&&/^g/.test(E.type)){const e=HITQ.find(e=>e.T===E&&e.A===F&&!e.t);if(e)e.go=null;go=bisect(E,f,true,-1);if(go){q.thr=null;q.vel.set(0,0,0);q.vy=0}}if(go||q.hp>0)WHF.push({E,F,go,t:go?.26:.42,x:f.x,z:f.z})}dueSnd('cut',240)}else if(!C.sp)dueSnd('cut',330);else sfx.hit();
      // on with him, to where the next one finds him: those off to the side drift in before him
      if(C.end&&q.hp>0&&q.state==='down')whShove(q,f.x,f.z,5*s,.5);else if(C.end&&!bl&&q.hp>0&&q.state==='hurt'){q.kb=0;q.skd=0;q.vel.set(0,0,0);q.hurtT=q.st+1.2;whShove(q,f.x,f.z,.35*s,.2)}else if(!C.end&&q.hp>0&&q.mode==='robot'&&q.state==='hurt'){if(!C.sp&&!bl)ansHit(F,E,C.t,C.q);q.kb=0;q.skd=0;q.vel.set(0,0,0);q.hurtT=Math.max(q.hurtT||0,q.st+(N.end?.75:.5));const D=(N.end?11.6:N.sp?4.95:4.75)*(.75*s+.25*ts),l=Math.max(0,(whAt(N.end?104:N.h,1)-whAt(C.h,1))*s+clamp(D-d,-1.5*s,(N.end?6:1.5)*s)),o=ex*f.z-ez*f.x,w=clamp(-o,-.35*l,.35*l)*(C.sp?.35:.7),x=f.x*l+f.z*w,z=f.z*l-f.x*w,L=Math.hypot(x,z)||1;P.whH=1;whShove(q,x/L,z/L,L,(N.h-C.h)/60/W.rate*(C.sp||N.end?1:.9));q.whN=time+(N.h-C.h)/60/W.rate+.2;q.vel.set(x/L*18,0,z/L*18)}bfCut(hx,cy,hz,ts,C.end)}}
  if(any){hitstop=any.sp?Math.min(hitstop,.02):any.end?Math.max(hitstop,.2):Math.min(hitstop,.06);shake=Math.max(shake,any.end?.8:any.sp?.25:.4)}
  if(past(114)){bladeSfx(2);try{bnoise(.5,.5,300,.6);tone(70,.5,'sawtooth',.12,32)}catch(e){}if(any)sfx.slam()}
  if(past(W.off))whSnd(.5,.5);
  if(a>=W.end||a>W.cancel&&(on||i.a||i.j||P.dsQ>time)){P.face=P.whD;P.vel.set(0,0,0);F.hxV=F.hyV=F.hzV=0;P.state='move';P.st=0;P.step=0;P.whT=P.whY=null}}
// those he went through: a moment later it takes them off their feet, or the halves slide apart
function whFall(dt){for(let i=WHF.length-1;i>=0;i--){const W=WHF[i],q=W.E.P,s=W.E.H.HSC;W.t-=dt;if(W.t>0){if(!W.go&&q.state==='hurt')q.vel.multiplyScalar(.9);continue}WHF.splice(i,1);if(W.go){W.go();try{clank(300,0,.2);sfx.slam()}catch(e){}continue}
    if(q.hp<=0||q.state!=='hurt'||q.mode!=='robot'||G.state!=='fight')continue;q.whS=null;q.act=null;q.kb=q.skd=0;q.state='down';q.st=0;q.vy=5;q.react='push';q.faceTo=Math.atan2(-W.x,-W.z);{const k=Math.max(0,s-W.F.H.HSC)*13;q.vel.set(-W.x*k,0,-W.z*k)}/* his feet go out from under him */fxSparks(q.pos.x,q.pos.y+2.6*s,q.pos.z,W.x,.35,W.z,30,15,.7,.034);fxDust(q.pos.x,q.pos.y+.05,q.pos.z,2.2,.5);shake=Math.max(shake,.3);try{sfx.slam()}catch(e){}}}
// the joints as they were made, no spring between (as duePose, 18c2)
function whlPose(F,dt){const H=F.H,R=WHD.f,t=clamp(F.P.whA,0,WHD.n-1),i=Math.min(WHD.n-2,t|0),u=t-i,a=i*WHD.w,b=a+WHD.w,O=dueJ(H),w=ss(0,.075,F.duT),L=j=>R[a+j]+(R[b+j]-R[a+j])*u,h=F.duH;F.duT+=dt;F.hxC=lerp(h[0],L(3),w);F.hyCur=lerp(h[1],H.HIP+L(4),w);F.hzC=lerp(h[2],L(5),w);
  for(let j=0;j<15;j++){const o=H.AN.get(O[j]),k=6+j*3;if(!o)continue;_duQ.setFromEuler(_duE.set(R[a+k],R[a+k+1],R[a+k+2],'XYZ')).slerp(_duR.setFromEuler(_duE.set(R[b+k],R[b+k+1],R[b+k+2],'XYZ')),u);if(w<1)_duQ.copy(_duR.copy(F.duS[j]).slerp(_duQ,w));_duE.setFromQuaternion(_duQ,'XYZ');o.x=_duE.x;o.y=_duE.y;o.z=_duE.z;o.vx=o.vy=o.vz=0}}
// every physics step: the swords are out as long as he is a whole robot in a fight or on his way through the city
function swordTick(F){const P=F.P;P.gun=P.can=false;if(!P.blade&&G.state==='fight'&&P.mode==='robot'&&P.K>.9&&P.hp>0&&!(P.conc>0)){P.blade=true;bladeSfx(1)}}
// enemy inside fist range (cannon mode drops back to fists for close hits)
function nearPunch(F){const O=opp(F);if(!O||O.P.hp<=0||G.state!=='fight')return false;return Math.hypot(O.P.pos.x-F.P.pos.x,O.P.pos.z-F.P.pos.z)<3.9*F.H.HSC+1}
function startUlt(F){const P=F.P;P.state='ult';P.st=0;P.ucd=F.S.ucd;P.fcd=0;P.shots=0;P.more=false;P.vel.set(0,0,0);sfx.ult();shake=Math.max(shake,.25);}
function toggleTf(F){const P=F.P,held=F.inp.carCtl?F.inp.gas>0:F.inp.mag>.3;if(CHUGO_CAR_ONLY&&F.type==='speed'&&P.mode==='car')return;/* Chugo stays a car for now */if(P.mode==='robot'&&(P.legLost||P.armLost))return;
  if(P.mode==='robot'){P.mode='car';P.can=false;P.blade=false;P.gun=false;P.carSpd=Math.max(Math.hypot(P.vel.x,P.vel.z),0);P.state='move'}
  else{P.mode='robot';const f=fwd(F),v=Math.max(0,P.carSpd)*.85;P.vel.set(f.x*v,0,f.z*v);P.tfMo=v>4?1.4:0;P.state='move'}/* keep the car's momentum: the robot skids out of the transformation instead of stopping dead */
  TFCX.start(F,held);
  if(F.isPlayer){$('bB').classList.remove('on2');document.body.classList.toggle('car',P.mode==='car');$('modeT').textContent=P.mode==='car'?(F.kit==='mixer'?'레미콘':'자동차'):'로봇';$('bA').textContent=P.mode==='car'?'부스트':'공격1'}
  sfx.tf();shake=Math.max(shake,.12)}

