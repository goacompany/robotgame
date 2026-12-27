// ---------- Slabshot's two finishers (V405): the fallen one, the drop from a jump ----------
// `hvPin`   he treads on the legs of an enemy who lies, the trunk jerks up (P.sat, clip vSit), both fists drive it back into the road.
// `hvDrop`  attack in the air: he hangs for a moment, then comes down with his whole weight; the road throws everyone near him.
// Clips: slab_moves / vSit in tools/motion-blender/clips.py. Times on the clock of the move.
const PINM={slam:.8,off:-.12,max:3.6,ang:-.25},DROP={coil:.24,ai:.46,v:-54,land:.17,d:1.25,far:2.05,r:[2.9,4.6,6.8]};
const _fnA=new V3(),_fnB=new V3(),_fnC=new V3(),_fnD=new V3(),_fnE=new V3(),_fnP=new V3(),_fnM=new THREE.Matrix4(),_fnN=new THREE.Matrix4(),_fnQ=new Q4();
// ---- which of them ----
function pinOk(F,O){if(!F.H.MIX||!O||O.H.MIX||!stpLies(O)||O.P.legLost||O.P.held||O.P.thr||Math.abs(O.P.pos.y-F.P.pos.y)>1.5||O.wreck||O.split||!mclip(O,'vSit'))return false;const f=fwd(O),e=O.H.HSC*2.6,x=F.P.pos.x-O.P.pos.x+f.x*e,z=F.P.pos.z-O.P.pos.z+f.z*e,d=Math.hypot(x,z)||1;return (x*f.x+z*f.z)/d>PINM.ang}
const quietHit=(A,T,n,x,y,z,f,re)=>{/* never the last one: he is still needed */const q=T.S.def*(A.S.atk||1),d=Math.min(n,(T.P.hp-1.6)/q);if(d<1)return false;return damage(A,T,d,f,'heavy',x,y,z,re)};
function finStart(F){const P=F.P,O=opp(F);P.pn=null;if(P.mv==='hvPin'&&P.state==='atkH'){const T=O,f=fwd(T),s=F.H.HSC,U=aftU(F),A=aftOf(F),q=P.ms||1;P.pn={T,n:0};
    // the foot comes down on the leg that lies on its side: how high the armour is there
    const lat=(A.lat+.1*U)*q,z=AFP.hvPin.f*.85*U-PINM.off*s,x=-f.x*z-f.z*lat,zz=-f.z*z+f.x*lat;P.stp={T,x,z:zz,y:topAt(T,T.P.pos.x+x,T.P.pos.z+zz,.42*s,1.2)}}}
// the highest point of the robot that lies there, over a spot of the road
function topAt(T,x,z,r,mx){let top=-1e9;T.H.root.updateMatrixWorld(true);T.H.root.traverseVisible(o=>{if(!o.isMesh||!o.geometry.attributes.position||o.material&&o.material.transparent)return;const A=o.geometry.attributes.position.array,e=o.matrixWorld.elements,n=A.length/3;for(let i=0,st=Math.max(1,n/250|0);i<n;i+=st){const u=A[i*3],v=A[i*3+1],w=A[i*3+2],y=e[1]*u+e[5]*v+e[9]*w+e[13];if(y>top&&Math.hypot(e[0]*u+e[4]*v+e[8]*w+e[12]-x,e[2]*u+e[6]*v+e[10]*w+e[14]-z)<r)top=y}});
  return top>-1e8?clamp(top-T.P.pos.y,0,mx*T.H.HSC):.7*T.H.HSC}
function finUpd(F,dt){const m=F.P.mv;return m==='hvPin'?pinUpd(F,dt):m==='hvDrop'?dropUpd(F,dt):false}
const finEnd=F=>{const P=F.P;P.state='move';P.step=0;P.pn=null};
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
