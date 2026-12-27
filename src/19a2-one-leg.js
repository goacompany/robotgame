// ---------- a robot that has lost one leg: down on the good knee and the open hand of the empty side (V378; Blender clips leg*, tools/motion-blender/legless.py) ----------
// the clips have the right leg gone; the left is the mirror image. Without the arm of that side he hops as before (19).
const LEG1={off:1.5,held:1.15,hit:.44,up:[.35,.95],st:['move','hurt','atkH','win']};
function legArm(F){const P=F.P;return P.legLost===1&&P.mode==='robot'&&!limbState(F)['arm'+(P.legSide||1)].cut}
function legOne(F,air){const P=F.P;return F.l1=legArm(F)&&P.K>.97&&P.hp>0&&!F.wreck&&!air&&!(P.climbW>0)&&!(P.mant>0)&&LEG1.st.includes(P.state)&&!!mclip(F,'legIdle')}
// the cut: whatever he was doing, he goes down (called by sever, before the blow has set his state)
function legFall(T){T.P.lgT=0;T.P.lgH=0}
// until he has caught himself he can do nothing else
function legTick(F,dt){const P=F.P;if(P.lgT==null)return;if(P.legLost!==1){P.lgT=null;return}if(P.state==='down'||P.state==='getup'||P.state==='held'){P.lgT=LEG1.off;return}
  if(P.lgT<LEG1.off)P.lgT+=dt;if(P.lgT<LEG1.held&&P.hp>0&&P.K>.97&&legArm(F)&&(P.state==='move'||P.state==='hurt')){if(P.state==='move'){P.state='hurt';P.st=0;P.react=null}P.hurtT=Math.max(P.hurtT||0,P.st+.06)}}
const _lgV=new V3();
function legDust(F,big){const P=F.P,s=P.legSide||1,h=F.H.bn.hand[s];if(!h||F.H.root.visible===false)return;h.getWorldPosition(_lgV);const y=(P.gy||0)+.12;
  if(big){puff(_lgV.x,y+.2,_lgV.z,9,6,1.1);puff(P.pos.x,y+.2,P.pos.z,8,7,1.1);fxSparks(_lgV.x,y,_lgV.z,0,1,0,16,7,1.1,.03);fxStones(_lgV.x,y,_lgV.z,6,6,.09);if(F.isPlayer||F.P.pos.distanceTo(FIGHTERS[0].P.pos)<40)shake=Math.max(shake,.4);try{sfx.slam()}catch(e){}}
  else{puff(_lgV.x,y,_lgV.z,2,3,.6);fxSparks(_lgV.x,y,_lgV.z,0,1,0,3,4,.9,.022);if(F.isPlayer||F.P.pos.distanceTo(FIGHTERS[0].P.pos)<25)sfx.step(true)}}
function legPose(F,use,spd,dt){const P=F.P,m=(P.legSide||1)<0;P.wob=0;
  if(P.state==='atkH'&&P.mv==='legHit'){use('legHit',P.st,m);return}
  if(P.lgT!=null&&P.lgT<LEG1.off){use('legOff',P.lgT,m);if(!P.lgH&&P.lgT>LEG1.hit){P.lgH=1;legDust(F,true)}return}
  if(P.state==='hurt'){use('legHurt',P.st/Math.max(.2,P.hurtT||.3)*.5,m);return}
  if(spd>.6&&P.state==='move'){const c=mclip(F,'legMove'),a=P.lgc||0;let d=spd/(c.stride*(F.H.root.scale.x||1));d=Math.max(d,.45)*dt;P.lgc=((a+(F.back?-d:d))%1+1)%1;if(Math.abs(P.lgc-a)>.5)legDust(F,false);use('legMove',P.lgc*c.dur,m);return}
  P.lgc=0;use('legIdle',time+(F.idleO||0),m)}
// ---- the open hand on the ground (V409): the palm down, the fingers ahead and a little outwards, whatever the arm does; lifted off, it hangs from the wrist again
const _lpQ=new Q4(),_lpR=new Q4(),_lpX=new V3(),_lpY=new V3(),_lpZ=new V3(),_lpM=new THREE.Matrix4(),PALM={p:.3,y:.3,max:1.85};
function palmDown(F,s,w){const bn=F.H.bn,h=bn.hand[s];if(!h||!(w>0))return;const a=F.H.root.rotation.y+s*PALM.y,c=Math.cos(PALM.p);
  _lpY.set(-Math.sin(a)*c,Math.sin(PALM.p),-Math.cos(a)*c);/* fingers point along -y */_lpX.set(0,s,0).addScaledVector(_lpY,-s*_lpY.y).normalize();_lpZ.crossVectors(_lpX,_lpY);
  _lpQ.setFromRotationMatrix(_lpM.makeBasis(_lpX,_lpY,_lpZ));bn.el[s].getWorldQuaternion(_lpR).invert();_lpQ.premultiply(_lpR);_lpR.identity().rotateTowards(_lpQ,PALM.max);h.quaternion.identity().slerp(_lpR,w);h.updateMatrixWorld(true)}
const palmW=(F,s)=>{const h=F.H.bn.hand[s];h.getWorldPosition(_lgV);return 1-ss(.42,1,(_lgV.y-F.H.root.position.y)/F.H.root.scale.y)};
// his weight lies on the hand and the knee: the arm bends or the trunk comes down until the palm is on the ground, nothing goes under it
const _l1M=new THREE.Matrix4(),_l1V=new V3(),_l1W=new V3();
function legPlant(F,invR){const P=F.P,H=F.H,bn=H.bn,s=P.legSide||1;ankClamp(H);const L=H._l1L||(H._l1L={}),fi=L[s]||(L[s]=gcList(bn.hands[s].O)),pw=palmW(F,s),ft=L['f'+s]||(L['f'+s]=gcList(bn.ft[-s]));
  const shift=d=>{_l1V.setFromMatrixPosition(bn.hips.matrixWorld);_l1M.copy(invR).invert();_l1W.set(0,d,0).applyMatrix4(_l1M).sub(_lgV.setFromMatrixPosition(_l1M));bn.hips.position.copy(bn.hips.parent.worldToLocal(_l1V.add(_l1W)));bn.hips.updateMatrixWorld(true)};
  const a=gcLow(ft,null,invR,null);if(a<-.002)shift(Math.min(.3,-a));palmDown(F,s,pw);
  const y=gcLow(fi,null,invR,null),pl=P.state!=='atkH'&&!(P.lgT!=null&&P.lgT<LEG1.hit)&&y<.14;
  if(y<-.004||pl&&y>.004){// bend (or stretch) the elbow: the lever is what lies between elbow and shoulder
    let k=0,g=y;for(let it=0;it<5&&Math.abs(g)>.004;it++){const e=bn.el[s].rotation.x,h=.06;bn.el[s].rotation.x=e-h;bn.el[s].updateMatrixWorld(true);palmDown(F,s,pw);const g2=gcLow(fi,null,invR,null),sl=(g2-g)/-h;let d=Math.abs(sl)>.05?-g/sl:0;d=clamp(d,-.22,.22);const q=clamp(e+d,H.MIX?-1.5:-1.6,0);bn.el[s].rotation.x=q;bn.el[s].updateMatrixWorld(true);palmDown(F,s,pw);g=gcLow(fi,null,invR,null);if(Math.abs(q-e)<1e-4)break}}}
// getting up on one leg: he comes up out of the lying position low down, nothing of the leg and the arm he leans on goes under the ground
function legRise(F,invR){const P=F.P,H=F.H,bn=H.bn,s=P.legSide||1,L=H._l1L||(H._l1L={}),k=L['k'+s]||(L['k'+s]=[...gcList(bn.kn[-s]),...gcList(bn.el[s])]);_l1M.makeTranslation(0,-(P.gy||0),0);const y=gcLow(k,null,_l1M,null);if(y<0&&y>-6){H.root.position.y-=y;H.root.updateMatrixWorld(true);invR.copy(H.root.matrixWorld).invert()}}

// ---------- knocked back on his feet (V409, clip 'skid'): P.skd is set by damage (11); the feet plough over the road ----------
const SKD={dur:.52,up:.2,t0:.05,t1:.16};
const skdT=P=>{const e=Math.max(P.hurtT-SKD.up,.12);return P.st<e?Math.min(P.st,.45):.45+(P.st-e)/SKD.up*.3};
function skidPose(F){const P=F.P;return msample(mclip(F,'skid'),skdT(P),(P.reactS||1)<0,_mB)}
const _skV=new V3();
function ploughFx(F,dt){const P=F.P,v=Math.hypot(P.vel.x,P.vel.z);if(v<3||P.wasAir||!F.H.root.visible)return;P.plw=(P.plw||0)+v*dt;if(P.plw<1.1)return;P.plw=0;const x=-P.vel.x/v,z=-P.vel.z/v,g=(P.gy||0)+.12,bn=F.H.bn;
  for(const b of[bn.ft[1],bn.ft[-1]]){b.getWorldPosition(_skV);if(_skV.y>g+.75*F.H.HSC)continue;sparks2(_skV.x,g,_skV.z,x*.5,.45,z*.5,6,8,.7);if(Math.random()<.5)fxDust(_skV.x,g,_skV.z,1.7,.4)}}
