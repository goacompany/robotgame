// ---------- Slabshot's three finishers (V405): the fallen one, the one who braces himself, the drop from a jump ----------
// `hvPin`   he treads on the legs of an enemy who lies, the trunk jerks up (P.sat, clip vSit), both fists drive it back into the road.
// `hvBreak` an enemy who guards or stands through the blows (18d): he takes hold of both forearms, tears the guard open, lifts him by the arms and
//           rams his head into his face (P.brk on the enemy, clip vOpen; the enemy's arms are led to the hands that hold them, armTo).
// `hvDrop`  attack in the air: he hangs for a moment, then comes down with his whole weight; the road throws everyone near him.
// Clips: slab_moves / vSit / vOpen in tools/motion-blender/clips.py. Times on the clock of the move.
const PINM={slam:.8,off:-.12,max:3.6,ang:-.25},BRKM={up:.52,hit:.84,d0:2.62,d1:2.14,pull:.22,side:.32,lift:1.08,grip:.62,gap:5,max:3.4},DROP={coil:.24,ai:.46,v:-54,land:.17,d:1.25,far:2.05,r:[2.9,4.6,6.8]};
const _fnA=new V3(),_fnB=new V3(),_fnC=new V3(),_fnD=new V3(),_fnE=new V3(),_fnP=new V3(),_fnM=new THREE.Matrix4(),_fnN=new THREE.Matrix4(),_fnQ=new Q4();
// one arm onto a point of the world: shoulder and elbow, the elbow to the side of `pole` (chest space). grip: share of the forearm where he is held
function armTo(H,q,p,w,grip,px,py,pz){const sh=H.bn.sh[q],el=H.bn.el[q],ha=H.bn.hand[q];if(!sh||!el||!ha||!(w>0))return;const a=el.position,b=_fnB.copy(ha.position).multiplyScalar(grip),d=_fnA.copy(p).applyMatrix4(_fnM.copy(sh.parent.matrixWorld).invert()).sub(sh.position),la=a.length(),lb=b.length(),D=clamp(d.length(),Math.sqrt(la*la+lb*lb-la*lb*.45)/* no further shut than an elbow goes */,(la+lb)*.997);d.normalize();
  const k=Math.acos(clamp((D*D-la*la-lb*lb)/2/la/lb,-1,1)),v=_fnC.set(a.x+b.x,a.y+b.y*Math.cos(k)+b.z*Math.sin(k),a.z-b.y*Math.sin(k)+b.z*Math.cos(k)).normalize();
  const e=_fnD.copy(a).addScaledVector(v,-a.dot(v)).normalize(),o=_fnE.copy(e).applyQuaternion(_fnQ.setFromUnitVectors(v,d));o.x+=px*q;o.y+=py;o.z+=pz;/* as little twist in the shoulder as can be */o.addScaledVector(d,-o.dot(d)).normalize();
  _fnN.makeBasis(v,e,_fnB.crossVectors(v,e)).transpose();_fnM.makeBasis(d,o,_fnP.crossVectors(d,o)).multiply(_fnN);sh.quaternion.slerp(_fnQ.setFromRotationMatrix(_fnM),w);el.quaternion.slerp(_fnQ.setFromAxisAngle(_fnB.set(1,0,0),-k),w);sh.updateMatrixWorld(true)}
// after the pose, before the armour is put on it (19)
function finArms(F){const P=F.P,A=P.brk;if(!A||P.state!=='hurt'||A.P.mv!=='hvBreak')return;const u=A.P.st,w=ss(HMV.hvBreak.a-.06,HMV.hvBreak.a+.04,u);for(const q of[1,-1]){const h=A.H.bn.hand[-q];if(!h)continue;h.localToWorld(_fnP.set(q*.34,-.14,0));/* on the palm, not in the hand */armTo(F.H,q,_fnP,w,BRKM.grip,0,-.35,0)}}
// ---- which of them ----
function pinOk(F,O){if(!F.H.MIX||!O||O.H.MIX||!stpLies(O)||O.P.legLost||O.P.held||O.P.thr||Math.abs(O.P.pos.y-F.P.pos.y)>1.5||O.wreck||O.split||!mclip(O,'vSit'))return false;const f=fwd(O),e=O.H.HSC*2.6,x=F.P.pos.x-O.P.pos.x+f.x*e,z=F.P.pos.z-O.P.pos.z+f.z*e,d=Math.hypot(x,z)||1;return (x*f.x+z*f.z)/d>PINM.ang}
function brkFit(F,O){const P=O&&O.P;return !!(F.H.MIX&&P&&!O.H.MIX&&P.mode==='robot'&&P.K>.97&&P.hp>0&&!P.armLost&&!P.legLost&&!P.held&&!P.thr&&!P.emb&&!P.rid&&!P.brk&&!(P.conc>0)&&!(P.climbW>0)&&/^(move|guard|hurt|atk[HSA])$/.test(P.state)&&Math.abs(P.pos.y-F.P.pos.y)<1.2&&mclip(O,'vOpen'))}
const brkOk=(F,O,d)=>brkFit(F,O)&&d<BRKM.max&&(F.P.aiBrk||(O.P.state==='guard'||O.P.psT>time)&&time-(F.P.brkT??-99)>BRKM.gap);
const quietHit=(A,T,n,x,y,z,f,re)=>{/* never the last one: he is still needed */const q=T.S.def*(A.S.atk||1),d=Math.min(n,(T.P.hp-1.6)/q);if(d<1)return false;return damage(A,T,d,f,'heavy',x,y,z,re)};
function finStart(F){const P=F.P,O=opp(F);P.pn=null;P.bk=null;if(P.mv==='hvPin'&&P.state==='atkH'){const T=O,f=fwd(T),s=F.H.HSC,U=aftU(F),A=aftOf(F),q=P.ms||1;P.pn={T,n:0};
    // the foot comes down on the leg that lies on its side: how high the armour is there
    const lat=(A.lat+.1*U)*q,z=AFP.hvPin.f*.85*U-PINM.off*s,x=-f.x*z-f.z*lat,zz=-f.z*z+f.x*lat;P.stp={T,x,z:zz,y:topAt(T,T.P.pos.x+x,T.P.pos.z+zz,.42*s,1.2)}}
  if(P.mv==='hvBreak')P.bk={T:O,on:false,x:0,z:0}}
// the highest point of the robot that lies there, over a spot of the road
function topAt(T,x,z,r,mx){let top=-1e9;T.H.root.updateMatrixWorld(true);T.H.root.traverseVisible(o=>{if(!o.isMesh||!o.geometry.attributes.position||o.material&&o.material.transparent)return;const A=o.geometry.attributes.position.array,e=o.matrixWorld.elements,n=A.length/3;for(let i=0,st=Math.max(1,n/250|0);i<n;i+=st){const u=A[i*3],v=A[i*3+1],w=A[i*3+2],y=e[1]*u+e[5]*v+e[9]*w+e[13];if(y>top&&Math.hypot(e[0]*u+e[4]*v+e[8]*w+e[12]-x,e[2]*u+e[6]*v+e[10]*w+e[14]-z)<r)top=y}});
  return top>-1e8?clamp(top-T.P.pos.y,0,mx*T.H.HSC):.7*T.H.HSC}
function finUpd(F,dt){const m=F.P.mv;return m==='hvPin'?pinUpd(F,dt):m==='hvBreak'?brkUpd(F,dt):m==='hvDrop'?dropUpd(F,dt):false}
const finEnd=F=>{const P=F.P;P.state='move';P.step=0;P.pn=P.bk=null};
// ---- the fallen one ----
function pinUpd(F,dt){const P=F.P,s=F.H.HSC,M=HMV.hvPin,p=P.pn,T=p&&p.T,t=T&&T.P,f=fwd(F),ai=!F.isPlayer;
  const u0=P.st;P.st+=dt*(ai&&P.st>M.a+.12&&P.st<PINM.slam-.1?.5:1);/* an enemy keeps his fists up long enough to be seen */const u=P.st;
  if(F.inp.a&&u>.5)P.queued=true;
  let on=p&&!p.off&&t.hp>0&&(stpLies(T)||p.n>0)&&(t.state==='down'||t.state==='getup');if(p&&!on&&!p.off){p.off=1;t.sat=null}
  if(on){const g=fwd(T),dx=t.pos.x+g.x*PINM.off*s-P.pos.x,dz=t.pos.z+g.z*PINM.off*s-P.pos.z,d=Math.hypot(dx,dz),l=Math.max(M.a-u,.03);
    P.face=lerpAng(P.face,Math.atan2(-g.x,-g.z),1-Math.exp(-20*dt));const v=u<M.a+.05?Math.min(d/l,16*s):0;P.vel.x=d>.01?dx/d*v:0;P.vel.z=d>.01?dz/d*v:0;
    if(p.n){t.state='down';t.st=Math.min(t.st,.3);t.vel.set(0,0,0);if(t.sat)t.sat.t=u-M.a}}
  else P.vel.multiplyScalar(Math.pow(.004,dt));
  if(u0<M.a&&u>=M.a){P.hitDone=true;const b=P.stp,x=b?t.pos.x+b.x:P.pos.x+f.x*s,z=b?t.pos.z+b.z:P.pos.z+f.z*s,y=(b&&on?t.pos.y+b.y:P.pos.y)+.1;
    if(on&&P.pos.distanceTo(t.pos)<1.6*s){p.n=1;quietHit(F,T,M.dmg,x,y,z,f,'stomp');t.sat={t:0,A:F};t.stN=0;hitstop=Math.max(hitstop,.05)}else if(p){p.off=1;t.sat=null}
    fxDust(x,P.gy+.05,z,3,.7);fxStones(x,P.gy,z,7,7,.11);shake=Math.max(shake,.35);try{sfx.slam()}catch(e){}}
  if(u0<PINM.slam-.13&&u>=PINM.slam-.13)try{sfx.swing()}catch(e){}
  if(u0<PINM.slam&&u>=PINM.slam){const x=P.pos.x+f.x*2.1*s,z=P.pos.z+f.z*2.1*s;if(on&&p.n){p.n=2;p.k=1;const y=t.pos.y+1.9*T.H.HSC;damage(F,T,HMV.hvSlam.dmg,f,'heavy',x,y,z,'stomp');strike(x,y,z,2*s,f.x,f.z,40,9);hitstop=Math.max(hitstop,.1);if(CB.on&&F.isPlayer)cbSlow(.35,.25)}
    hvQuake(F,x,z)}
  if(on&&p.n===2&&u>PINM.slam+.3)t.sat=null;
  if(u>=M.b&&P.queued&&pinOk(F,opp(F))&&opp(F).P.hp>0){if(p)t.sat=null;P.queued=false;P.st=0;P.hitDone=false;atkSide(F);finStart(F);P.step^=1;return true}
  if(u>=M.d){if(p&&t.sat)t.sat=null;finEnd(F)}return true}
// ---- the guard torn open ----
function brkUpd(F,dt){const P=F.P,s=F.H.HSC,M=HMV.hvBreak,b=P.bk,T=b&&b.T,t=T&&T.P,ai=!F.isPlayer;if(!b){finEnd(F);return true}
  const u0=P.st;P.st+=dt*(ai&&!b.on&&P.st<M.a?.5:1);const u=P.st;
  if(!b.on){// up to him with open hands
    const dx=t.pos.x-P.pos.x,dz=t.pos.z-P.pos.z,d=Math.hypot(dx,dz)||1;
    if(u<M.a){P.face=lerpAng(P.face,Math.atan2(dx,dz),1-Math.exp(-(ai?7:16)*dt));const g=d-BRKM.d0*s,v=clamp(g/Math.max(M.a-u,.03),-8,(ai?6:11)*s);P.vel.x=dx/d*v;P.vel.z=dz/d*v}else P.vel.multiplyScalar(Math.pow(.004,dt));
    if(u0<M.a&&u>=M.a){const f=fwd(F);if(d<(BRKM.d0+.55)*s&&(dx*f.x+dz*f.z)/d>.75&&brkFit(F,T)&&!(t.inv>0)){b.on=true;P.brkT=time;if(t.state==='guard')t.dfa=0;t.psT=0;t.brk=F;t.state='hurt';t.react='body';t.st=0;t.hurtT=9;t.kb=0;t.vel.set(0,0,0);t.vy=0;t.queued=false;t.can=t.blade=false;b.d=d/s;
        quietHit(F,T,22,t.pos.x-f.x*T.H.HSC,t.pos.y+3.6*T.H.HSC,t.pos.z-f.z*T.H.HSC,f,'body');t.st=0;t.hurtT=9;t.vel.set(0,0,0);t.kb=0;try{clank(240,0,.16);clank(170,.05,.14)}catch(e){}}
      else{b.miss=1;P.st=M.b-.12}}
    if(u>=M.d||b.miss&&P.st>=M.d)finEnd(F);return true}
  P.vel.multiplyScalar(Math.pow(.002,dt));const f=fwd(F);
  if(!b.end&&(t.brk!==F||t.hp<=0)){b.end=1;if(t.brk===F)t.brk=null;P.st=Math.max(P.st,M.b-.15)}
  if(!b.end&&u0<.42&&u>=.42)try{clank(130,0,.2);clank(95,.05,.16);bnoise(.2,.2,900,2)}catch(e){}
  if(!b.end&&u>=BRKM.hit){b.end=1;t.brk=null;t.st=0;t.hurtT=.4;const h=T.H.bn.head.getWorldPosition(_fnA).lerp(F.H.bn.head.getWorldPosition(_fnB),.35),x=h.x,y=h.y,z=h.z;/* between the two heads */P.thrT=-99;t.hvT=RAM.wall*.6;
    hitFx('none',()=>damage(F,T,M.dmg,f,'down',x,y,z,'push'));t.hvT=0;meleeSparks(x,y,z,-f.x*.4,.6,-f.z*.4,M.dmg,false,T);chips(T,x,y,z,f,4);
    hitstop=Math.max(hitstop,.11);shake=Math.max(shake,.6);try{sfx.slam();sfx.crash();clank(110,0,.24)}catch(e){}if(CB.on)cbSlow(.3,.4)}
  if(P.st>=M.d)finEnd(F);return true}
// the one he holds by the arms, every step
function brkTick(F,dt){const P=F.P,A=P.brk,a=A.P;if(a.state!=='atkH'||a.mv!=='hvBreak'||!a.bk||!a.bk.on||a.bk.T!==F||a.bk.end||P.hp<=0||P.state!=='hurt'){P.brk=null;if(P.state==='hurt'){P.st=0;P.hurtT=.35}return false}
  const s=A.H.HSC,f=fwd(A),u=a.st,k=1-Math.exp(-34*dt),d=(lerp(a.bk.d,BRKM.d1,ss(.42,.64,u))-BRKM.pull*ss(.72,BRKM.hit,u))*s,sd=-BRKM.side*s*ss(HMV.hvBreak.a,BRKM.up,u);/* a little to the left: the cannon on his right shoulder passes beside him */P.st+=dt;P.face=lerpAng(P.face,Math.atan2(-f.x,-f.z),k);P.vel.set(0,0,0);P.vy=0;P.fall=appr(P.fall,0,dt*6);
  const x=a.pos.x+f.x*d+f.z*sd,z=a.pos.z+f.z*d-f.x*sd;P.pos.x=lerp(P.pos.x,x,k);P.pos.z=lerp(P.pos.z,z,k);P.gy=groundAt(P.pos.x,P.pos.z,a.pos.y+1);P.pos.y=Math.max(P.gy,a.pos.y+BRKM.lift*s*ss(HMV.hvBreak.a+.05,BRKM.up,u));P.wasAir=false;hvTimers(P,dt);return true}
// ---- out of the air ----
function dropUpd(F,dt){const P=F.P,s=F.H.HSC,O=opp(F),ai=!F.isPlayer,c=ai?DROP.ai:DROP.coil;P.st+=dt;const u=P.st,h=P.pos.y-(P.gy||0);
  if(!P.hitDone){if(u<c){P.vel.multiplyScalar(Math.pow(.04,dt));P.vy=Math.max(P.vy,2.5);faceOpp(F,.25);/* an enemy comes down where his man was when he began to fall */if(O)P.dpx=[O.P.pos.x,O.P.pos.z,O.P.hp>0&&O.P.pos.distanceTo(P.pos)<16*s]}
    else{P.vy=Math.min(P.vy,DROP.v);const tl=h/-P.vy;if(!P.chT){if(tl>DROP.land)P.vy=DROP.v;else P.chT=u}
      const f=fwd(F);if(!ai&&O)P.dpx=[O.P.pos.x,O.P.pos.z,O.P.hp>0&&O.P.pos.distanceTo(P.pos)<16*s];const q=P.dpx,v=q&&q[2]?tl>.02?clamp((Math.hypot(q[0]-P.pos.x,q[1]-P.pos.z)-DROP.far*s)/tl,-5*s,15*s):0:6*s;P.vel.x=f.x*v;P.vel.z=f.z*v;
      if(h<.08){P.hitDone=true;P.slamT=u;P.vel.set(0,0,0);dropHit(F)}}
    if(u>3)finEnd(F)}
  else{P.vel.multiplyScalar(Math.pow(.002,dt));if(u-P.slamT>DROP.d)finEnd(F)}return true}
function dropHit(F){const P=F.P,s=F.H.HSC,f=fwd(F),M=HMV.hvDrop,gy=P.gy||0,cx=P.pos.x+f.x*1.1*s,cz=P.pos.z+f.z*1.1*s,k=F.isPlayer?1:.72;let any=false;
  for(const T of opponentsOf(F)){const t=T.P,dx=t.pos.x-cx,dz=t.pos.z-cz,d=Math.hypot(dx,dz)||1,h=T.H.HSC;if(t.hp<=0||Math.abs(t.pos.y-gy)>1.6*h||d>DROP.r[2]*s*k)continue;const dir=new V3(dx/d,0,dz/d),n=d<DROP.r[0]*s*k?0:d<DROP.r[1]*s*k?1:2;
    if(t.state==='down'){if(n===0&&damage(F,T,M.dmg*.6,dir,'heavy',t.pos.x,t.pos.y+1.5*h,t.pos.z,'stomp'))any=true;continue}
    if(n===0?damage(F,T,M.dmg,dir,'down',t.pos.x,t.pos.y+3.4*h,t.pos.z,'crush'):hitFx('none',()=>damage(F,T,n===1?74:30,dir,n===1?'down':'heavy',t.pos.x,t.pos.y+1.2*h,t.pos.z,n===1?'push':'body'))){any=true;if(n===1&&t.state==='down')t.vy=Math.max(t.vy,8)}}
  strike(cx,gy+1,cz,3.4*s,0,0,46,14);if(CB.on)cbHit(cx,gy+1,cz,2.4,f.x,f.z,40,F);
  fxWave(cx,gy+.05,cz,9);fxWave(cx,gy+.05,cz,4.5,.8);fxDust(cx,gy+.05,cz,7,.9);fxStones(cx,gy,cz,24,13,.17);
  const kn=thrNear(P.pos);hitstop=Math.max(hitstop,any?.09:.04);shake=Math.max(shake,.95*(F.isPlayer?1:kn));try{sfx.slam();sfx.crash();bnoise(.55,.5,170,1);tone(48,.6,'sine',.3,26)}catch(e){}if(any&&CB.on&&F.isPlayer)cbSlow(.35,.35)}
