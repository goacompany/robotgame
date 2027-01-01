// ---------- what a robot does about a blow: hit, guard, strike back (V467) ----------
// Nothing in here is made for a pair of robots. A blow carries a tag, how it comes (ANS) and from which side of the one who strikes (q 1 / -1); whoever is hit plays the
// clip of his own body for that tag (tools/motion-blender/answers.py), turned over for the other side. So a new robot needs its own blows with their tags, and
// answers with the set of its body type or brings one of its own; the others need nothing new to fight it.
const ANS={side:'rS',dn:'vB1',up:'vB2',push:'rP',low:'rL'};
// gap: so much further off a blow ends on a guard; lead: the guard is up that long before the blow; tch: so near the blade is on the guard; n: how likely he guards, by the
// blows he has just taken; by: times this, by the number of enemies; rest: seconds between two guards; back: how often he strikes back out of it, go: when
const ANG={gap:.1,lead:.2,tch:.62,n:[.35,.35,.5,.7],by:[1,1,.75,.6],rest:[3,3,4.5,6],back:.8,go:.42,mix:1.25};
// the strikes back. ans: the tag they carry
{const c=(k,n)=>MCLIP[k][n].act,M=(k,n,o)=>({w:.025,d:MCLIP[k][n].dur,a:c(k,n).a,b:c(k,n).b,s:1,lunge:0,kind:'heavy',...o});
 Object.assign(HMV,{cA:M('base','cA',{reach:2.3,hy:3.2,r:2.0,pow:8,dmg:64,react:'side',arm:1,ans:'side'}),cB:M('base','cB',{reach:2.4,hy:2.9,r:2.0,pow:10,dmg:64,react:'body',ans:'push'}),
  cM:M('mixer','cM',{reach:2.2,hy:2.6,r:2.4,pow:30,dmg:78,react:'body',arm:1,fore:1,wide:1,ans:'push'})});
 Object.assign(ACT,{cA:{gap:4.0,max:5.6},cB:{gap:4.5,max:4.6},cM:{gap:3.45,max:3.4}})}
const ansWhole=T=>{const P=T.P;return P.mode==='robot'&&P.K>.95&&P.hp>0&&!P.legLost&&!P.wasAir&&!T.wreck&&!!T.H.bn.ft[1]};
function ansPlay(T,n,to,q,t){const P=T.P,c=mclip(T,n);if(!c||!c.act)return null;const X=P.act={c,A:c.act,v:1,n,D:0,R:0,U:aftU(T),go:0,to,id:(T.actId=(T.actId|0)+1)};
  P.state='hurt';P.st=0;P.hurtT=t||c.act.r+ACR*.6;P.ms=q;P.skd=0;P.kb=0;P.emb=P.rid=null;P.vel.set(0,0,0);return X}
// hit (after damage(), which has made him reel already): the clip for this blow from this side, from wherever his body is
function ansHit(A,T,tag,q){const P=T.P,n=ANS[tag];if(!n||P.state!=='hurt'||!ansWhole(T)||P.conc>0)return false;const to=Math.atan2(A.P.pos.x-P.pos.x,A.P.pos.z-P.pos.z);
  if(Math.abs(angD(P.face,to))>1.3)return false;const X=ansPlay(T,n,to,-q);if(!X)return false;if(T.isPlayer){X.free=.2;P.hurtT=Math.min(P.hurtT,.5)}P.anN=time-(P.anT||-9)<3?(P.anN||0)+1:1;P.anT=time;return true}
// does he see this one coming and get his guard up? Asked when the blow begins, there must be time for it
function ansSee(F,T,M){if(!T||T.isPlayer||!T.isAI||G.state!=='fight'||!ansWhole(T))return false;const P=T.P;if(!/^(side|dn|up)$/.test(M.t)||M.w*M.w>1||(M.h-M.a)/60/DUE.rate<ANG.lead+.005||P.armLost||P.conc>0||P.psT>time||P.inv>0||P.state!=='move'&&P.state!=='hurt')return false;
  const n=time-(P.anT||-9)<2?P.anN|0:0,b=BAL.n;if(time-(P.anG||-99)<ANG.rest[b]||Math.abs(angD(P.face,Math.atan2(F.P.pos.x-P.pos.x,F.P.pos.z-P.pos.z)))>1.1)return false;
  if(Math.random()>ANG.n[Math.min(3,n)]*ANG.by[b]*(T.H.MIX?ANG.mix:1))return false;P.anG=time;P.dfE=time+1;/* Slabshot's shields come forward */return true}
function ansGuard(F,T,M){const P=T.P;if(!ansWhole(T)||P.state!=='move'&&P.state!=='hurt'||P.held)return;const X=ansPlay(T,M.t==='up'&&T.H.MIX?'bU':'bS',Math.atan2(F.P.pos.x-P.pos.x,F.P.pos.z-P.pos.z),-M.q);if(X){X.blk=1;X.by=F}}
const ansBlocks=(F,T)=>{const X=T.P.state==='hurt'&&T.P.act;return!!(X&&X.blk&&T.P.st<.55&&Math.abs(angD(T.P.face,Math.atan2(F.P.pos.x-T.P.pos.x,F.P.pos.z-T.P.pos.z)))<1.2)};
// has one of the blades come to what he holds before him, on its way since the last frame? {k: how far along that way, p: where}
function ansTouch(F,T){const g=F.edg,s=F.H.HSC;if(!g||!g.o||!g.n)return null;const R=T.H.MIX?shieldParts(T)||[T.H.root]:[T.H.bn.el[1],T.H.bn.el[-1]];for(let i=1;i<=4;i++)for(const q of[1,-1]){const e=g.n['blade'+q],o=g.o['blade'+q];if(!e||!o)continue;
  const r=bodyNear(T,_twA.lerpVectors(o.a,e.a,i/4),_twB.lerpVectors(o.b,e.b,i/4),ANG.tch*s,R);if(r.p)return{k:i/4,p:r.p}}return null}
// every frame of the stroke from the moment the guard is up. True: the blade has met it and stays there (the blow has weight), then comes back
function ansMeet(F,X,dt){const T=X.T,c=X.cl;if(c){c.t+=dt;if(c.t>.035){ansClash(F,T,X.M);return true}return true}
  if(!ansBlocks(F,T)||T.P.st<.12||X.ta<X.M.h-6||X.ta>X.M.h+14)return false;const r=ansTouch(F,T);if(!r)return false;X.cl={t:0};X.ta=X.te=Math.max(X.M.a,X.ta-(1-r.k)*(X.ta-(X.tp??X.ta)));const p=r.p,a=T.P.act,f=X.dir;a.met=1;T.P.st=.16;
  damage(F,T,X.M.d,{x:Math.sin(f),y:0,z:Math.cos(f)},'block',p.x,p.y,p.z);sparks2(p.x,p.y,p.z,-Math.sin(f),.5,-Math.cos(f),22,11,.8);burst(p.x,p.y,p.z,12,9,1);try{clank(330,0,.2);clank(210,.03,.16);sfx.slam()}catch(e){}hitstop=Math.max(hitstop,.1);shake=Math.max(shake,.3);return true}
// the blade comes back at the one who swung it, he is open for a moment (jump, guard or the change of shape take him out of it)
function ansClash(F,T,M){const P=F.P,to=Math.atan2(T.P.pos.x-P.pos.x,T.P.pos.z-P.pos.z);dueOff(F,'hurt');P.face=to;const Y=ansPlay(F,'vBk',to,Math.sign(M.w)||1);if(Y){Y.free=.18;P.hurtT=.68}else P.state='move';P.duT=-9;fxDust(T.P.pos.x,(T.P.gy||T.P.pos.y)+.05,T.P.pos.z,2.4*T.H.HSC/F.H.HSC,.6)}
// every frame while he holds his guard: then the strike back
function ansHold(T,X){const P=T.P,D=X.by.P.due;/* he waits for it */if(!X.met&&P.st>.16&&D&&D.T===T&&!D.cl&&D.ta<D.M.h+14)P.st=.16;if(!X.blk||!X.met||P.st<ANG.go||X.done)return;X.done=1;const F=X.by,d=Math.hypot(F.P.pos.x-P.pos.x,F.P.pos.z-P.pos.z)/T.H.HSC;if(F.P.hp<=0||F.P.mode!=='robot'||d>9||Math.random()>ANG.back)return;
  const ch=T.H.MIX?'cM':Math.random()<(d>5?.6:.35)?'cB':'cA';P.act=null;P.state='atkH';P.chain=[ch];P.step=0;P.mv=ch;P.st=0;P.hitDone=P.queued=P.hvHit=false;P.grab=P.rm=null;P.hvQ=P.pwK=0;P.pwH=false;P.face=X.to;if(T.H.MIX)P.dfE=time+.75;
  atkSide(T);aimBlow(T);heroWhoosh(ch);if(T.ai){aiPlan(T.ai,'in',1);SQT.e=T}}
// the one the player steers may leave it early
const ansFree=F=>{const P=F.P,X=P.act,i=F.inp;return!!(X&&X.free&&F.isPlayer&&P.st>X.free&&(i.b&&(F.type!=='speed'||P.ucd<=0)||i.j||i.s||P.tfQ>time||i.a&&P.st>.36))};
