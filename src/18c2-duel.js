// ---------- Gladion's sword: free strokes, one body only (08i2, tools/motion-blender/zzz-film) ----------
// The strokes are his part of the film made in Blender. Every press of the attack button is the next one (DUM), with or without an enemy; nobody is held. He goes the way the
// stick points, or at the nearest Force ahead, and closes the gap while he winds up; whoever stands where the blade goes at the frame of the hit is struck (damage, 11).
// A press while a stroke runs counts for the next one; after the hit the jump, the change of shape and (a little later) the stick take him out of it.
// Only the end is for two: a Force that is weak enough (balExec) is cut through the waist, he is in the piece from then on (X.k 'last').
// State 'atkG' with P.due on Gladion, 'held' with the same P.due on the Force that is cut. Times are frames of the data: X.ta his, X.te the Force's. X.o: where the
// scene stands, X.f0: which way it runs, X.cE / X.cA: how far each stood from his mark when he came in
// DUM: a first frame, h hit, v the frame that tells which way the other one is (else h), D how far off he is then (else as in the film), f that way given outright (the dash runs past him in the film), n from here the next one may come, e he lets go; foe only with an enemy in front (nobody treads on the bare road), d damage, k kind and r reaction of the one who is hit, w what strikes (1 / -1 blade, 2 / -2 foot)
const DUM=[
  {t:'dn',q:1,a:36,h:57,D:5,n:69,e:80,d:60,k:'heavy',r:'side',w:1},{t:'side',q:1,a:69,h:94,n:100,e:106,d:60,k:'heavy',r:'side',w:-1},{t:'side',q:1,a:100,h:107,D:4.9,n:124,e:140,d:70,k:'heavy',r:'body',w:2},
  {t:'up',q:1,a:180,h:192,n:204,e:212,d:60,k:'heavy',r:'side',w:1},{t:'side',q:-1,a:204,h:219,n:228,e:234,d:60,k:'heavy',r:'side',w:1},{t:'push',q:1,a:228,h:240,D:4.9,n:258,e:276,d:80,k:'heavy',r:'body',w:-2},
  {t:'low',q:1,a:604,h:620,D:5.5,n:632,e:640,d:60,k:'heavy',r:'side',w:2},{t:'dn',q:1,a:632,h:655,D:5,foe:1,n:672,e:690,d:95,k:'heavy',r:'body',w:2},
  {t:'up',q:1,gb:-.2,a:484,h:504,v:486,D:4.8,n:518,e:534,d:90,k:'heavy',r:'body',w:1},{t:'side',q:1,a:766,h:782,up:.6,D:4.5,f:0,n:806,e:830,d:115,k:'down',r:'push',w:1},
  // not in the row: the run-up slash, when the next stroke would not reach him
  {t:'dn',q:1,a:24,h:57,D:5,n:69,e:80,d:60,k:'heavy',r:'side',w:1,pull:13}],DUN=10;
// t, q: how the blow comes and from which side of him, all the one who is hit needs to know (18c3)
// go / push: how far every stroke takes him forward, in the open and with a Force before him (who is driven back); units of his size
const DUE={far:17,pull:5,rate:1.2,fin:7,go:4,push:1.6};
const _duQ=new Q4(),_duR=new Q4(),_duE=new THREE.Euler(),_duM=new THREE.Matrix4(),_duN=new THREE.Matrix4(),_duI=new THREE.Matrix4(),_duA=new V3(),_duB=new V3(),_duC=new V3(),_duU=new Q4();
// two corrections to his own pose: he does not nod so deep that the chin goes into the neck blades, and where the right shoulder turned into the back armour it goes the short way past
{const A=DUEL.A,W=DUEL.w,q=new Q4(),a=new Q4(),b=new Q4(),e=new THREE.Euler(),R=(o,i)=>o.setFromEuler(e.set(A[i],A[i+1],A[i+2],'XYZ'));
  for(let f=0;f<DUEL.n;f++)for(const[c,m]of[[15,.06],[18,.1]]){const i=f*W+c;if(A[i]>m)A[i]=m+(A[i]-m)*.1}
  for(let f=0;f<DUEL.n;f++)for(const c of[24,39]){const i=f*W+c;if(A[i]<-1.56)A[i]=-1.56+(A[i]+1.56)*.1}/* the elbows fold no further than the forearm armour lets them */
  for(const[f,g]of[[211,222],[614,636]]){R(a,f*W+21);R(b,g*W+21);for(let k=f+1;k<g;k++){const u=(k-f)/(g-f);e.setFromQuaternion(q.copy(a).slerp(b,u*u*(3-2*u)),'XYZ');const i=k*W+21;A[i]=e.x;A[i+1]=e.y;A[i+2]=e.z}}}
// a point of the scene in the world: x to Gladion's right, z ahead of him (units of his size)
function dueW(X,x,y,z,o){const c=Math.cos(X.f0),n=Math.sin(X.f0),s=X.s;return(o||new V3()).set(X.o.x+(x*c+z*n)*s,X.o.y+y*s,X.o.z+(z*c-x*n)*s)}
const dueAt=(R,t,j)=>{const q=clamp(t,0,DUEL.n-1),i=Math.min(DUEL.n-2,q|0),a=R[i*DUEL.w+j];return a+(R[(i+1)*DUEL.w+j]-a)*(q-i)};
// back from the world to the scene
const dueL=(X,p)=>{const c=Math.cos(X.f0),n=Math.sin(X.f0),x=(p.x-X.o.x)/X.s,z=(p.z-X.o.z)/X.s;return[x*c-z*n,x*n+z*c]};
const dueOn=X=>X.A.P.due===X,dueSolo=P=>!!P.due&&P.due.k==='solo';
function dueFree(X,x,z,r){const p=dueW(X,x,0,z,_duA);if(Math.abs(groundAt(p.x,p.z,X.o.y+1)-X.o.y)>.3)return false;return hldFree(p.x,p.z,X.o.y,r*X.s,X.s)}
const dueAble=F=>{const P=F.P;return F.type==='speed'&&P.hp>0&&P.mode==='robot'&&!P.wasAir&&P.K>=.9&&!(P.armLost>1)&&!P.legLost&&!P.emb&&!P.rid&&!P.held&&!P.thr&&!(P.conc>0)&&!(P.climbW>0)};
const dueFoeOk=(E,y)=>{const e=E.P;return/^g/.test(E.type)&&e.hp>0&&e.mode==='robot'&&e.K>=.95&&!/^(down|getup|held|stun|dash)$/.test(e.state)&&!e.thr&&!e.held&&!e.due&&!e.emb&&!e.rid&&!e.armLost&&!e.legLost&&!(e.climbW>0)&&!e.wasAir&&!(e.conc>0)&&E.H.root.visible&&!E.wreck&&!E.split&&Math.abs(e.pos.y-y)<=.3};
// the scene A, T in it: k: piece, a, e: frames the two begin at. It is laid so that Gladion's mark at a is where he stands and the Force is in the right direction from it
function dueNew(k,A,T,a,e){const P=A.P,t=T.P,s=A.H.HSC,X={k,A,T,s,f0:0,o:new V3(0,P.gy??P.pos.y,0),ta:a,te:e,cA:[0,0],cE:[0,0],a0:a,e0:e,wA:a+1,wE:e+1,ev:new Set(),fatal:false,j:0};
  const ax=dueAt(DUEL.A,a,0),az=dueAt(DUEL.A,a,1),ex=dueAt(DUEL.E,e,0),ez=dueAt(DUEL.E,e,1);X.f0=Math.atan2(t.pos.x-P.pos.x,t.pos.z-P.pos.z)-Math.atan2(ex-ax,ez-az);dueLay(X,a,P.pos);const l=dueL(X,t.pos);X.cE=[l[0]-ex,l[1]-ez];return X}
function dueLay(X,a,p){const q=dueW(X,dueAt(DUEL.A,a,0),0,dueAt(DUEL.A,a,1),_duA);X.o.x+=p.x-q.x;X.o.z+=p.z-q.z}
const dueWay=(X,a,b)=>{for(let f=a;f<=b;f+=12)for(const R of[DUEL.A,DUEL.E])if(!dueFree(X,dueAt(R,f,0),dueAt(R,f,1),1.1))return false;return true};
function dueTake(X){const t=X.T.P;t.state='held';t.held=null;t.hold=null;t.due=X;t.psT=0;t.st=0;t.vel.set(0,0,0);t.vy=0;t.kb=0;t.queued=false;t.landT=0;t.fireT=0;t.can=t.blade=t.gun=false;t.act=null;dueSnap(X.T)}
function dueJoin(X){const F=X.A,P=F.P;P.state='atkG';P.st=0;P.due=X;P.queued=false;P.hitDone=false;P.step=0;P.pin=P.grab=P.act=P.hold=null;P.vel.set(0,0,0);P.kb=0;if(!P.blade)bladeSfx(1);P.blade=true;P.gun=P.can=false;P.bladeT=3.2;P.ms=1;dueSnap(F);X.pa=P.pos.clone();X.j=0}
// the attack button (15, startSword): at a weak Force the cut through the waist, else the next stroke
function dueTry(F){if(!dueAble(F))return false;if(dueFin(F))return true;const P=F.P;if(ddgStrong(P)&&P.evE.P.pos.distanceTo(P.pos)<9.5*F.H.HSC){P.evW=0;dueStroke(F,9,P.evE);return true}dueStroke(F,time-(P.duT??-9)<1?(P.duN|0)%DUN:0);return true}
// whom he goes for: the nearest one, those ahead of him (or where the stick points) first
const dueAim=F=>{const i=F.inp;return i.mag>.3?Math.atan2(i.x,i.z):dueSolo(F.P)?F.P.due.dir:F.P.face};
function dueFind(F){const P=F.P,s=F.H.HSC,a=dueAim(F);let T=null,bs=1e9;if(G.free)return null;for(const E of opponentsOf(F)){const e=E.P;if(e.hp<=0||E.wreck||E.split||!E.H.root.visible||Math.abs(e.pos.y-P.pos.y)>3*s)continue;
    const x=e.pos.x-P.pos.x,z=e.pos.z-P.pos.z,d=Math.hypot(x,z)/s,c=Math.abs(angD(a,Math.atan2(x,z)));if(d>DUE.far||F.inp.mag>.3&&c>2.4&&d>4)continue;const q=d+c*2.5+(e.state==='down'||e.state==='getup'?5:0);if(q<bs&&(d<5||!(P.duB===E&&time<P.duBt)&&[.9,2.5].every(y=>rayDist(_duA.copy(P.pos).setY(P.pos.y+y*s),_duB.set(x/d/s,0,z/d/s),d*s)>=d*s-1.5*s))){bs=q;T=E}}return T}/* not through a wall, nor again at one he has just failed to get to */
function dueStroke(F,n,E){const P=F.P,s=F.H.HSC,T=E||dueFind(F);const dT=T?Math.hypot(T.P.pos.x-P.pos.x,T.P.pos.z-P.pos.z)/s:99,lie=T&&(T.P.state==='down'||T.P.state==='getup');n%=DUN;
  // who lies there is trodden on once, then cut from low down; the heel drop else only with somebody near
  if(lie&&dT<12)n=P.step!==7&&T.P.state==='down'&&T.P.st<.85?7:8;else if(DUM[n].foe&&!(dT<8))n=(n+1)%DUN;
  const next=n+1;let go=n;if(T&&!E&&!(lie&&n===7)&&dT>(DUM[n].D||4.2)+Math.max(1.5,.3*(DUM[n].h-DUM[n].a)))go=DUN;const M=DUM[go],at=(R,t)=>[dueAt(R,t,0),dueAt(R,t,1)],a=at(DUEL.A,M.a),h=at(DUEL.A,M.h),e=at(DUEL.E,M.v||M.h),v=at(DUEL.A,M.v||M.h),ex=M.f===0?0:e[0]-v[0],ez=M.f===0?1:e[1]-v[1],B=ansSee(F,T,M),D=(M.D||clamp(Math.hypot(ex,ez),3.6,4.7))+(B?M.gb??ANG.gap:0)+(E?DDG.sg:0);/* out of a dodge (E) he stands beside one who is still bent into his blow: from further off */
  let dir=dueAim(F);if(T){const x=T.P.pos.x-P.pos.x,z=T.P.pos.z-P.pos.z;if(Math.hypot(x,z)>.3*s)dir=Math.atan2(x,z)}
  const X={k:'solo',g0:E?DDG.s0:3.6,A:F,T,M,n:go===DUN?n-1:n,s,lie,dir,B,f0:dir-Math.atan2(ex,ez),fa:Math.atan2(ex,ez),o:new V3(0,P.gy??P.pos.y,0),ta:M.a,te:M.a,j:0,ev:new Set(),q:false,hit:false};
  // always forward: what the film lacks to the place where the blade meets him, or to a good step ahead where nobody stands. Spread from the first frame to X.w
  // (only how far: the way itself is a straight line, whatever the body does on it)
  X.w=T?M.h-2:Math.min(M.n,M.h+6);X.D=D;const g=T?h:at(DUEL.A,X.w),f=((g[0]-a[0])*Math.sin(X.fa)+(g[1]-a[1])*Math.cos(X.fa))*s,W=T?Math.max(E?0:DUE.push,dT-D)*s:Math.max(DUE.go*s,f),l=Math.min(M.pull||(lie?8.5:DUE.pull),.38*(X.w-M.a))*s;X.m=clamp(W-f,-l,l);P.state='atkG';P.st=0;P.due=X;P.queued=false;P.hitDone=false;P.step=go;P.pin=P.grab=P.act=P.hold=null;P.vel.set(0,0,0);P.kb=0;if(!P.blade)bladeSfx(1);P.blade=true;P.gun=P.can=false;P.bladeT=3.2;P.ms=1;P.duN=go===DUN?n:next;dueSnap(F);dueSnd('wh')}
// whom the blade meets
function dueHits(X){const F=X.A,P=F.P,M=X.M,s=X.s,J=dueBn,f=new V3(Math.sin(X.f0+X.fa),0,Math.cos(X.f0+X.fa));let any=false;for(const T of opponentsOf(F)){const t=T.P;if(X.bg&&T===X.T&&ansBlocks(F,T)/* his guard: ansMeet */||t.hp<=0||T.split||!T.H.root.visible||t.mode==='car'&&t.K<.1&&M.h===504)continue;const x=t.pos.x-P.pos.x,z=t.pos.z-P.pos.z,d=Math.hypot(x,z),c=d>.1?(x*f.x+z*f.z)/d:1;
    if(d>5.6*s||c<(d<2.2*s?-.4:.3)||Math.abs(t.pos.y-P.pos.y)>2.6*s)continue;const p=dueMix(M.w*M.w>1?J(F,'ft',Math.sign(M.w)):dueBl(X,M.w,2.2),t.mode==='robot'?J(T,'chest',0,0,.2,.4):t.pos.clone().setY(t.pos.y+1.2*s),.6);
    if(blowBlocked(F,T,p.y)){damage(F,T,M.d,f,'block',p.x,p.y,p.z);any=true;continue}
    // on the ground the blade still bites, but only the heel keeps him there
    const S=t.state,st=t.st,iv=t.inv,low=S==='down'||S==='getup';if(low)t.inv=0;const ok=damage(F,T,low&&M.h!==655?M.d*.5:M.d,d>.1?new V3(x/d,0,z/d):f,M.k,p.x,p.y,p.z,low?'stomp':M.r);if(low&&t.hp>0)t.inv=iv;if(ok){any=true;if(!low)ansHit(F,T,M.t,M.q);if(low&&M.h!==655&&t.hp>0){t.state=S;t.st=st}dueHit(X,p,(Math.random()-.5),.45,.6,M.w*M.w>1?110:140,M.w*M.w>1?'kick':'cut',M.w*M.w>1?110:330,.06,M.k==='down'?.7:.45)}}
  if(M.h===655){const p=J(F,'ft',1);dueDust(X,p,5,12,8);shake=Math.max(shake,.5);try{sfx.slam()}catch(e){}}return any}
function dueFree1(F,dt){const P=F.P,X=P.due,M=X.M;if(X.bg&&ansMeet(F,X,dt))return;const i=F.inp,t0=X.ta,t1=Math.min(M.e,t0+DUE.rate*60*dt);P.vel.set(0,0,0);P.bladeT=3.2;P.blade=true;P.duT=time;X.j+=dt;
  if(X.j>.06&&(i.a||CB.mov&&t0>=M.h&&Math.random()<dt*9))X.q=true;
  // he turns with the one he goes for until the blow lands, and keeps to that line
  const s=X.s,T=X.T&&!X.hit&&X.T.P.hp>0?X.T.P.pos:null,u=T?T.x-P.pos.x:0,v=T?T.z-P.pos.z:0,d=Math.hypot(u,v);if(d>1.5*s){X.dir+=clamp(angD(X.dir,Math.atan2(u,v)),-.05*(t1-t0),.05*(t1-t0));X.f0=X.dir-X.fa}
  const al=(p,q)=>((dueAt(DUEL.A,q,0)-dueAt(DUEL.A,p,0))*Math.sin(X.fa)+(dueAt(DUEL.A,q,1)-dueAt(DUEL.A,p,1))*Math.cos(X.fa))*s,w=ss(M.a,X.w,t1);
  let m=al(t0,t1)*(X.T&&X.hit&&M.f===0?.35:1)/* the dash ends at the one it has cut, not under him */+X.m*(w-ss(M.a,X.w,t0));
  // he goes away meanwhile: after him
  if(T){const e=d-X.D*s-al(t1,M.h)-X.m*(1-w)-m;if(e>0)m+=Math.min(e/Math.max(1,(M.h-t1)/(t1-t0||1)),.3*s*(t1-t0))}
  m=Math.min(m,.7*s*(t1-t0));P.pos.x+=Math.sin(X.dir)*m;P.pos.z+=Math.cos(X.dir)*m;
  const a=X.f0+dueAt(DUEL.A,t1,2);P.face=F.duT<.15?lerpAng(F.duH[3],a,ss(0,.15,F.duT)):a;X.tp=t0;X.ta=X.te=t1;P.st=t1/60;X.o.y=P.gy??P.pos.y;
  for(const q of DUEL.stepA){const t=q[0]*60;if(t0<t&&t1>=t){fxDust(P.pos.x,X.o.y+.05,P.pos.z,q[3]?3:1.9,q[3]?.85:.5);if(q[3])shake=Math.max(shake,.2);sfx.step(!!q[3])}}
  if(X.B&&!X.bg&&(M.h-t1)/60/DUE.rate<=ANG.lead){X.bg=1;ansGuard(F,X.T,M)}
  if(!X.hit&&t1>=M.h){X.hit=true;if(!dueHits(X)&&M.pull&&X.T&&d>6*s){P.duB=X.T;P.duBt=time+2.5}if(P.due!==X)return}
  if(t1>=M.n&&X.q){if(!enUse(F,1.5)){X.q=false;return}if(!dueFin(F))dueStroke(F,X.n+1);return}
  if(t1>=M.e)dueOff(F,'move')}
// before he does anything else (18): out of a stroke that has struck
function dueOut(F){const P=F.P,X=P.due,i=F.inp;if(!X||X.k!=='solo')return;if(X.hit&&(i.j||i.t||i.b&&F.type!=='speed')||i.s&&F.P.bCd<=0||P.ulQ>time&&whlOk(F)||X.ta>=X.M.n&&!X.q&&i.mag>.2)dueOff(F,'move')}
// the end of a weak one
function dueFin(F){if(F!==FIGHTERS[0])return false;const P=F.P,s=F.H.HSC,T=dueFind(F);if(!T||G.state!=='fight'||CB.on&&CB.tr||!dueWeak(T)||!dueFoeOk(T,P.pos.y))return false;const d=Math.hypot(T.P.pos.x-P.pos.x,T.P.pos.z-P.pos.z)/s;if(d>DUE.fin||d<.6)return false;
  let f0=762,bd=1e9;for(let q=762;q<=770;q++){const e=Math.abs(Math.hypot(dueAt(DUEL.A,q,0)-dueAt(DUEL.E,q,0),dueAt(DUEL.A,q,1)-dueAt(DUEL.E,q,1))-d);if(e<bd-.02){bd=e;f0=q}}
  const X=dueNew('last',F,T,f0,f0),x=X.cE[0],y=X.cE[1],p=dueW(X,x,0,y,_duB);X.o.x=p.x;X.o.z=p.z;X.cE=[0,0];X.cA=[-x,-y];X.wA=X.wE=780;if(!dueWay(X,f0,806))return false;
  X.fatal=true;dueTake(X);dueJoin(X);return true}
// where a body is before the scene has it
const dueJ=H=>H._duj||(H._duj=[...mbones(H),H.bn.hand[1],H.bn.hand[-1]]),DUJ=[...Array(15)].map((_,j)=>6+j*3).concat([51,55]);
function dueSnap(F){F.duS=dueJ(F.H).map(o=>{const a=F.H.AN.get(o);return a?new Q4().setFromEuler(_duE.set(a.x,a.y,a.z)):new Q4()});F.duH=[F.hxC||0,F.hyCur,F.hzC||0,F.vf??F.P.face];F.duT=0}
// out of the scene: the joints rest where they are and go over into what comes next (19)
function dueOff(F,st){const P=F.P,X=P.due;P.due=null;if(st&&(P.state==='atkG'||P.state==='held')){P.state=st;P.st=0;P.step=0}for(const o of dueJ(F.H)){const a=F.H.AN.get(o);if(!a)continue;_duE.setFromQuaternion(_duQ.setFromEuler(_duE.set(a.x,a.y,a.z,'XYZ')),'XYZ');a.x=_duE.x;a.y=_duE.y;a.z=_duE.z;a.vx=a.vy=a.vz=0}F.hxV=F.hyV=F.hzV=0;F.xfK=null;F.vf=P.face;F.vfV=0;if(X&&X.k==='solo'&&st)P.face=X.dir;/* he looks where he was going, the body comes round after it */if(st){P.vel.set(0,0,0);P.kb=0;P.inv=0}P.queued=false;P.can=false}
// pose targets: the joints exactly as they were made
function duePose(F,dt){const X=F.P.due,E=F!==X.A,H=F.H,R=E?DUEL.E:DUEL.A,t=clamp(E?X.te:X.ta,0,DUEL.n-1),i=Math.min(DUEL.n-2,t|0),u=t-i,a=i*DUEL.w,b=a+DUEL.w,O=dueJ(H),w=ss(0,E?.16:.12,F.duT),L=j=>R[a+j]+(R[b+j]-R[a+j])*u;F.duT+=dt;
  F.hxC=L(3);F.hyCur=H.HIP+L(4);F.hzC=L(5);if(w<1){const h=F.duH;F.hxC=lerp(h[0],F.hxC,w);F.hyCur=lerp(h[1],F.hyCur,w);F.hzC=lerp(h[2],F.hzC,w);if(X.M&&X.M.up)F.hyCur+=X.M.up*4*w*(1-w)/* or a foot goes into the road on the way there */}
  const g=E?H.CAN.c:0;F.duOp=[R[a+54]>.5&&!g,R[a+58]>.5&&!g];
  for(let j=0;j<17;j++){const o=H.AN.get(O[j]),k=DUJ[j];if(!o)continue;_duQ.setFromEuler(_duE.set(R[a+k],R[a+k+1],R[a+k+2],'XYZ')).slerp(_duR.setFromEuler(_duE.set(R[b+k],R[b+k+1],R[b+k+2],'XYZ')),u);if(j>14&&g)_duQ.slerp(_duR.set(0,0,0,1),Math.min(1,g*3));if(w<1)_duQ.copy(_duR.copy(F.duS[j]).slerp(_duQ,w));
    _duE.setFromQuaternion(_duQ,'XYZ');o.x=_duE.x;o.y=_duE.y;o.z=_duE.z;o.vx=o.vy=o.vz=0}}
function duePut(F,X){const P=F.P,E=F!==X.A,t=E?X.te:X.ta,R=E?DUEL.E:DUEL.A,c=E?X.cE:X.cA,k=E?1-ss(X.e0,X.wE,t):1-ss(X.a0,X.wA,t),y=P.pos.y;
  dueW(X,dueAt(R,t,0)+c[0]*k,0,dueAt(R,t,1)+c[1]*k,P.pos);P.pos.y=E?groundAt(P.pos.x,P.pos.z,X.o.y+1):y;const a=X.f0+dueAt(R,t,2);P.face=F.duT<.15?lerpAng(F.duH[3],a,ss(0,.15,F.duT)):a}
const dueBl=(X,q,k)=>X.A.H.bn.el[q].localToWorld(new V3(.25*q,-k,0)),dueBn=(F,a,q,x=0,y=0,z=0)=>(q?F.H.bn[a][q]:F.H.bn[a]).localToWorld(new V3(x,y,z)),dueMix=(a,b,u=.5)=>a.lerp(b,u);
const dueD=(X,x,y,z)=>{const c=Math.cos(X.f0),n=Math.sin(X.f0);return[x*c+z*n,y,z*c-x*n]};
function dueSpk(X,p,x,y,z,n,sp){const d=dueD(X,x,y,z);if(sp)sparks2(p.x,p.y,p.z,d[0],d[1],d[2],n,sp,.6);else{meleeSparks(p.x,p.y,p.z,d[0],d[1],d[2],n,true,null);sparks2(p.x,p.y,p.z,d[0]*.6,d[1]*.6,d[2]*.6,n/7|0,13,.8)}}
function dueSnd(k,b){try{if(k==='clash'){clank(b,0,.22);clank(b*1.51,.02,.12);clank(b*.5,0,.16);sfx.hit()}else if(k==='cut'){bladeSfx(2);clank(b,0,.16);sfx.hit();sfx.slam()}else if(k==='kick'){clank(b,0,.14);sfx.hit();sfx.slam()}else if(k==='wh')sfx.swing();}catch(e){}}
const dueHit=(X,p,x,y,z,n,snd,b,st,sh)=>{dueSpk(X,p,x,y,z,n);fxFlash(p.x,p.y,p.z,n/130,1,.1);dueSnd(snd,b);hitstop=Math.max(hitstop,st);shake=Math.max(shake,sh)};
const dueWeak=T=>T.P.hp<=Math.max(8,balExec(T));
const dueDust=(X,p,r,n,v)=>{fxDust(p.x,X.o.y+.05,p.z,r,.9);if(n){fxStones(p.x,X.o.y,p.z,n,v,.16);puff(p.x,X.o.y+.3,p.z,n/2|0,8,1.2)}};
// ---- the bow of light behind the blades ----
const dueFxG=(()=>{const N=22,B=[1,-1].map(q=>{const g=new THREE.BufferGeometry(),ix=[];for(const n of['position','color'])g.setAttribute(n,new THREE.BufferAttribute(new Float32Array(N*6),3));for(let i=0;i<N-1;i++)ix.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2);g.setIndex(ix);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,side:THREE.DoubleSide,fog:false}));m.frustumCulled=false;m.visible=false;scene.add(m);return{q,m,h:[]}});
  return{B,N}})();
// every picture (19, with Gladion's pose)
function dueShow(dt){const u=dueFxG;
  const F=FIGHTERS[0],X=F&&F.P.due,s=F?F.H.HSC:1,hl=6;for(const r of u.B){const h=r.h;if(!X||F!==X.A){if(h.length){h.length=0;r.m.visible=false}continue}if(dt<1e-5)continue;
    const a=dueBl(X,r.q,1.75),b=dueBl(X,r.q,2.42),l=h[0],v=l?b.distanceTo(l.b)/dt/s:0;h.unshift({a,b,v:v>140?0:clamp((v-24)/40,0,1)});while(h.length>hl)h.pop();const n=h.length;if(n<3){r.m.visible=false;continue}
    const P=r.m.geometry.attributes.position,C=r.m.geometry.attributes.color;let top=0;for(const q of h)top=Math.max(top,q.v);r.m.visible=top>.02;if(top<=.02)continue;
    for(let i=0;i<u.N;i++){const x=i/(u.N-1)*(n-1),k=Math.min(n-2,x|0),w=x-k,e=(h[k].v*(1-w)+h[k+1].v*w)*Math.pow(1-i/(u.N-1),1.3);let j=0;for(const f of['a','b']){const p0=h[Math.max(0,k-1)][f],p1=h[k][f],p2=h[k+1][f],p3=h[Math.min(n-1,k+2)][f],c=z=>.5*(2*p1[z]+(p2[z]-p0[z])*w+(2*p0[z]-5*p1[z]+4*p2[z]-p3[z])*w*w+(3*p1[z]-p0[z]-3*p2[z]+p3[z])*w*w*w);P.setXYZ(i*2+j,c('x'),c('y'),c('z'));j++}
      C.setXYZ(i*2,0,0,0);C.setXYZ(i*2+1,.24*e,.27*e,.32*e)}P.needsUpdate=C.needsUpdate=true}}
// ---- the cut through the waist ----
const DUV=(()=>{const V=[],on=(f,g)=>V.push([f,g]),J=dueBn;
  on(774,()=>dueSnd('wh'));on(782,X=>{const p=J(X.T,'hips',0,0,.25,.4);dueHit(X,p,.5,.35,1,200,'cut',190,.1,.7)});on(DUEL.ts,X=>dueKill(X));
  on(830,X=>dueLand(X,X.T.H.bn.chest,6,1.3));on(842,X=>dueLand(X,X.T.H.bn.hips,4,.8));on(880,X=>dueRest(X));return V})();
function dueLand(X,b,r,v){const p=b.getWorldPosition(new V3()),y=X.o.y;fxDust(p.x,y+.05,p.z,r,1);fxStones(p.x,y,p.z,r*2,8,.15);puff(p.x,y+.3,p.z,r+3,8,1.2);sparks2(p.x,y+.4,p.z,0,.7,0,14,7,.8);shake=Math.max(shake,.4*v);try{sfx.slam();if(v>1)sfx.crash()}catch(e){}}
// cut in two: he is dead, nothing bursts; both pieces go on along the scene
function dueKill(X){const T=X.T,P=T.P;P.hp=0;P.deathT=0;P.exploded=true;P.burnT=0;T.split=true;X.A.P.combo=X.A.P.comboT>0?X.A.P.combo+1:1;X.A.P.comboT=1.3;shake=Math.max(shake,.5);
  if(CB.on)X.cam=Math.atan2(camera.position.x-P.pos.x,camera.position.z-P.pos.z);if(!G.squadBattle)koEvent(T)}
// both lie: nobody walks through them
function dueRest(X){const T=X.T,y=X.o.y,s=X.s;X.rest=true;T.halves=[[T.H.bn.hips,1.0],[T.H.bn.chest,1.35]].map(([b,r])=>{const p=b.getWorldPosition(new V3());return{grp:new THREE.Object3D(),fp:{x:p.x,z:p.z,ux:Math.sin(X.f0),uz:Math.cos(X.f0),r:r*s,l:.5*s,y}}})}
// Gladion
function dueUpd(F,dt){const P=F.P,X=P.due;if(X.k==='solo'){dueFree1(F,dt);return}const i=F.inp;P.vel.set(0,0,0);P.bladeT=3.2;P.blade=true;P.st=X.ta/60;X.j+=dt;
  // shoved by a wall or by somebody else: the scene goes along
  X.o.x+=P.pos.x-X.pa.x;X.o.z+=P.pos.z-X.pa.z;if(X.T.P.due!==X){dueOff(F,'move');return}
  if(X.te>=834&&(X.te>=909||i.mag>.2||i.a||i.b||i.j||i.t||i.s)){dueOff(F,'move');return}
  duePut(F,X);X.pa.copy(P.pos)}
// the Force that is cut, and with him the clock of the piece
function dueHeld(F,dt){const P=F.P,X=P.due,f=dt*60,t0=X.te;P.vel.set(0,0,0);P.vy=0;P.wasAir=false;F.H.CAN.c=appr(F.H.CAN.c,0,dt*8);F.H.BLD.c=appr(F.H.BLD.c,0,dt*6);
  if(P.hp>0)P.inv=Math.max(P.inv,.1);X.te=Math.min(DUEL.n-1,X.te+f*(dueOn(X)&&X.te>775&&X.te<800?.6:1));X.ta=X.te;
  for(const e of DUV)if(X.te>=e[0]&&t0<e[0]&&!X.ev.has(e)){X.ev.add(e);e[1](X);if(P.due!==X)return}
  if(X.te>=782&&X.te<=787&&Math.random()<54*dt)dueSpk(X,dueBn(F,'hips',0,0,.25,.3),Math.random()-.5,.3,1,8,11);
  duePut(F,X);P.gy=P.pos.y;P.airTop=P.pos.y}
// how far apart the two stay while he strikes
const dueGap=(A,B)=>{const X=A.P.due;return dueSolo(A.P)&&B.P.state!=='down'&&B.P.mode==='robot'?Math.min((X.T===B?lerp(X.g0,X.D-.1,ss(X.M.a,X.M.h,X.ta)):3.6)*A.H.HSC,Math.hypot(A.P.pos.x-B.P.pos.x,A.P.pos.z-B.P.pos.z)+.4*A.H.HSC/* eased, not at one go */):0};
// after the body is posed: once he is cut, everything from the waist up goes its own way. Armour plates hang on the root, so they are taken along one by one
function dueAfter(F){const X=F.P.due,H=F.H,w=H.bn.waist;if(F===X.A||!X.fatal)return;if(X.te<DUEL.ts){(X.W0||(X.W0=new THREE.Matrix4())).copy(w.matrixWorld);return}if(!X.W0)X.W0=w.matrixWorld.clone();
  const tr=DUEL.tr,q=Math.min(DUEL.m-1,X.te-DUEL.ts),i=Math.min(DUEL.m-2,q|0),u=q-i,a=i*7,b=a+7,v=j=>tr[a+j]+(tr[b+j]-tr[a+j])*u,d=dueD(X,v(0),v(1),v(2)),s=X.s;
  if(!X.up){const up=o=>{for(let z=o;z;z=z.parent)if(z===w)return true;return false};X.up=H.parts.filter(p=>p.g&&up(p.bone)).map(p=>p.g);for(const k of[1,-1])X.up.push(H.root.userData['arm'+k]);X.up=X.up.filter(o=>o&&!up(o))}
  X.W0.decompose(_duA,_duQ,_duB);_duA.x+=d[0]*s;_duA.y+=d[1]*s;_duA.z+=d[2]*s;_duR.set(v(3),v(4),v(5),v(6)).normalize();_duU.setFromAxisAngle(_UP,X.f0+PI);_duQ.premultiply(_duU.clone().multiply(_duR).multiply(_duU.invert()));
  _duN.compose(_duA,_duQ,_duB);_duM.copy(w.matrixWorld).invert().premultiply(_duN);/* from where it hangs to where it is */
  const k=[];for(const o of X.up){o.updateWorldMatrix(true,false);k.push(o.matrixWorld.clone().premultiply(_duM))}
  _duI.copy(w.parent.matrixWorld).invert();_duN.premultiply(_duI);X.ws=X.ws||w.scale.clone();_duN.decompose(w.position,w.quaternion,w.scale);w.scale.copy(X.ws);w.updateMatrixWorld(true);
  X.up.forEach((o,n)=>{const m=k[n].premultiply(_duI.copy(o.parent.matrixWorld).invert());if(o.matrixAutoUpdate)m.decompose(o.position,o.quaternion,o.scale);else o.matrix.copy(m);o.updateMatrixWorld(true)});
  if(X.te<862&&X.te>DUEL.ts&&Math.random()<.3*(872-X.te)/90)for(const b of[H.bn.hips,w]){const p=b.localToWorld(_duC.set((Math.random()-.5)*.7,b===w?.02:.22,(Math.random()-.5)*.5));sparks2(p.x,p.y,p.z,(Math.random()-.5)*.8,.5,(Math.random()-.5)*.8,2,4,.5)}
  if(X.te>831&&X.te<850&&Math.random()<.4){const p=H.bn.chest.getWorldPosition(_duC);fxDust(p.x,X.o.y+.05,p.z,2.6,.7);sparks2(p.x,X.o.y+.15,p.z,Math.random()-.5,.5,Math.random()-.5,3,8,.7)}}
