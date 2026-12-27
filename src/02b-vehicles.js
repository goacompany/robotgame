// ---------- ordinary cars as real vehicles (V395) ----------
// An abandoned car (props with veh:true) has a weight, a low centre of mass, four wheels that roll over the ground and tyres that grip (vehTyres).
// A robot or a robot's car form meets it in vehTouch: one impulse at the point where the two bodies really touch, felt by both by their weight, so
// it slides and turns away from the blow and the one who hit it is slowed and turned too. Nothing here ever lifts a car: only a blast does (vehStrike).
const PG_V=(16<<16)|19,VH={m:.8,g:30,ax:1.4,mu:.75,roll:.06,rub:.3,yaw:1.75};// groups: ground 1, loose bodies 2, other cars 16; never a fighter's own body
const _vq=new Q4(),_va=new V3(),_vb=new V3(),_vc=new V3(),_vg={x:0,y:0,z:0,w:0};
function physVeh(p){const R=PHYS.R,K=p.K,y0=-p.ex[1],m=VH.m,S=[];
  for(const x of[-1,1])for(const z of[-1,1])S.push(R.ColliderDesc.ball(.33*K).setTranslation(x*.72*K,y0+.33*K,z*VH.ax*K));
  S.push(R.ColliderDesc.cuboid(p.hx-.03,.33*K,p.hz-.04).setTranslation(0,y0+.62*K,0),R.ColliderDesc.cuboid(.68*K,.22*K,1.05*K).setTranslation(0,y0+1.16*K,-.15*K));
  const rec=physAdd(p,'veh',{p:p.pos,q:p.q,v:p.vel,w:p.w,shapes:S,grp:PG_V,ccd:true,rad:2.6,ld:.03,ad:.5,fr:.5,rs:0,
    tune:(d,i)=>{d.setDensity(0);if(i<4)d.setFriction(0).setFrictionCombineRule(R.CoefficientCombineRule.Min);d.setRestitutionCombineRule(R.CoefficientCombineRule.Min)},
    mass:[m,{x:0,y:y0+.5*K,z:0},{x:1.7*m*K*K,y:VH.yaw*m*K*K,z:.45*m*K*K},{x:0,y:0,z:0,w:1}],
    sync(r){const t=r.rb.translation(),q=r.rb.rotation(),v=r.rb.linvel();p.pos.set(t.x,t.y,t.z);p.q.set(q.x,q.y,q.z,q.w);p.vel.set(v.x,v.y,v.z);p.m.position.copy(p.pos);p.m.quaternion.copy(p.q)}});return rec}
// velocity of the middle of the car and its turning about the upright axis, with or without the physics engine
function vehGet(p){if(p.rb&&!p.rb.dead){const v=p.rb.rb.linvel(),w=p.rb.rb.angvel();_vg.x=v.x;_vg.y=v.y;_vg.z=v.z;_vg.w=w.y}else{_vg.x=p.vel.x;_vg.y=p.vel.y;_vg.z=p.vel.z;_vg.w=p.w.y}return _vg}
function vehSet(p,x,z,wy,wake=true,y){if(p.rb&&!p.rb.dead){const b=p.rb.rb,w=b.angvel();b.setLinvel({x,y:y??b.linvel().y,z},wake);b.setAngvel({x:w.x,y:wy,z:w.z},wake)}else{p.vel.x=x;p.vel.z=z;if(y!==undefined)p.vel.y=y;p.w.y=wy}}
// tyres: each axle holds against sliding sideways; the rear wheels are locked by the handbrake, the front ones roll
function vehTyres(p,dt){const K=p.K,u=_va.set(0,1,0).applyQuaternion(p.q);if(u.y<.6)return;if(p.pos.y-p.ex[1]*u.y-groundAt(p.pos.x,p.pos.z,p.pos.y)>.25*K)return;
  const g=vehGet(p),f=_vb.set(0,0,1).applyQuaternion(p.q),l=Math.hypot(f.x,f.z)||1,fx=f.x/l,fz=f.z/l;let vf=g.x*fx+g.z*fz,vs=g.x*fz-g.z*fx,w=g.w;if(Math.abs(vf)+Math.abs(vs)+Math.abs(w)<.03)return;
  const m=VH.m,I=VH.yaw*m*K*K,a=VH.ax*K,N=m*VH.g/2*dt,me=1/(1/m+a*a/I);let sf=clamp(-(vs+w*a)*me*.8,-VH.mu*N,VH.mu*N),sr=-(vs-w*a)*me*.8,lr=-vf*m;const h=Math.hypot(sr,lr),lim=VH.mu*N;if(h>lim){sr*=lim/h;lr*=lim/h}
  vs+=(sf+sr)/m;w+=a*(sf-sr)/I;vf+=lr/m;vf+=clamp(-vf*m*.5,-VH.roll*N,VH.roll*N)/m;vehSet(p,vf*fx+vs*fz,vf*fz-vs*fx,w,false)}
// without the physics engine: the same tyres, flat on the road
function vehFree(p,dt){p.vel.y-=VH.g*dt;vehTyres(p,dt);p.pos.addScaledVector(p.vel,dt);p.q.premultiply(_vq.setFromAxisAngle(_vc.set(0,1,0),p.w.y*dt)).normalize();const gy=groundAt(p.pos.x,p.pos.z,p.pos.y+1)+p.ex[1];if(p.pos.y<gy){p.pos.y=gy;p.vel.y=0}
  const h=collide(p.pos,p.hx*1.3);if(h){const vn=p.vel.x*h.x+p.vel.z*h.z;if(vn<0){p.vel.x-=1.1*vn*h.x;p.vel.z-=1.1*vn*h.z}}p.m.position.copy(p.pos);p.m.quaternion.copy(p.q)}
// the car's outline seen from above, however it lies: half sizes along its own two directions and its height
function vehBox(p){const f=_va.set(0,0,1).applyQuaternion(p.q),up=_vb.set(0,1,0).applyQuaternion(p.q),s=_vc.set(1,0,0).applyQuaternion(p.q);let l=Math.hypot(f.x,f.z);const B=p.B||(p.B={});if(l>.3){B.fx=f.x/l;B.fz=f.z/l}else{l=Math.hypot(s.x,s.z)||1;B.fx=-s.z/l;B.fz=s.x/l}
  const e=(x,z)=>Math.abs(f.x*x+f.z*z)*p.hz+Math.abs(up.x*x+up.z*z)*p.ex[1]*.9+Math.abs(s.x*x+s.z*z)*p.hx;B.hz=e(B.fx,B.fz);B.hx=e(B.fz,-B.fx);B.hy=Math.abs(f.y)*p.hz+Math.abs(up.y)*p.ex[1]+Math.abs(s.y)*p.hx;return B}
// where two boxes on the road touch: the way of least overlap (n, from A to B), how deep, and the middle of the corners that reach into the other one
const _vt={nx:0,nz:0,d:0,x:0,z:0};
function boxTouch(ax,az,A,bx,bz,B){const dx=bx-ax,dz=bz-az;let d=1e9;for(const [x,z] of[[A.fx,A.fz],[A.fz,-A.fx],[B.fx,B.fz],[B.fz,-B.fx]]){const o=A.hz*Math.abs(A.fx*x+A.fz*z)+A.hx*Math.abs(A.fz*x-A.fx*z)+B.hz*Math.abs(B.fx*x+B.fz*z)+B.hx*Math.abs(B.fz*x-B.fx*z),q=dx*x+dz*z,p=o-Math.abs(q);if(p<=0)return null;
    if(p<d-.01){d=p;const s=q<0?-1:1;_vt.nx=x*s;_vt.nz=z*s}}
  let n=0,X=0,Z=0;for(const [px,pz,P,qx,qz,Q] of[[ax,az,A,bx,bz,B],[bx,bz,B,ax,az,A]])for(const i of[-1,1])for(const j of[-1,1]){const x=px+P.fx*P.hz*i+P.fz*P.hx*j,z=pz+P.fz*P.hz*i-P.fx*P.hx*j,u=x-qx,v=z-qz;if(Math.abs(u*Q.fx+v*Q.fz)<Q.hz+.04&&Math.abs(u*Q.fz-v*Q.fx)<Q.hx+.04){X+=x;Z+=z;n++}}
  if(n){_vt.x=X/n;_vt.z=Z/n}else{_vt.x=(ax+bx)/2;_vt.z=(az+bz)/2}_vt.d=d;return _vt}
function discTouch(ax,az,r,bx,bz,B){const u=ax-bx,v=az-bz,a=u*B.fx+v*B.fz,b=u*B.fz-v*B.fx,ca=clamp(a,-B.hz,B.hz),cb=clamp(b,-B.hx,B.hx);let ea=a-ca,eb=b-cb,l=Math.hypot(ea,eb),x=ca,y=cb;if(l>=r)return null;
  if(l>1e-4){ea/=l;eb/=l;_vt.d=r-l}else{const p=B.hz-Math.abs(a),q=B.hx-Math.abs(b);if(p<q){ea=a<0?-1:1;eb=0;x=ea*B.hz;_vt.d=r+p}else{ea=0;eb=b<0?-1:1;y=eb*B.hx;_vt.d=r+q}}
  _vt.nx=-(ea*B.fx+eb*B.fz);_vt.nz=-(ea*B.fz-eb*B.fx);_vt.x=bx+x*B.fx+y*B.fz;_vt.z=bz+x*B.fz-y*B.fx;return _vt}
const _vA={fx:0,fz:1,hx:1,hz:2};
function vehTouch(F){const P=F.P;if(P.hp<=0||P.held||P.thr||!F.H.root.visible)return false;const car=P.mode==='car',s=F.H.HSC;let any=false;
  for(const p of props){if(!p.veh)continue;const ex=p.pos.x-P.pos.x,ez=p.pos.z-P.pos.z;if(ex*ex+ez*ez>(4*s+p.hz+1)**2)continue;const B=vehBox(p);if(P.pos.y>p.pos.y+B.hy-.25||P.pos.y+(car?1.5:3.6)*s<p.pos.y-B.hy+.2)continue;let T;
    if(car){const b=F.H._fp&&F.H._fp['car'+s];_vA.fx=Math.sin(P.face);_vA.fz=Math.cos(P.face);_vA.hx=b?b.hx*.95:s;_vA.hz=b?b.hz*.98:2.3*s;T=boxTouch(P.pos.x,P.pos.z,_vA,p.pos.x,p.pos.z,B)}else T=discTouch(P.pos.x,P.pos.z,s,p.pos.x,p.pos.z,B);
    if(!T)continue;any=true;const {nx,nz,d}=T,ax=T.x-P.pos.x,az=T.z-P.pos.z,cx=T.x-p.pos.x,cz=T.z-p.pos.z,g=vehGet(p),mA=massOf(F)*(car?1:2),iA=1/mA,mC=VH.m,iC=1/mC,jA=car?1/(mA*VH.yaw*s*s):0,jC=1/(VH.yaw*mC*p.K*p.K),wA=car?P.hitW||0:0;
    let gx=g.x,gz=g.z,gw=g.w;const rx=gx+gw*cz-P.vel.x-wA*az,rz=gz-gw*cx-P.vel.z+wA*ax,vn=rx*nx+rz*nz;
    if(vn<0){const a=az*nx-ax*nz,c=cz*nx-cx*nz,j=-(1+(vn<-4?.12:0))*vn/(iA+iC+a*a*jA+c*c*jC),tx=-nz,tz=nx,at=az*tx-ax*tz,ct=cz*tx-cx*tz,jt=clamp(-(rx*tx+rz*tz)/(iA+iC+at*at*jA+ct*ct*jC),-VH.rub*j,VH.rub*j),Jx=nx*j+tx*jt,Jz=nz*j+tz*jt;
      gx+=Jx*iC;gz+=Jz*iC;gw=clamp(gw+(cz*Jx-cx*Jz)*jC,-6,6);P.vel.x-=Jx*iA;P.vel.z-=Jz*iA;if(car){P.hitW=clamp(wA-(az*Jx-ax*Jz)*jA*.6,-2.5,2.5);P.carSpd=P.vel.x*_vA.fx+P.vel.z*_vA.fz}}
    if(d>.5){const q=gx*nx+gz*nz;if(q<3){gx+=nx*(3-q);gz+=nz*(3-q)}}// one inside the other (landed on it, stood up in it): it makes room
    if(vn<0||d>.5)vehSet(p,gx,gz,gw);const o=clamp(d-.015,0,.3);P.pos.x-=nx*o;P.pos.z-=nz*o;
    // one bang for one crash; staying in touch, pushing and scraping along make none
    const I=p.hit||(p.hit=new Map()),t0=I.get(F)??-9;I.set(F,time);if(vn<-3&&(time-t0>.5||vn<-14&&time-(p.bang??-9)>.8)){p.bang=time;vehBang(F,T.x,p.pos.y-p.ex[1]*.3,T.z,nx,nz,-vn)}}
  return any}
function vehBang(F,x,y,z,nx,nz,v){const near=F.isPlayer||cbNear(x,z)<55;if(v>9){sparks2(x,y,z,-nx,.35,-nz,Math.min(34,v)|0,9,.8);burst(x,y,z,8,6,.7);if(near)sfx.crash();if(F.isPlayer)shake=Math.max(shake,Math.min(.45,.12+v*.008))}else if(near)noise(.13,.3,650)}
// a blow or a blast: it slides and turns away from where it was struck; only a big blast tips it and takes its wheels off the road for a moment
function vehStrike(r,cx,cy,cz,dx,dz,pow,up){const p=r.obj;if(time-(p.stT??-9)<.18)return false;p.stT=time;const B=vehBox(p),u=cx-p.pos.x,v=cz-p.pos.z,h=Math.hypot(u,v)||1;let bx=dx*.7-u/h*.3,bz=dz*.7-v/h*.3;if(!dx&&!dz){bx=-u/h;bz=-v/h}const l=Math.hypot(bx,bz)||1,k=Math.min(16,pow*.5);bx*=k/l;bz*=k/l;
  const a=clamp(u*B.fx+v*B.fz,-B.hz,B.hz)*.6,b=clamp(u*B.fz-v*B.fx,-B.hx,B.hx),x=a*B.fx+b*B.fz,z=a*B.fz-b*B.fx,g=vehGet(p),big=up>=10,w=clamp(g.w+(z*bx-x*bz)/(VH.yaw*p.K*p.K),-4,4);let nx=g.x+bx,nz=g.z+bz;const s=Math.hypot(nx,nz);if(s>20){nx*=20/s;nz*=20/s}
  if(big)r.vyT=time+.5;vehSet(p,nx,nz,w,true,big?Math.max(g.y,Math.min(3.4,up*.26)):undefined);if(big&&!r.dead){const q=r.rb.angvel(),t=Math.min(1.1,pow*.035)/k;r.rb.setAngvel({x:q.x+bz*t,y:w,z:q.z-bx*t},true)}return true}
// the body rocks on its springs when it is hit or skids to a stop (only drawn, a few degrees, round the ground under it): p.rk = lean about world x and z
const _vm=new Q4(),_vo=new V3();
function vehRock(p){const k=p.rk||(p.rk={x:0,z:0,vx:0,vz:0,px:0,pz:0,t:time}),dt=Math.min(.05,time-k.t);if(dt>0){k.t=time;const ax=clamp((p.vel.x-k.px)/dt,-160,160),az=clamp((p.vel.z-k.pz)/dt,-160,160);k.px=p.vel.x;k.pz=p.vel.z;
    const n=Math.ceil(dt*120);for(let i=0;i<n;i++){const h=dt/n;k.vx+=(-90*k.x-5.5*k.vx-az*.1)*h;k.vz+=(-90*k.z-5.5*k.vz+ax*.1)*h;k.x=clamp(k.x+k.vx*h,-.055,.055);k.z=clamp(k.z+k.vz*h,-.055,.055)}
    if(Math.abs(k.x)+Math.abs(k.z)+Math.abs(k.vx)+Math.abs(k.vz)<2e-3)k.x=k.z=k.vx=k.vz=0}
  return k.x||k.z?k:null}
// the grand avenue for the rigid bodies: a flat road and two walks with upright kerbs, exact, in place of the sampled ground tiles (whose kerbs were ramps)
function physRoad(){const on=CB.on&&!CB.tr;if(on===!!PHYS.road)return;if(!on){for(const c of PHYS.road)PHYS.W.removeCollider(c,false);PHYS.road=null;return}const R=PHYS.R,l=(GAV.R1-GAV.R0)/2;_vq.setFromAxisAngle(_va.set(0,1,0),GAV.a);
  PHYS.road=[[0,33.2,0],[41.75,8.75,.7],[-41.75,8.75,.7]].map(([u,h,y])=>{const [x,z]=cbP(GAV.R0+l,u);return PHYS.W.createCollider(R.ColliderDesc.cuboid(h,1.5,l).setTranslation(x,GAV.Y0+y-1.5,z).setRotation({x:_vq.x,y:_vq.y,z:_vq.z,w:_vq.w}).setCollisionGroups(PG_S).setFriction(.85))})}
