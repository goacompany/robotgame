// ---------- the great blow of a Force, and the dodge that answers it (V475) ----------
// Every Force has the same six (tools/motion-blender/big.py) and takes the one that fits where the other one stands (bigPick): far off the leap, beside or behind him the back of the
// fist, close and in the middle of a stroke the one from the ground up or the kick, before him the two fists from above, on the move the wide swing. It is seen coming: he coils and
// holds (w). Once under way light and heavy blows do not stop him, what floors him does. It lands: whoever it meets goes two steps back with it (push, so the fists that go on find nobody), the player too, out of his own stroke. It misses: he hangs
// over it until r. The other one is followed up to tk before the blow, not further, so a dodge at the last moment is enough.
const BIG={tk:.13,gap:2.6,wait:[0,1,1],far:[6.2,10.5],side:.8,free:.3,reel:.62,row:3};
const isBig=P=>P.state==='atkH'&&!!HMV[P.mv]&&!!HMV[P.mv].big;
{const M=(n,o)=>{const c=MCLIP.base[n],A=c.act;HMV[n]={w:.025,d:c.dur,a:A.a,b:A.b,s:1,lunge:0,kind:'heavy',react:'body',pow:20,dmg:210,big:1,hold:1,...o}};
 M('kR',{reach:2.5,hy:3.0,r:2.0,arm:1,react:'side',ans:'push'});M('kS',{reach:3.15,hy:2.6,r:2.2,arm:1,dmg:240,ans:'push'});M('kU',{reach:2.2,hy:3.0,r:1.9,arm:1,ans:'push'});
 M('kC',{reach:2.5,hy:2.9,r:2.0,arm:1,dmg:225,ans:'push'});M('kB',{reach:3.1,hy:3.2,r:2.1,arm:1,react:'side',ans:'push'});M('kK',{reach:2.5,hy:2.9,r:1.9,ans:'push',dmg:190});
 Object.assign(ACT,{kR:{gap:4.9,max:3.8},kS:{gap:5.5,max:3.4},kU:{gap:4.4,max:3.6},kC:{gap:4.7,max:8.2},kB:{gap:5.4,max:3.2},kK:{gap:4.5,max:3.2}})}
let bigT=0;// when the next one may come, of all of them together
const bigAble=F=>/^g/.test(F.type)&&F.isAI&&!F.isPlayer&&F.P.mode==='robot'&&F.P.K>.95&&F.P.state==='move'&&!F.P.wasAir&&!F.P.legLost&&!(F.P.armLost>1)&&!(F.P.conc>0)&&!(F.P.climbW>0)&&!!F.H.bn.ft[1]&&!!mclip(F,'kR');
function bigPick(F,O,d,ux,uz,see){const P=F.P,Q=O.P,s=F.H.HSC,q=d/s,a=Math.abs(angD(P.face,Math.atan2(ux,uz)));if(P.armLost)return q<5.4&&a<.6?'kK':null;
  if(a>BIG.side)return q<5.6?'kB':null;if(q>BIG.far[0])return q<BIG.far[1]&&!see&&a<.5?'kC':null;
  const atk=/^atk/.test(Q.state),run=Math.hypot(Q.vel.x,Q.vel.z)>O.S.walk*.8,L=atk?['kU','kK','kS']:run?['kR','kC','kK']:['kS','kR','kU'],l=L.filter(n=>n!==F.ai.kL&&!(n==='kC'&&q<5));return l[Math.random()<.6?0:l.length-1]}
function bigStart(F,n){const P=F.P,a=F.ai,O=opp(F);a.kL=n;a.kN=0;a.kW=BIG.wait[Math.random()*3|0];bigT=time+HMV[n].d+BIG.gap*(.8+Math.random()*.6);P.state='atkH';P.chain=[n];P.step=0;P.mv=n;P.st=0;P.hitDone=P.queued=P.hvHit=false;P.grab=P.rm=null;P.hvQ=P.pwK=0;P.pwH=P.can=false;
  if(n==='kB')P.kbQ=angD(P.face,Math.atan2(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z))>=0?1:-1;atkSide(F);SQT.e=F;
  // heard as well: the drives wind up, the soles grind
  try{tone(70,HMV[n].a*.8,'sawtooth',.11,190);tone(140,HMV[n].a*.8,'triangle',.07,420);bnoise(.3,.3,500,1)}catch(e){}fxDust(P.pos.x,(P.gy||P.pos.y)+.05,P.pos.z,2.2,.6)}
// asked by his mind (17a) when he is about to strike (now), and while he is free (from afar, or when the other one has slipped past him)
function bigTry(F,O,d,ux,uz,see,now,dt){const a=F.ai,Q=O.P;if(time<bigT||!bigAble(F)||Q.mode!=='robot'||Q.hp<=0||/^(down|getup|held|dodge)$/.test(Q.state)||Q.state==='atkW'||Math.abs(Q.pos.y-F.P.pos.y)>1.5)return false;
  const due=(a.kN||0)>=(a.kW??1);if(now&&!due){a.kN=(a.kN||0)+1;return false}const n=bigPick(F,O,d,ux,uz,see);if(!n)return false;
  if(!now&&!(n==='kB'||n==='kC')||!now&&Math.random()>dt*(n==='kB'?10:due?6:2))return false;bigStart(F,n);return true}
// caught in a row of blows: after the third (row) he does not wait for its end, he strikes back with one of these out of the hit, whatever still comes
function bigOut(F,O,d,ux,uz){const P=F.P,s=F.H.HSC;if(P.state!=='hurt'||!(P.anN>=BIG.row)||P.st<.14||time<bigT||F.isPlayer||!/^g/.test(F.type)||!ansWhole(F)||P.conc>0||P.emb||P.rid||P.thr||P.kb&&P.skd||d>6*s||SQT.e&&SQT.e!==F&&isBig(SQT.e.P)||O.P.mode!=='robot'||O.P.state==='atkW')return false;
  P.state='move';P.can=false;P.act=P.whS=null;P.kb=P.skd=0;const n=Math.abs(angD(P.face,Math.atan2(ux,uz)))>BIG.side?'kB':['kU','kK','kS'].filter(k=>k!==F.ai.kL)[Math.random()*2|0];if(!mclip(F,n)||P.armLost&&n!=='kK')return false;P.anN=0;bigStart(F,n);return true}
// how he turns while it lasts, and until when he goes after the other one (15e)
const bigTurn=(M,u,mv)=>u>M.a-BIG.tk?0:mv==='kB'?u<.40?0:13:7;
// it has landed (15)
function bigLand(F,T,M){const P=T.P,f=fwd(F),s=F.H.HSC;if(P.state==='hurt'){P.hurtT=Math.max(P.hurtT,BIG.reel);if(P.act&&P.act.free)P.act.free=BIG.free}hitstop=Math.max(hitstop,.13);shake=Math.max(shake,.6);
  const x=P.pos.x-f.x*.7*s,z=P.pos.z-f.z*.7*s;sparks2(x,P.pos.y+M.hy*s,z,f.x,.3,f.z,26,13,.9);fxDust(P.pos.x,(P.gy||P.pos.y)+.05,P.pos.z,3.4,.8);try{clank(120,0,.24);clank(190,.03,.16);sfx.slam()}catch(e){}}

// ---- the dodge ----
// The jump button. Where the stick points, without it away from the enemy; he keeps his eyes on him. Nothing touches him for inv. It takes him out of his own stroke at any moment.
// Slipped past a blow: the next stroke within win seconds is the strong one. At a wall with no enemy about the button still takes him up it.
const DDG={clr:1.0,sg:.95,s0:4.4,d:3.7,hv:2.9,t:.46,inv:.34,cd:.3,q:.25,win:1.1,see:14,w:[[0,0],[.05,.03],[.10,.17],[.16,.42],[.22,.66],[.28,.84],[.34,.95],[.40,.995],[.46,1]]};
const ddgW=t=>{const W=DDG.w;for(let i=1;i<W.length;i++)if(t<=W[i][0])return W[i-1][1]+(W[i][1]-W[i-1][1])*(t-W[i-1][0])/(W[i][0]-W[i-1][0]);return 1};
function ddgFoe(F){let b=null,m=DDG.see*F.H.HSC;if(G.free)return null;for(const E of opponentsOf(F)){const d=E.P.pos.distanceTo(F.P.pos);if(E.P.hp>0&&E.H.root.visible&&d<m){m=d;b=E}}return b}
// every frame before he does anything else (18)
function ddgAsk(F){const P=F.P,i=F.inp;if(!F.isPlayer||CB.mov||P.mode!=='robot')return;
  if(i.j&&!P.wasAir&&!(P.climbW>0)){if(time-(P.blkT||-9)<.2&&i.mag>.3&&!ddgFoe(F))return;/* up the wall */P.ddQ=time+DDG.q;i.j=0}
  if(!(P.ddQ>time)||G.state!=='fight'||P.hp<=0||P.K<.95||P.wasAir||P.legLost||P.held||P.thr||P.emb||P.rid||P.conc>0||P.climbW>0||time<(P.ddT||0))return;
  const S=P.state;if(!(S==='move'||S==='atkH'||S==='atkS'||S==='atkA'||S==='guard'||S==='dash'||S==='atkG'&&dueSolo(P)||S==='hurt'&&P.st>(P.act&&P.act.free||.12)))return;ddgStart(F)}
function ddgStart(F){const P=F.P,i=F.inp,E=ddgFoe(F),on=i.mag>.25;let a=on?Math.atan2(i.x,i.z):P.face;if(P.due)dueOff(F,'move');P.act=null;P.ddQ=0;P.ddT=time+DDG.t+DDG.cd;
  const to=E?Math.atan2(E.P.pos.x-P.pos.x,E.P.pos.z-P.pos.z):a;if(!on&&E)a=to+PI;
  if(E&&E.P.pos.distanceTo(P.pos)<8*F.H.HSC){const q=angD(to,a);if(Math.abs(q)<1)a=to+(q<0?-1:1)}/* past him, not into him */
  const q=angD(to,a),n=Math.abs(q)<.7?'evF':Math.abs(q)>2.3?'evB':'evS';P.state='dodge';P.st=0;P.step=0;P.queued=P.hitDone=false;P.grab=null;P.can=P.guard=false;P.dgN=n;P.dgM=n==='evS'?q<0:aftLead(F)<0;P.dgA=a;P.dgF=to;P.dgW=0;P.dgT=time;P.inv=Math.max(P.inv,DDG.inv);P.vel.set(0,0,0);
  if(F.isPlayer&&F.type!=='speed')$('bB').classList.remove('on2');sfx.swing();try{bnoise(.16,.28,1100,1)}catch(e){}fxDust(P.pos.x,(P.gy||P.pos.y)+.05,P.pos.z,2.4,.7)}
function ddgUpd(F,dt){const P=F.P,i=F.inp,u0=P.st,u=P.st=u0+dt,g=(ddgW(u)-ddgW(u0))*(F.H.MIX?DDG.hv:DDG.d)*aftU(F),v=dt>0?g/dt:0;P.face=lerpAng(P.face,P.dgF,1-Math.exp(-22*dt));P.vel.set(Math.sin(P.dgA)*v,0,Math.cos(P.dgA)*v);
  if(u0<.26&&u>=.26){fxDust(P.pos.x,(P.gy||P.pos.y)+.05,P.pos.z,2.0,.55);sfx.step(true)}if(i.a)P.queued=true;
  if(u>(P.dgW?.27:.33)&&P.queued){P.state='move';P.vel.set(0,0,0);P.queued=false;startA(F)}else if(u>=DDG.t||u>.38&&i.mag>.25)P.state='move'}
// a blow went past him: metal scrapes, and he has an opening
function ddgPast(A,T){const P=T.P,s=T.H.HSC;if(!T.isPlayer||!(time-(P.dgT||-9)<.6)||P.dgW||A.isPlayer)return;P.dgW=1;P.evW=time+DDG.win;P.evE=A;P.ddT=0;if(A.ai){A.ai.cd=Math.max(A.ai.cd||0,.8);A.P.anG=time}
  hitstop=Math.max(hitstop,.05);const x=(P.pos.x*2+A.P.pos.x)/3,z=(P.pos.z*2+A.P.pos.z)/3;sparks2(x,P.pos.y+3*s,z,Math.sin(P.dgA),.25,Math.cos(P.dgA),9,10,.6);try{clank(700,0,.1);bnoise(.22,.22,2600,2)}catch(e){}}
// the blow of F is over its mark and has met nobody: was it the dodge?
function ddgMiss(F){if(F.isPlayer)return;for(const T of opponentsOf(F))if(T.P.pos.distanceTo(F.P.pos)<8.5*F.H.HSC)ddgPast(F,T)}
// the strong stroke, once
const ddgStrong=P=>P.evW>time&&P.evE&&P.evE.P.hp>0;
