// ---------- blows that carry their own way and their own steps (V459) ----------
// Made whole in Blender (tools/motion-blender/combat.py): body, way over the ground, which foot goes when. Here the way is only scaled to where the enemy stands, and only
// while a foot is in the air; the legs are solved onto the feet as they stand (19d). One step for one blow at most, nothing in between: he stands or he strides.
// Gladion: three with the fists (gF1-3), three with the blades (gB1-3), always in this order. Whoever is hit plays the other half (vF1 ...), back over his own feet.
// gap: from body to body when the blow lands, max: the longest way of one stride, ht: how long the one who is hit reels (he answers with the clip v)
const ACT={gF1:{gap:4.45,max:5.6,v:'vF1'},gF2:{gap:4.2,max:3.4,v:'vF2'},gF3:{gap:4.8,max:3.8,v:'ham'},gB1:{gap:4.1,max:5.8,v:'vB1'},gB2:{gap:4.0,max:3.4,v:'vB2'},gB3:{gap:3.7,max:3.8,v:'ham'}};
ACT.gB3x=ACT.gB3;
{const c=n=>MCLIP.base[n].act,M=(n,o)=>({w:.025/* the joints follow the clip that much later */,d:MCLIP.base[n].dur,a:c(n).a,b:c(n).b,s:1,lunge:0,...o});
 Object.assign(HMV,{gF1:M('gF1',{reach:2.4,hy:3.1,r:1.9,pow:8,dmg:62,kind:'heavy',react:'head',arm:1}),gF2:M('gF2',{reach:2.0,hy:2.5,r:2.0,pow:8,dmg:69,kind:'heavy',react:'body',arm:1}),gF3:M('gF3',{reach:2.2,hy:2.6,r:2.3,pow:38,dmg:114,kind:'down',react:'ham',arm:1})});
 const B={s:-1,blk:1};Object.assign(SMV,{gB1:M('gB1',{...B,reach:3.0,hy:2.8,r:2.4,pow:8,dmg:64,kind:'heavy',react:'side'}),gB2:M('gB2',{...B,reach:3.0,hy:2.8,r:2.4,pow:8,dmg:70,kind:'heavy',react:'side'}),
  gB3:M('gB3',{...B,reach:2.9,hy:2.6,r:2.6,pow:40,dmg:126,kind:'down',react:'ham',chop:1}),gB3x:M('gB3',{...B,reach:2.9,hy:2.6,r:2.6,pow:42,dmg:126,kind:'down',react:'cleave',chop:1,exec:1})})}
const actN=n=>n==='gB3x'?'gB3':n,actFist=['gF1','gF2','gF3'],actBlade=['gB1','gB2','gB3'];
// the Forces have his fists now (V473), one or two of them at a time, never the whole row; all Forces the same (V475), between their great blows (18c4)
const FCH={};for(const k of['g1','g2','g3','g4','g5'])FCH[k]=[['gF1'],['gF2'],['gF1','gF2'],['gF2','gF1']];
const actRow=F=>{const L=FCH[F.type];if(!L)return actFist.slice();return L[Math.random()*L.length|0].slice()};
const actOk=F=>(F.type==='speed'||!!FCH[F.type])&&!F.P.armLost&&!F.P.legLost&&!!F.H.bn.ft[1]&&!!mclip(F,'gF1');
const actOne=n=>/^(gF1|gB1|c[ABM]|k[RSUCBK])$/.test(n);// the first of a row, or one by itself: it may take its big step
// X = P.act: c clip, A its marks, D: way still to go before the blow lands, R: way of the straightening up, U: one unit, on: which move it belongs to
const actX=F=>{const P=F.P,X=P.act;return X&&(X.v?P.state==='hurt':(P.state==='atkH'||P.state==='atkS')&&X.mv===P.mv)?X:null};
const actRt=(X,t)=>{const r=X.c.rt,x=clamp(t*30,0,r.length-1),i=Math.min(r.length-2,x|0);return r[i]+(r[i+1]-r[i])*(x-i)};
const ACR=.30,ACS={z1:.46,z2:-.42,x:.38,y1:.24,y2:.18};// the straightening up: how long; where the feet of the stand are
function actGo(X,u0,u1){const A=X.A;let g=0;if(!X.v&&u0<A.a){const r0=actRt(X,u0),l=1-r0;if(l>1e-3)g+=X.D*(actRt(X,Math.min(u1,A.a))-r0)/l}
  const s=X.v?0:A.a;if(u1>s)g+=(actRt(X,Math.min(u1,A.r))-actRt(X,Math.max(Math.min(u0,A.r),s)))*X.U;
  if(u1>A.r)g+=X.R*(ss(A.r,A.r+ACR,u1)-ss(A.r,A.r+ACR,u0));return g}
// a blow begins: which side strikes, how far it is, whether it takes a step
function actSide(F){const P=F.P,M=ACT[P.mv],c=mclip(F,actN(P.mv)),A=c.act,O=opp(F),s=F.H.HSC,U=aftU(F),l=aftLead(F)||1,one=actOne(P.mv)||!P.step;P.stride=false;P.cutS=0;P.ms=P.mv==='kB'?P.kbQ:one?-l:-(P.ms||1);
  const X=P.act={one,c,A,mv:P.mv,D:0,R:0,U,l,T:null,go:0,id:(F.actId=(F.actId|0)+1)};
  const d=O&&O.P.hp>0?Math.hypot(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z):99,g=M.gap*s*(O&&O.H.MIX?1.12:1),sp=Math.hypot(P.vel.x,P.vel.z),fr=ang=>Math.abs(ang)<.6;
  if(O&&isBig(P)){X.T=O;X.g=g;X.D=clamp(d-g,-.25*U,M.max*s)}
  else if(d-g<M.max*s*1.35&&O&&fr(angD(P.face,Math.atan2(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z)))){X.T=O;X.g=g;X.D=clamp(d-g,-.25*U,M.max*s)}
  else X.D=sp>F.S.walk*1.1&&one?2.6*U:A.go*U;
  X.k=X.D>A.far*U?1:0;if(!X.k&&!one)X.D=Math.min(X.D,.3*U);X.D0=X.D;return P.ms}
// per frame while the blow lasts: the body goes exactly as far as its clip says, so the feet that stand keep standing
function actMove(F,dt){const P=F.P,X=P.act,A=X.A,u=P.st,f=fwd(F);if(P.bnc>time){P.vel.multiplyScalar(Math.pow(.02,dt));X.D=0;return}
  const B=HMV[P.mv],bt=B&&B.big?bigTurn(B,u,P.mv):10;if(X.T&&u<A.a&&bt>0){const O=X.T.P,dx=O.pos.x-P.pos.x,dz=O.pos.z-P.pos.z;if(O.hp>0){X.D=clamp(Math.hypot(dx,dz)-X.g,-.1*X.U,Math.max(0,ACT[P.mv].max*F.H.HSC-X.go));if(!X.k&&!X.one)X.D=Math.min(X.D,.3*X.U);P.face=lerpAng(P.face,Math.atan2(dx,dz),1-Math.exp(-bt*dt))}}
  if(u-dt<A.r&&u>=A.r)actUp(F,X);
  const g=actGo(X,Math.max(0,u-dt),u);if(u<=A.a)X.D-=g;X.go+=g;const v=dt>0?g/dt:0;P.vel.x=f.x*v;P.vel.z=f.z*v}
// too near for the reach of this blow: while it is drawn back the other one is driven off to where it lands (only he gives way, the feet of the one who strikes stand)
// the great blow: whoever stands close is kept so far off that the blades reach him and the fists do not; farther while he goes round
const whlGap=(A,B)=>{const P=A.P,a=P.whA;return P.state==='atkW'&&a>2&&a<140&&B.P.mode==='robot'&&B.P.state!=='down'?Math.min((a>103?1.8/* past him, close by */:3.75+.2*ss(41,47,a)*(1-ss(73,78,a)))*A.H.HSC+.95*B.H.HSC,Math.hypot(P.pos.x-B.P.pos.x,P.pos.z-B.P.pos.z)+.1*A.H.HSC+Math.hypot(P.vel.x,P.vel.z)/60):0};
const actGap=(A,B)=>{const X=actX(A);if(!X||X.v||X.T!==B)return 0;/* who dodges a great blow goes clear of the arm that comes after him */const dg=isBig(A.P)&&B.P.state==='dodge';if(A.P.st>X.A.a+(dg?.16:0)||A.P.st<(isBig(A.P)?X.A.a-BIG.tk:.06)||B.P.mode!=='robot'||B.P.wasAir||/^(down|getup)$/.test(B.P.state))return 0;return Math.min(dg?X.g+DDG.clr*A.H.HSC:X.g*.94,Math.hypot(A.P.pos.x-B.P.pos.x,A.P.pos.z-B.P.pos.z)+.11*A.H.HSC)};
// from here on the stick has him again
const actCut=(F,u)=>{const X=actX(F);return!!X&&u>=X.A.c&&F.isPlayer&&F.inp.mag>.3};
// he straightens up: over the foot in front, the other one is drawn after it, one step, into the stand (19 leads the joints there)
function actUp(F,X){const L=aftOf(F),z1=aftRel(F,1,{}).z,z2=aftRel(F,-1,{}).z,l=z1>=z2?1:-1,zl=Math.max(z1,z2),u=X.A.r;X.R=clamp(zl-ACS.z1,-.35,.9)*X.U;X.up=l;F.stm=(l>0)!==standR(F);
  if(!(L.w>.5))return;const zb=Math.min(z1,z2)-X.R/X.U,B=L.f[-l],Fr=L.f[l];Fr.ev=[];B.ev=Math.abs(zb-ACS.z2)>.16?[{t0:u+.02,t1:u+ACR-.02,z:ACS.z2,x:ACS.x,yw:ACS.y2,h:.1}]:[]}
// which foot stands in front in the clip of his stand; F.stm: he stands the other way round after a blow, until he walks or changes
const standR=F=>{const m=IDM.has(F.type);return F.H.MIX?m:F.type==='speed'?m:!m};
const stM=F=>IDM.has(F.type)!==!!F.stm;
// the one who is hit: the other half of the pair, turned to the blow, back over his own feet
function actReact(A,T,M){if(M.ans){ansHit(A,T,M.ans,A.P.ms||1);return}const P=T.P,D=ACT[A.P.mv];if(!D||P.hp<=0||T.isPlayer||P.state!=='hurt'||P.mode!=='robot'||P.K<.95||P.legLost||P.wasAir)return;const c=mclip(T,D.v),dx=A.P.pos.x-P.pos.x,dz=A.P.pos.z-P.pos.z,to=Math.atan2(dx,dz);
  if(!c||!c.act||Math.abs(angD(P.face,to))>1.15)return;const U=aftU(T);P.act={c,A:c.act,v:1,n:D.v,D:0,R:0,U,go:0,to,id:(T.actId=(T.actId|0)+1)};P.st=0;P.hurtT=c.act.r+ACR+.02;P.ms=-(A.P.ms||1);P.skd=0;P.kb=0;P.vel.set(0,0,0)}
function actHurt(F,dt){const P=F.P,X=P.act;if(!X||!X.v)return;if(X.blk){ansHold(F,X);if(P.act!==X)return}const u=P.st;P.face=lerpAng(P.face,X.to,1-Math.exp(-18*dt));if(u-dt<X.A.r&&u>=X.A.r)actUp(F,X);const g=actGo(X,Math.max(0,u-dt),u),v=dt>0?g/dt:0;P.vel.x=Math.sin(X.to)*v;P.vel.z=Math.cos(X.to)*v}
// the steps of this move for the feet (19d): the foot in front and the one behind are looked up when it begins
function actPlan(F,X){const A=aftOf(F),z1=aftRel(F,1,{}).z,z2=aftRel(F,-1,{}).z,l=X.v?(Math.abs(z1-z2)<.1?(standR(F)?1:-1):z1>z2?1:-1):X.l,S={F:l,B:-l};for(const q of[1,-1]){const f=A.f[q];f.wasSw=!!f.sw;f.sw=null;f.pv0=null;f.ev=[]}
  for(const e of X.A.steps){if(!X.v&&e.v!==undefined&&e.v!==X.k)continue;const q=S[e.r];if(e.fk){A.f[q].ev.push({fk:1,t0:e.t0,t1:e.t1});continue}const z=aftRel(F,q,{}).z-actGo(X,0,e.t1)/X.U;if(e.c&&Math.abs(z-e.z)<e.c)continue;A.f[q].ev.push({t0:e.t0,t1:e.t1,z:e.z,x:e.x,yw:e.yw,h:e.h,st:e.st})}
  const p=!X.v&&X.k?l:-l;A.S=p;A.alt=false;A.D=AFP.act;A.a=X.v?9:X.A.a;A.pv=X.v?null:[.3,.55];
  for(const q of[1,-1]){const f=A.f[q];if((f.y>0||f.wasSw||f.fk>0)&&!f.ev.length){const z=aftRel(F,q,{}).z,up=q===l;f.ev.push({t0:0,t1:.13,z:up?.6:-.6,x:.3,yw:up?.12:.35,h:.02})}}}
// the last stretch of the move goes over into the stand he will be in
function actPose(F,X,o,q){const w=ss(X.A.r,X.A.r+ACR,F.P.st);if(!(w>0))return false;const heavy=F.kit==='mixer';msample(mclip(F,F.H.BLD&&F.H.BLD.c>.3&&mclip(F,'idleB')?'idleB':'fight'),time+(heavy?1.3:0)+(F.idleO||0),stM(F),q);mmix(o,q,w);return true}
