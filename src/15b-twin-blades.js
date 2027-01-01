// ---------- where metal really meets metal ----------
// A blow counts when its move says so, but its sparks belong to the place where the fist, the foot or the blade touches the other robot's armour. So every blow waits
// here (HITQ) and is looked at after the robots have been posed, in the very pose that is drawn: the nearest point of the enemy's own surface to the limb that strikes.
// Both arms carry a blade: each is followed on its own way through the enemy and throws sparks all along its own cut. What dies of it is cut along both lines (bisect).
const HITQ=[],TWIN={t:.16},_twA=new V3(),_twB=new V3(),_twC=new V3(),_twD=new V3(),_twI=new THREE.Matrix4();
const cutArm=F=>!!(F&&F.H.BLD&&F.H.BLD.c>.8);
// the striking edges of a robot as it is posed now, [from, to]: blades from the back of the fist to the point, fists, soles, knees
const EDGE={blade:(H,q,a,b)=>{const M=H.bn.el[q].matrixWorld;a.set(q*BAY.px,-1,0).applyMatrix4(M);b.set(q*BAY.px,BAY.tip,0).applyMatrix4(M)},
  hand:(H,q,a,b)=>{const M=H.bn.hand[q].matrixWorld;a.set(0,0,0).applyMatrix4(M);b.set(0,-.42,0).applyMatrix4(M)},
  fore:(H,q,a,b)=>{const M=H.bn.el[q].matrixWorld;a.set(0,-.35,0).applyMatrix4(M);b.set(0,-1.5,0).applyMatrix4(M)},
  up:(H,q,a,b)=>{const M=H.bn.sh[q].matrixWorld;a.set(0,.1,0).applyMatrix4(M);b.set(0,-.9,0).applyMatrix4(M)},
  ft:(H,q,a,b)=>{const M=H.bn.ft[q].matrixWorld;a.set(0,-.2,-.25).applyMatrix4(M);b.set(0,-.2,.65).applyMatrix4(M)},
  kn:(H,q,a,b)=>{const M=H.bn.kn[q].matrixWorld;a.set(0,.1,.2).applyMatrix4(M);b.set(0,-.2,.2).applyMatrix4(M)}};
const twinEdge=(F,q,o)=>{EDGE.blade(F.H,q,o.a,o.b);return o};
// which limbs a move strikes with
function hitLimbs(A){const P=A.P,m=P.mv;if(cutArm(A)&&/^atk[HSAW]$/.test(P.state)&&!(P.state==='atkH'&&HMV[m]&&!HMV[m].arm))return['blade'];
  if(P.state==='atkH'){const M=HMV[m];return m==='hvPin'?[P.pn&&P.pn.n>1?'hand':'ft']:m==='hvRam'?['fore','up']:M&&M.fore?['fore']:M&&M.arm?['hand']:m==='knee'?['kn']:['ft']}return P.state==='atkA'?['hand']:['hand','ft']}
// the point of T's surface nearest to the stretch a-b: {d, p on the body}. Only meshes close by are looked at, by up to 500 of their points; best: nothing farther than this matters
function bodyNear(T,a,b,best=1e9,roots){/* roots: only these parts (his shields) */const O={d:best,p:null},dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z,l=dx*dx+dy*dy+dz*dz||1e-9,far=(x,y,z)=>{const t=clamp(((x-a.x)*dx+(y-a.y)*dy+(z-a.z)*dz)/l,0,1);return Math.hypot(a.x+dx*t-x,a.y+dy*t-y,a.z+dz*t-z)},L=[];
  const rec=o=>{if(!o.visible)return;if(o.isMesh&&o.geometry.attributes.position&&!(o.material&&o.material.transparent)){const g=o.geometry;if(!g.boundingSphere)g.computeBoundingSphere();_twC.copy(g.boundingSphere.center).applyMatrix4(o.matrixWorld);L.push([far(_twC.x,_twC.y,_twC.z)-g.boundingSphere.radius*o.matrixWorld.getMaxScaleOnAxis(),o])}for(const c of o.children)rec(c)};
  for(const r of roots||(T.halves?T.halves.map(h=>h.grp):[T.H.root]))for(const c of r.children)rec(c);L.sort((x,y)=>x[0]-y[0]);
  for(const [m,o] of L){if(m>=O.d)break;const A=o.geometry.attributes.position.array,e=o.matrixWorld.elements,n=A.length/3,st=Math.max(1,n/500|0);
    const at=(u,v,w)=>{const x=e[0]*u+e[4]*v+e[8]*w+e[12],y=e[1]*u+e[5]*v+e[9]*w+e[13],z=e[2]*u+e[6]*v+e[10]*w+e[14],d=far(x,y,z);if(d<O.d){O.d=d;(O.p||(O.p=new V3())).set(x,y,z)}};
    if(roots){const S=surfPts(o.geometry);for(let i=0;i<S.length;i+=3)at(S[i],S[i+1],S[i+2])}
    else for(let i=0;i<n;i+=st)at(A[i*3],A[i*3+1],A[i*3+2])}
  return O}
// large smooth plates have corners only at their rims: points all over their triangles, not closer together than .16 (worked out once)
const SURF=new WeakMap();
function surfPts(g){let S=SURF.get(g);if(S)return S;const A=g.attributes.position.array,I=g.index&&g.index.array,m=I?I.length:A.length/3,seen=new Set();S=[];for(let i=0;i+2<m;i+=3){const a=(I?I[i]:i)*3,b=(I?I[i+1]:i+1)*3,c=(I?I[i+2]:i+2)*3,N=clamp(Math.ceil(Math.max(Math.hypot(A[a]-A[b],A[a+1]-A[b+1],A[a+2]-A[b+2]),Math.hypot(A[c]-A[b],A[c+1]-A[b+1],A[c+2]-A[b+2]),Math.hypot(A[a]-A[c],A[a+1]-A[c+1],A[a+2]-A[c+2]))/.18),1,16);
    for(let j=0;j<=N;j++)for(let k=0;k<=N-j;k++){const p=j/N,q=k/N,r=1-p-q,x=A[a]*r+A[b]*p+A[c]*q,y=A[a+1]*r+A[b+1]*p+A[c+1]*q,z=A[a+2]*r+A[b+2]*p+A[c+2]*q,h=Math.round(x/.16)+','+Math.round(y/.16)+','+Math.round(z/.16);if(!seen.has(h)){seen.add(h);S.push(x,y,z)}}}
  SURF.set(g,S=new Float32Array(S));return S}
const shieldParts=T=>{const L=T.H.parts.filter(p=>p.def&&!p.lost&&p.g.visible).map(p=>p.g);return L.length?L:undefined};
// ---- treading on a robot that lies: the foot comes down on his body, not on the road beside it ----
// F.P.stp: whom, where on him (from his own place) and how high his armour is there. His trunk lies behind the place of his feet; whoever comes from the feet treads on a leg.
// the place on the outer face of T's shields that something at p, going the way d (level), has struck: of the plates in its line the one nearest to where it came from
const _shB=new V3();
function shieldFace(T,p,d,out){const L=shieldParts(T);if(!L)return null;const h=Math.hypot(d.x,d.z)||1,dx=d.x/h,dz=d.z/h,r=.3*T.H.HSC;let best=1e9,ok=false;for(const g of L){g.updateMatrixWorld(true);g.traverse(o=>{if(!o.isMesh||!o.geometry.attributes.position||o.material&&o.material.transparent)return;const S=surfPts(o.geometry),e=o.matrixWorld.elements;
    for(let i=0;i<S.length;i+=3){const u=S[i],v=S[i+1],w=S[i+2],x=e[0]*u+e[4]*v+e[8]*w+e[12],y=e[1]*u+e[5]*v+e[9]*w+e[13],z=e[2]*u+e[6]*v+e[10]*w+e[14],a=(x-p.x)*dx+(z-p.z)*dz,q=Math.hypot(x-p.x-a*dx,y-p.y,z-p.z-a*dz),k=q<r?a-1e3:q+a*.05;if(k<best){best=k;ok=true;out.set(x,y,z)}}})}
  return ok?out:null}
// a blow that a shield stops. Blades: each is followed on its own way until it touches the shield (or is as near as it will come), whichever of the two is there first; only then is he thrown back
function blkFlash(E,p,n){/* on the full outer face of the shield it is nearest to, not on its rim, behind it or in the slit */const T=E.T,f=fwd(T),h=T.H.HSC,t=T.P.pos,x=(p.x-t.x)*f.z-(p.z-t.z)*f.x,w=clamp(Math.abs(x),.55*h,1.75*h)*(Math.sign(x)||1)-x;_shB.set(p.x+f.z*w,clamp(p.y,t.y+2.6*h,t.y+5.7*h),p.z-f.x*w);
  const o=shieldFace(T,_shB,{x:-f.x,z:-f.z},_twD)||_twD.set(E.x,E.y,E.z);meleeSparks(o.x,o.y,o.z,-E.dir.x*.6,.35,-E.dir.z*.6,E.amt,false,T);if(n)try{clank(300,0,.08)}catch(_){}}
function blkStep(E){const g=E.A.edg,ts=E.T.H.HSC,L=shieldParts(E.T);
  if(!E.cut||!L||!g||!g.n||!g.n.blade1){let e=null,sp=-1;if(g&&g.n)for(const n of E.L)for(const j of[1,-1]){const c=g.n[n+j],o=g.o&&g.o[n+j],v=c&&o?c.b.distanceTo(o.b):0;if(c&&v>sp){sp=v;e=c}}blkFlash(E,e?e.b:E,0);if(E.bk)shieldBack(E.A,E.T,E.dir,E.bk);return true}
  const dead=E.t>TWIN.t;for(const q of[1,-1]){const k=E.k[q]||(E.k[q]={done:false,d:1e9,p:new V3()});if(k.done)continue;const e=g.n['blade'+q],o=g.o&&g.o['blade'+q]||e,d0=k.d,S=clamp(Math.ceil(e.b.distanceTo(o.b)/(.4*ts)),1,8);
    for(let i=1;i<=S&&k.d>.2*ts;i++){_twA.lerpVectors(o.a,e.a,i/S);_twB.lerpVectors(o.b,e.b,i/S);const r=bodyNear(E.T,_twA,_twB,Math.min(k.d,3*ts),L);if(r.p){k.d=r.d;k.p.copy(r.p)}}
    if(k.d<=.2*ts||dead||k.d>=d0&&d0<.8*ts){k.done=true;if(k.d<.8*ts||dead&&!E.n&&q<0){blkFlash(E,k.d<1e8?k.p:E,E.n);E.n++}}}
  if(!(E.k[1].done&&E.k[-1].done))return false;if(E.bk)shieldBack(E.A,E.T,E.dir,E.bk);return true}
// how far in front of him a robot holds his shields (0: none up, or F is not before them)
function guardFront(F,T){const P=T.P;if(P.state!=='guard'||(P.dfa||0)<.7||P.hp<=0||!T.H.DARMS.length)return 0;const f=fwd(T),dx=F.P.pos.x-P.pos.x,dz=F.P.pos.z-P.pos.z;return dx*f.x+dz*f.z>.55*Math.hypot(dx,dz)&&Math.abs(F.P.pos.y-P.pos.y)<4?3.1*T.H.HSC:0}
// nobody stands inside the shields: he comes up to them slowly enough not to be thrown back when they swing out
const sgap=(A,B)=>{const g=A.P.mode!=='robot'||B.P.mode!=='robot'?0:Math.max(guardFront(A,B),guardFront(B,A));if(!g)return 0;const d=Math.hypot(A.P.pos.x-B.P.pos.x,A.P.pos.z-B.P.pos.z);const near=F=>F.P.state==='atkH'&&HMV[F.P.mv].arm&&!cutArm(F)?.5:1.2;return Math.min(g+Math.min(near(A)*A.H.HSC,near(B)*B.H.HSC,1.2*Math.min(A.H.HSC,B.H.HSC)),d+.16)};
const guardMeets=(F,T,r)=>{const g=guardFront(F,T);return g>0&&Math.hypot(F.P.pos.x-T.P.pos.x,F.P.pos.z-T.P.pos.z)<g+r+.4*F.H.HSC};
// stopped by a shield: fist or blade springs back off it (as far as it has gone in), it does not stay stuck in it. r: how far ahead of him the limb is
const backLater=(F,T,f,r)=>{const E=HITQ.find(e=>e.A===F&&e.T===T&&e.blk&&!e.t);if(E)E.bk=r;else shieldBack(F,T,f,r)};
function shieldBack(F,T,f,r){const P=F.P,g=guardFront(F,T);if(!g)return;const n=clamp(g+r-Math.hypot(P.pos.x-T.P.pos.x,P.pos.z-T.P.pos.z),.4,4.5);P.bnc=time+.3;P.vel.set(-f.x*n*4.2,0,-f.z*n*4.2)}
const STMP={k0:.7,k1:3.4,far:1.02};
const stpLies=T=>T.P.fall>.9&&(T.P.state==='down'||T.P.state==='getup')&&T.H.root.visible;
function stompAt(F){const P=F.P;P.stp=null;if(P.mv!=='stomp'||P.state!=='atkH')return;let b=null,bd=1e9;
  for(const T of opponentsOf(F)){if(!stpLies(T)||Math.abs(T.P.pos.y-P.pos.y)>2)continue;const f=fwd(T),s=T.H.HSC,tp=T.P.pos,k=clamp(((tp.x-P.pos.x)*f.x+(tp.z-P.pos.z)*f.z)/s,STMP.k0,STMP.k1),x=-f.x*k*s,z=-f.z*k*s,d=Math.hypot(tp.x+x-P.pos.x,tp.z+z-P.pos.z);if(d<bd){bd=d;b={T,x,z,y:0}}}
  if(!b||bd>6.5*F.H.HSC)return;const T=b.T,r=.5*F.H.HSC;let top=-1e9;T.H.root.updateMatrixWorld(true);
  T.H.root.traverseVisible(o=>{if(!o.isMesh||!o.geometry.attributes.position||o.material&&o.material.transparent)return;const A=o.geometry.attributes.position.array,e=o.matrixWorld.elements,n=A.length/3;for(let i=0,st=Math.max(1,n/250|0);i<n;i+=st){const u=A[i*3],v=A[i*3+1],w=A[i*3+2],y=e[1]*u+e[5]*v+e[9]*w+e[13];if(y>top&&Math.hypot(e[0]*u+e[4]*v+e[8]*w+e[12]-T.P.pos.x-b.x,e[2]*u+e[6]*v+e[10]*w+e[14]-T.P.pos.z-b.z)<r)top=y}});
  b.y=top>-1e8?clamp(top-T.P.pos.y,0,1.9*T.H.HSC):.8*T.H.HSC;P.stp=b}
// up to him, turned so that the striking foot (which stands beside the middle of the body) is in line with the place; the foot itself: aftFoot (19d)
function stompGo(F,dt,left){const P=F.P,b=P.stp;if(!b)return false;if(!stpLies(b.T)){P.stp=null;return false}const A=aftOf(F),U=aftU(F),dx=b.T.P.pos.x+b.x-P.pos.x,dz=b.T.P.pos.z+b.z-P.pos.z,d=Math.hypot(dx,dz)||1,lat=clamp((A.lat+.1*U)/Math.max(d,U),0,.8),want=Math.hypot(STMP.far*U,A.lat);
  P.face=lerpAng(P.face,Math.atan2(dx,dz)-(P.ms||1)*Math.asin(lat),1-Math.exp(-22*dt));const v=left>0?clamp((d-want)/Math.max(left,.03),-9,15*F.H.HSC):0;P.vel.x=dx/d*v;P.vel.z=dz/d*v;return true}
const stompOn=(A,B)=>!!(A.P.stp&&A.P.stp.T===B&&A.P.state==='atkH'||B.P.stp&&B.P.stp.T===A&&B.P.state==='atkH');
// blows whose fist passes beside a target straight ahead: he turns a little so that it goes where the enemy stands [Slabshot, the others]
const TURNB={upper:[.72,.4],legHit:[-.42,0]};
function aimBlow(F){const P=F.P,t=TURNB[P.mv];stompAt(F);{const O=opp(F);if(O&&guardFront(F,O)&&P.state==='atkH'&&HMV[P.mv].arm&&!cutArm(F)){/* a fist: at one of the two shields (two blades have one each), not at the slit between them */const f=fwd(O),s=O.H.HSC,k=-(P.ms||1)*1.1*s;P.face=Math.atan2(O.P.pos.x+f.x*2*s+Math.cos(P.face)*k-P.pos.x,O.P.pos.z+f.z*2*s-Math.sin(P.face)*k-P.pos.z);return}}if(!t||P.state!=='atkH')return;P.face-=t[F.H.MIX?0:1]*(P.mv==='legHit'?P.legSide||1:P.ms||1)}
// have the blades passed T since the last frame? (the spinning cut strikes each enemy as a blade goes by)
function bladePass(F,T){const g=F.edg,tp=T.P.pos,R=1.25*T.H.HSC;if(!g||!g.o)return true;for(const q of[1,-1]){const e=g.n['blade'+q],o=g.o['blade'+q];if(!e||!o)continue;for(let i=1;i<=4;i++){_twA.lerpVectors(o.a,e.a,i/4);_twB.lerpVectors(o.b,e.b,i/4);const dx=_twB.x-_twA.x,dz=_twB.z-_twA.z,t=clamp(((tp.x-_twA.x)*dx+(tp.z-_twA.z)*dz)/(dx*dx+dz*dz||1),0,1);if(Math.hypot(_twA.x+dx*t-tp.x,_twA.z+dz*t-tp.z)<R)return true}}return false}
// which way, seen from A, the limb that strikes is going: 1 to A's right, -1 to the left (the flinch follows it)
function swingSide(A){const g=A.edg;let m=0,l=.12*A.H.HSC;if(g&&g.o)for(const n of hitLimbs(A))for(const q of[1,-1]){const e=g.n[n+q],o=g.o[n+q];if(!e||!o)continue;const x=e.b.x-o.b.x,z=e.b.z-o.b.z,v=Math.hypot(x,z),s=x*Math.cos(A.P.face)-z*Math.sin(A.P.face);if(v>l&&Math.abs(s)>v*.35){l=v;m=Math.sign(s)}}return m}
// where a fist or a foot touches T in the pose of the last frame (dents)
function limbTouch(A,T){const N=hitLimbs(A);if(N[0]==='blade')return null;let O={d:1.6*T.H.HSC,p:null};for(const n of N)for(const q of[1,-1]){{const j=n==='fore'?'el':n==='up'?'sh':n;if(!A.H.bn[j]||!A.H.bn[j][q])continue}EDGE[n](A.H,q,_twA,_twB);const r=bodyNear(T,_twA,_twB,O.d);if(r.p)O=r}return O.p}
function hitAdd(A,T,dir,amt,x,y,z){const E={A,T,dir:{x:dir.x,z:dir.z},amt,x,y,z,t:0,n:0,go:null,st:P_(A),L:hitLimbs(A),k:{}};E.cut=E.L[0]==='blade';if(HITQ.length>12)HITQ.shift();HITQ.push(E);return E}
const P_=A=>A.P.state+A.P.step;
// the edges of the last frame, so a blow's way between two frames is known
function edgeKeep(F){if(F.P.mode!=='robot'||!/^atk/.test(F.P.state)){F.edg=null;return}const N=F.edg&&F.edg.o||{},O={};for(const n of cutArm(F)?['blade','hand','ft','kn']:F.H.MIX?['hand','fore','up','ft','kn']:['hand','ft','kn'])for(const q of[1,-1]){{const j=n==='blade'||n==='fore'?'el':n==='up'?'sh':n;if(!F.H.bn[j]||!F.H.bn[j][q])continue}const e=N[n+q]||{a:new V3(),b:new V3()};EDGE[n](F.H,q,e.a,e.b);O[n+q]=e}F.edg={n:O,o:F.edg?F.edg.n:null}}
// after the robots have been posed, before the picture is drawn (22)
function hitTick(dt){for(const F of FIGHTERS)edgeKeep(F);if(dt<=0)return;
  for(let i=HITQ.length-1;i>=0;i--){const E=HITQ[i];E.t+=dt;if(E.blk?blkStep(E):E.cut?cutStep(E):blowStep(E)){HITQ.splice(i,1);if(E.go)E.go()}}}
// fist, foot, knee: the limb of its kind that moves fastest is the one that strikes. It flashes when it touches, or when it comes no nearer
function blowStep(E){const g=E.A.edg,ts=E.T.H.HSC;let b=null,sp=-1;const only=/^(stomp|upper|hvSwat|hvBack|hvPow|hvRam)$/.test(E.A.P.mv)&&E.A.P.state==='atkH'?E.A.P.ms:0;/* here the other limb is not to be mistaken for it */if(g&&g.n)for(const n of E.L)for(const q of[1,-1]){const e=g.n[n+q],o=g.o&&g.o[n+q];if(!e||only&&q!==only)continue;const v=o?e.b.distanceTo(o.b):0,k=E.k[n+q]=Math.max(E.k[n+q]||0,v);if(k>sp){sp=k;b=e}}
  const r=b?bodyNear(E.T,b.a,b.b,4*ts):{d:9,p:null};if(r.p&&(!E.p||r.d<E.d)){E.p=(E.p||new V3()).copy(r.p);E.d=r.d;if(r.d>.25*ts&&E.t<.06)return false}
  const p=E.p||_twC.set(E.x,E.y,E.z);meleeSparks(p.x,p.y,p.z,-E.dir.x*.5,.35,-E.dir.z*.5,E.amt,false,E.T);chips(E.T,p.x,p.y,p.z,E.dir,2);return true}
// blades: the way of each between the two frames is walked in small steps; where it is in the armour, metal sprays
function cutStep(E){const g=E.A.edg,ts=E.T.H.HSC,R=.3*ts,dead=E.t>TWIN.t||!g||!g.n||!g.n.blade1;
  for(const q of[1,-1]){const k=E.k[q]||(E.k[q]={n:0,done:false,d:1e9,p:new V3(),v:new V3()});if(k.done)continue;const e=g&&g.n&&g.n['blade'+q],o=g&&g.o&&g.o['blade'+q];let on=0,near=null,nd=1e9,d0=k.d;
    if(e&&o){const S=clamp(Math.ceil(e.b.distanceTo(o.b)/(.55*ts)),1,8);for(let i=1;i<=S;i++){_twA.lerpVectors(o.a,e.a,i/S);_twB.lerpVectors(o.b,e.b,i/S);const r=bodyNear(E.T,_twA,_twB,Math.max(R,Math.min(k.d,3*ts)));if(!r.p)continue;_twD.subVectors(e.b,o.b);
          if(r.d<k.d&&!k.n){k.d=r.d;k.p.copy(r.p);if(_twD.lengthSq()>1e-4)k.v.copy(_twD)}
          if(r.d<R){on++;const v=_twD.lengthSq()>1e-4?_twD.normalize():_twD.set(E.dir.x,0,E.dir.z);fxSparks(r.p.x,r.p.y,r.p.z,v.x-E.dir.x*.3,v.y+.15,v.z-E.dir.z*.3,E.st.startsWith('atkW')?1:7,17,.35,.034,E.T.P.hp>0?E.T.P.vel.x*.9:0,E.T.P.hp>0?E.T.P.vel.z*.9:0);const f=r.p.x*E.dir.x+r.p.z*E.dir.z;if(f<nd){nd=f;near=r.p.clone();k.v.copy(v)}}}}
    if(near&&!k.n)cutFlash(E,k,near);
    if(on)k.n++;else if(k.n||dead||k.d>=d0&&d0<.8*ts/* it only passed close by and is going away again */){if(!k.n&&(k.d<(.8*ts)||q<0&&!E.hot))cutFlash(E,k,k.d<1e8?k.p:null);k.done=true;E.n++}
    if(!k.done&&(k.n>3||dead)){k.done=true;E.n++}}
  return E.n>1}
function cutFlash(E,k,p){const d=E.dir;if(!p)p=_twC.set(E.x,E.y,E.z);const v=k.v.lengthSq()>1e-6?_twA.copy(k.v).normalize():_twA.set(-d.x,.3,-d.z);k.n=k.n||0;if(E.st.startsWith('atkW')){bfSpray(E,p,v);return}/* his burning blades: 12d */meleeSparks(p.x,p.y,p.z,v.x-d.x*.3,v.y+.1,v.z-d.z*.3,E.amt,true,E.T);if(E.hot)try{clank(640,0,.05)}catch(e){}E.hot=1}
// the two planes of the cuts (n, d: the side n points to) and the three pieces between them: [half spaces], the way it is pushed, -1 | 0 | 1
function twinPlanes(T,f,horiz,sd){const p=T.P.pos,s=T.H.HSC,V=(x,y,z,px,py,pz)=>{const n=new V3(x,y,z).normalize();return{n,d:n.x*px+n.y*py+n.z*pz}},neg=h=>({n:h.n.clone().negate(),d:-h.d});
  if(horiz){// one blade through the chest, the other through the waist, each a little steeper than the last (sd: the side they come from)
    const P=(y,k)=>V(f.z*sd*k,1,-f.x*sd*k,p.x,p.y+y*s,p.z),U=P(3.55,.1),L=P(2.2,.2);
    return[{h:[U],k:1,n:U.n},{h:[neg(U),L],k:0,n:U.n},{h:[neg(L)],k:-1,n:L.n}]}
  // both blades from above, one down through each shoulder, closing in towards the feet: two sides with an arm and a leg each, and the wedge between them
  const x=f.z,z=-f.x,R=V(x,-.2,z,p.x+x*.72*s,p.y+4.2*s,p.z+z*.72*s),B=V(-x,-.2,-z,p.x-x*.72*s,p.y+4.2*s,p.z-z*.72*s);
  return[{h:[R],k:1,n:new V3(x,0,z)},{h:[neg(R),neg(B)],k:0,n:new V3(x,0,z)},{h:[B],k:-1,n:new V3(x,0,z)}]}
const cutRide=d=>{for(const c of d.cut)c.plane.copy(c.local).applyMatrix4(d.grp.matrixWorld)};
