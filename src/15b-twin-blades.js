// ---------- where metal really meets metal ----------
// A blow counts when its move says so, but its sparks belong to the place where the fist, the foot or the blade touches the other robot's armour. So every blow waits
// here (HITQ) and is looked at after the robots have been posed, in the very pose that is drawn: the nearest point of the enemy's own surface to the limb that strikes.
// Both arms carry a blade: each is followed on its own way through the enemy and throws sparks all along its own cut. What dies of it is cut along both lines (bisect).
const HITQ=[],TWIN={t:.16},_twA=new V3(),_twB=new V3(),_twC=new V3(),_twD=new V3(),_twI=new THREE.Matrix4();
const cutArm=F=>!!(F&&F.H.BLD&&F.H.BLD.c>.8);
// the striking edges of a robot as it is posed now, [from, to]: blades from the back of the fist to the point, fists, soles, knees
const EDGE={blade:(H,q,a,b)=>{const M=H.bn.el[q].matrixWorld;a.set(q*BAY.px,-1,0).applyMatrix4(M);b.set(q*BAY.px,BAY.tip,0).applyMatrix4(M)},
  hand:(H,q,a,b)=>{const M=H.bn.hand[q].matrixWorld;a.set(0,0,0).applyMatrix4(M);b.set(0,-.42,0).applyMatrix4(M)},
  ft:(H,q,a,b)=>{const M=H.bn.ft[q].matrixWorld;a.set(0,-.2,-.25).applyMatrix4(M);b.set(0,-.2,.65).applyMatrix4(M)},
  kn:(H,q,a,b)=>{const M=H.bn.kn[q].matrixWorld;a.set(0,.1,.2).applyMatrix4(M);b.set(0,-.2,.2).applyMatrix4(M)}};
const twinEdge=(F,q,o)=>{EDGE.blade(F.H,q,o.a,o.b);return o};
// which limbs a move strikes with
function hitLimbs(A){const P=A.P,m=P.mv;if(cutArm(A)&&/^atk[HSA]$/.test(P.state)&&!(P.state==='atkH'&&HMV[m]&&!HMV[m].arm))return['blade'];
  if(P.state==='atkH'){const M=HMV[m];return M&&M.arm?['hand']:m==='knee'?['kn']:['ft']}return P.state==='atkA'?['hand']:['hand','ft']}
// the point of T's surface nearest to the stretch a-b: {d, p on the body}. Only meshes close by are looked at, by up to 500 of their points; best: nothing farther than this matters
function bodyNear(T,a,b,best=1e9){const O={d:best,p:null},dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z,l=dx*dx+dy*dy+dz*dz||1e-9,far=(x,y,z)=>{const t=clamp(((x-a.x)*dx+(y-a.y)*dy+(z-a.z)*dz)/l,0,1);return Math.hypot(a.x+dx*t-x,a.y+dy*t-y,a.z+dz*t-z)},L=[];
  const rec=o=>{if(!o.visible)return;if(o.isMesh&&o.geometry.attributes.position&&!(o.material&&o.material.transparent)){const g=o.geometry;if(!g.boundingSphere)g.computeBoundingSphere();_twC.copy(g.boundingSphere.center).applyMatrix4(o.matrixWorld);L.push([far(_twC.x,_twC.y,_twC.z)-g.boundingSphere.radius*o.matrixWorld.getMaxScaleOnAxis(),o])}for(const c of o.children)rec(c)};
  for(const r of T.halves?T.halves.map(h=>h.grp):[T.H.root])for(const c of r.children)rec(c);L.sort((x,y)=>x[0]-y[0]);
  for(const [m,o] of L){if(m>=O.d)break;const A=o.geometry.attributes.position.array,e=o.matrixWorld.elements,n=A.length/3,st=Math.max(1,n/500|0);
    for(let i=0;i<n;i+=st){const u=A[i*3],v=A[i*3+1],w=A[i*3+2],x=e[0]*u+e[4]*v+e[8]*w+e[12],y=e[1]*u+e[5]*v+e[9]*w+e[13],z=e[2]*u+e[6]*v+e[10]*w+e[14],d=far(x,y,z);if(d<O.d){O.d=d;(O.p||(O.p=new V3())).set(x,y,z)}}}
  return O}
// have the blades passed T since the last frame? (the spinning cut strikes each enemy as a blade goes by)
function bladePass(F,T){const g=F.edg,tp=T.P.pos,R=1.25*T.H.HSC;if(!g||!g.o)return true;for(const q of[1,-1]){const e=g.n['blade'+q],o=g.o['blade'+q];if(!e||!o)continue;for(let i=1;i<=4;i++){_twA.lerpVectors(o.a,e.a,i/4);_twB.lerpVectors(o.b,e.b,i/4);const dx=_twB.x-_twA.x,dz=_twB.z-_twA.z,t=clamp(((tp.x-_twA.x)*dx+(tp.z-_twA.z)*dz)/(dx*dx+dz*dz||1),0,1);if(Math.hypot(_twA.x+dx*t-tp.x,_twA.z+dz*t-tp.z)<R)return true}}return false}
// which way, seen from A, the limb that strikes is going: 1 to A's right, -1 to the left (the flinch follows it)
function swingSide(A){const g=A.edg;let m=0,l=.12*A.H.HSC;if(g&&g.o)for(const n of hitLimbs(A))for(const q of[1,-1]){const e=g.n[n+q],o=g.o[n+q];if(!e||!o)continue;const x=e.b.x-o.b.x,z=e.b.z-o.b.z,v=Math.hypot(x,z),s=x*Math.cos(A.P.face)-z*Math.sin(A.P.face);if(v>l&&Math.abs(s)>v*.35){l=v;m=Math.sign(s)}}return m}
// where a fist or a foot touches T in the pose of the last frame (dents)
function limbTouch(A,T){const N=hitLimbs(A);if(N[0]==='blade')return null;let O={d:1.6*T.H.HSC,p:null};for(const n of N)for(const q of[1,-1]){if(!A.H.bn[n]||!A.H.bn[n][q])continue;EDGE[n](A.H,q,_twA,_twB);const r=bodyNear(T,_twA,_twB,O.d);if(r.p)O=r}return O.p}
function hitAdd(A,T,dir,amt,x,y,z){const E={A,T,dir:{x:dir.x,z:dir.z},amt,x,y,z,t:0,n:0,go:null,st:P_(A),L:hitLimbs(A),k:{}};E.cut=E.L[0]==='blade';if(HITQ.length>12)HITQ.shift();HITQ.push(E);return E}
const P_=A=>A.P.state+A.P.step;
// the edges of the last frame, so a blow's way between two frames is known
function edgeKeep(F){if(F.P.mode!=='robot'||!/^atk/.test(F.P.state)){F.edg=null;return}const N=F.edg&&F.edg.o||{},O={};for(const n of cutArm(F)?['blade','hand','ft','kn']:['hand','ft','kn'])for(const q of[1,-1]){if(!F.H.bn[n==='blade'?'el':n]||!F.H.bn[n==='blade'?'el':n][q])continue;const e=N[n+q]||{a:new V3(),b:new V3()};EDGE[n](F.H,q,e.a,e.b);O[n+q]=e}F.edg={n:O,o:F.edg?F.edg.n:null}}
// after the robots have been posed, before the picture is drawn (22)
function hitTick(dt){for(const F of FIGHTERS)edgeKeep(F);if(dt<=0)return;
  for(let i=HITQ.length-1;i>=0;i--){const E=HITQ[i];E.t+=dt;if(E.cut?cutStep(E):blowStep(E)){HITQ.splice(i,1);if(E.go)E.go()}}}
// fist, foot, knee: the limb of its kind that moves fastest is the one that strikes. It flashes when it touches, or when it comes no nearer
function blowStep(E){const g=E.A.edg,ts=E.T.H.HSC;let b=null,sp=-1;if(g&&g.n)for(const n of E.L)for(const q of[1,-1]){const e=g.n[n+q],o=g.o&&g.o[n+q];if(!e)continue;const v=o?e.b.distanceTo(o.b):0,k=E.k[n+q]=Math.max(E.k[n+q]||0,v);if(k>sp){sp=k;b=e}}
  const r=b?bodyNear(E.T,b.a,b.b,4*ts):{d:9,p:null};if(r.p&&(!E.p||r.d<E.d)){E.p=(E.p||new V3()).copy(r.p);E.d=r.d;if(r.d>.25*ts&&E.t<.06)return false}
  const p=E.p||_twC.set(E.x,E.y,E.z);meleeSparks(p.x,p.y,p.z,-E.dir.x*.5,.35,-E.dir.z*.5,E.amt,false,E.T);chips(E.T,p.x,p.y,p.z,E.dir,2);return true}
// blades: the way of each between the two frames is walked in small steps; where it is in the armour, metal sprays
function cutStep(E){const g=E.A.edg,ts=E.T.H.HSC,R=.3*ts,dead=E.t>TWIN.t||!g||!g.n||!g.n.blade1;
  for(const q of[1,-1]){const k=E.k[q]||(E.k[q]={n:0,done:false,d:1e9,p:new V3(),v:new V3()});if(k.done)continue;const e=g&&g.n&&g.n['blade'+q],o=g&&g.o&&g.o['blade'+q];let on=0,near=null,nd=1e9;
    if(e&&o){const S=clamp(Math.ceil(e.b.distanceTo(o.b)/(.55*ts)),1,8);for(let i=1;i<=S;i++){_twA.lerpVectors(o.a,e.a,i/S);_twB.lerpVectors(o.b,e.b,i/S);const r=bodyNear(E.T,_twA,_twB,Math.max(R,Math.min(k.d,3*ts)));if(!r.p)continue;_twD.subVectors(e.b,o.b);
          if(r.d<k.d&&!k.n){k.d=r.d;k.p.copy(r.p);if(_twD.lengthSq()>1e-4)k.v.copy(_twD)}
          if(r.d<R){on++;const v=_twD.lengthSq()>1e-4?_twD.normalize():_twD.set(E.dir.x,0,E.dir.z);fxSparks(r.p.x,r.p.y,r.p.z,v.x-E.dir.x*.3,v.y+.15,v.z-E.dir.z*.3,7,17,.35,.034,E.T.P.hp>0?E.T.P.vel.x*.9:0,E.T.P.hp>0?E.T.P.vel.z*.9:0);const f=r.p.x*E.dir.x+r.p.z*E.dir.z;if(f<nd){nd=f;near=r.p.clone();k.v.copy(v)}}}}
    if(near&&!k.n)cutFlash(E,k,near);
    if(on)k.n++;else if(k.n||dead){if(!k.n&&(k.d<.8*ts||q<0&&!E.hot))cutFlash(E,k,k.d<1e8?k.p:null);k.done=true;E.n++}
    if(!k.done&&(k.n>3||dead)){k.done=true;E.n++}}
  return E.n>1}
function cutFlash(E,k,p){const d=E.dir;if(!p)p=_twC.set(E.x,E.y,E.z);const v=k.v.lengthSq()>1e-6?_twA.copy(k.v).normalize():_twA.set(-d.x,.3,-d.z);k.n=k.n||0;meleeSparks(p.x,p.y,p.z,v.x-d.x*.3,v.y+.1,v.z-d.z*.3,E.amt,true,E.T);if(E.hot)try{clank(640,0,.05)}catch(e){}E.hot=1}
// the two planes of the cuts (n, d: the side n points to) and the three pieces between them: [half spaces], the way it is pushed, -1 | 0 | 1
function twinPlanes(T,f,horiz,sd){const p=T.P.pos,s=T.H.HSC,V=(x,y,z,px,py,pz)=>{const n=new V3(x,y,z).normalize();return{n,d:n.x*px+n.y*py+n.z*pz}},neg=h=>({n:h.n.clone().negate(),d:-h.d});
  if(horiz){// one blade through the chest, the other through the waist, each a little steeper than the last (sd: the side they come from)
    const P=(y,k)=>V(f.z*sd*k,1,-f.x*sd*k,p.x,p.y+y*s,p.z),U=P(3.55,.1),L=P(2.2,.2);
    return[{h:[U],k:1,n:U.n},{h:[neg(U),L],k:0,n:U.n},{h:[neg(L)],k:-1,n:L.n}]}
  // both blades from above, one down through each shoulder, closing in towards the feet: two sides with an arm and a leg each, and the wedge between them
  const x=f.z,z=-f.x,R=V(x,-.2,z,p.x+x*.72*s,p.y+4.2*s,p.z+z*.72*s),B=V(-x,-.2,-z,p.x-x*.72*s,p.y+4.2*s,p.z-z*.72*s);
  return[{h:[R],k:1,n:new V3(x,0,z)},{h:[neg(R),neg(B)],k:0,n:new V3(x,0,z)},{h:[B],k:-1,n:new V3(x,0,z)}]}
const cutRide=d=>{for(const c of d.cut)c.plane.copy(c.local).applyMatrix4(d.grp.matrixWorld)};
