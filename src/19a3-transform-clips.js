// ---------- change of shape made in Blender ----------
// tools/transform-blender animates the robot and every panel of the car, 19a2-transform-data.js holds it: P.K (0 car, 1 robot) runs through the samples.
// Bones are turns against their parent; a panel is a place in the space of the bone that carries the closed car, from its change-over ("sw") on in the
// space of the bone it belongs to on the robot. Both ends are exactly the car and the robot as they are.
let TFCX=(()=>{const DG=Math.PI/180,CL={};
// [u, x, y, z, ...] keys; smooth, never past a key
const _o=[0,0,0,0,0,0];
function trk(T,u,o){const n=T.length;if(u<=T[0][0])return cp(T[0],o);if(u>=T[n-1][0])return cp(T[n-1],o);let i=0;while(u>T[i+1][0])i++;const a=T[i],b=T[i+1],d=b[0]-a[0],x=(u-a[0])/d,x2=x*x,x3=x2*x,z=T[i-1],c=T[i+2];
  for(let k=1;k<a.length;k++){const s=(b[k]-a[k])/d;let m0=0,m1=0;if(z){const r=(a[k]-z[k])/(a[0]-z[0]);m0=r*s<=0?0:2/(1/r+1/s)}if(c){const r=(c[k]-b[k])/(c[0]-b[0]);m1=r*s<=0?0:2/(1/r+1/s)}
    o[k-1]=(2*x3-3*x2+1)*a[k]+(x3-2*x2+x)*d*m0+(3*x2-2*x3)*b[k]+(x3-x2)*d*m1}return o}
const cp=(a,o)=>{for(let k=1;k<a.length;k++)o[k-1]=a[k];return o};
const M=()=>new THREE.Matrix4(),mT=M(),mU=M(),v0=new V3(),q0=new Q4(),e0=new THREE.Euler();
const dec=(b,w)=>{const t=txU8(b),n=t.length>>1,a=new Float32Array(n);for(let i=0;i<n;i++){const x=t[2*i]|t[2*i+1]<<8;a[i]=(x>32767?x-65536:x)/5000}a.w=w;return a};
// between two samples (places run through four of them, turns through two)
function smp(a,x,p,q){const w=a.w,n=a.length/w-1,i=Math.min(n-1,Math.max(0,Math.floor(x))),f=clamp(x-i,0,1),A=i*w,B=A+w,o=w-4;
  if(p&&o){const z=Math.max(0,i-1)*w,c=Math.min(n,i+2)*w,f2=f*f,f3=f2*f;for(let k=0;k<3;k++)_o[k]=.5*(2*a[A+k]+(a[B+k]-a[z+k])*f+(2*a[z+k]-5*a[A+k]+4*a[B+k]-a[c+k])*f2+(3*a[A+k]-a[z+k]-3*a[B+k]+a[c+k])*f3);p.set(_o[0],_o[1],_o[2])}
  let d=a[A+o]*a[B+o]+a[A+o+1]*a[B+o+1]+a[A+o+2]*a[B+o+2]+a[A+o+3]*a[B+o+3];d=d<0?-1:1;q.set(a[A+o]+(a[B+o]*d-a[A+o])*f,a[A+o+1]+(a[B+o+1]*d-a[A+o+1])*f,a[A+o+2]+(a[B+o+2]*d-a[A+o+2])*f,a[A+o+3]+(a[B+o+3]*d-a[A+o+3])*f).normalize()}
const rel=new Map();// bone -> its matrix in the robot's space at this moment
const at=(b,p)=>{let m=rel.get(b);if(!m)rel.set(b,m=M());m.compose(b.position,b.quaternion,b.scale);if(p)m.premultiply(p);return m};
const load=(C,D)=>{C.n=D.n-1;C.B={};C.P={};for(const k in D.bones)C.B[k]=dec(D.bones[k],/^(hips|neck|sh.)$/.test(k)?7:4);for(const k in D.parts){const p=D.parts[k];C.P[k]=Object.assign({},p,{A:dec(p.A,7),B:dec(p.B,7)})}C.parts=C.P;for(const k in C.cut)for(const q of[k,k+'R',k+'L']){const S=C.P[q];if(S&&C.names.includes(q)){S.cut=C.cut[k];S.f=[C.cut[k]-.001,C.cut[k]]}}return C};
function body(F,H,C,u,live,lw=0){const bn=H.bn,an=H.AN,x=u*C.n,B=C.B;for(const o of H.POSB)if(o!==bn.hips)o.position.copy(o.userData.rp);
  smp(B.hips,x,bn.hips.position,bn.hips.quaternion);smp(B.waist,x,0,bn.waist.quaternion);smp(B.chest,x,0,bn.chest.quaternion);smp(B.neck,x,bn.neck.position,bn.neck.quaternion);smp(B.head,x,0,bn.head.quaternion);
  for(const s of[1,-1]){const S=s>0?'R':'L';smp(B['sh'+S],x,bn.sh[s].position,bn.sh[s].quaternion);for(const k of['el','hand','th','kn','ft'])smp(B[k+S],x,0,bn[k][s].quaternion)}
  const y=s=>at(bn.ft[s],at(bn.kn[s],at(bn.th[s],at(bn.hips)))).elements[13];
  if(live){const k=Math.max(ss(C.live[0],C.live[1],u),lw*ss(.25,.5,u));if(k>0){const w=k<1&&!(lw>0)?Math.min(y(1),y(-1)):0;for(const o of H.POSB){const a=an.get(o);o.quaternion.slerp(a?q0.setFromEuler(e0.set(a.x,a.y,a.z)):q0.set(0,0,0,1),k);if(o===bn.hips)o.position.lerp(v0.set(F.hxC||0,F.hyCur,F.hzC||0),k)}
    if(w)bn.hips.position.y+=lerp(w,.13,k)-Math.min(y(1),y(-1))}}// half way between the two poses the feet still stand on the ground
  const h=at(bn.hips),c=at(bn.chest,at(bn.waist,h));at(bn.head,at(bn.neck,c));for(const s of[1,-1]){at(bn.hand[s],at(bn.el[s],at(bn.sh[s],c)));at(bn.ft[s],at(bn.kn[s],at(bn.th[s],h)))}}
// the legs may have been set on a step or a kerb since: the panels go by where the bones really are
const sync=(H,invR)=>{for(const b of H.POSB){const m=rel.get(b);if(m)m.multiplyMatrices(invR,b.matrixWorld)}};
const own=(H,C)=>{const m=H.tcs||(H.tcs=new Map());let o=m.get(C);if(!o)m.set(C,o={ok:null,rd:null});return o};
function prep(F,H,C){const O=own(H,C),ok=O.ok=new Map(),b=n=>n==='root'?null:/[RL]$/.test(n)?H.bn[n.slice(0,-1)][n.endsWith('R')?1:-1]:H.bn[n];H.parts.forEach((p,i)=>{const S=C.P[C.names[i]];if(S)ok.set(p,{S,a:b(S.a),b:b(S.b)})})}
const m0=new THREE.Matrix4(),_p=new V3(),_s=new V3(),_q=new Q4();
function panel(F,H,C,p,u){const K=own(H,C).ok.get(p);if(!K)return false;const S=K.S,cu=S.cut||0;if(u<cu){m0.makeScale(0,0,0);p.g.matrix.copy(m0);p.g.matrixWorldNeedsUpdate=true;return true}const x=u*C.n,m=p.g.matrix,b=x<S.sw?K.a:K.b;x<S.sw?smp(S.A,x,_p,_q):smp(S.B,x-S.sw,_p,_q);
  _s.copy(p.sC);if(cu)_s.copy(p.sR);else if(S.z)_s.lerp(p.sR,ss(S.z[0],S.z[1],u));else if(u>.5)_s.copy(p.sR);m.compose(_p,_q,_s);if(b)m.premultiply(rel.get(b));p.g.matrixWorldNeedsUpdate=true;return true}
// ---- the cut pieces: no panel shrinks, it comes apart along the cuts of TFCUT and folds up; behind every piece sits its inner sheet from Blender. Both are
// there only while he changes. The paint of a piece is the car's own panel, cut once at load; a panel dented since is cut again when the change starts
function innerGeo(){if(MECH_T.t_nose)return;const z=txU8(TFIN_D.d),keep=MECH_U;TFIN_D.d='';MECH_U=SH_INFL(z,new Uint8Array(TFIN_D.n));for(const k in TFIN_T){MECH_T[k]=TFIN_T[k];mechGeo(k,false);if(!/^t_(barrel|rod)$/.test(k))mechGeo(k,true)}MECH_U=keep}
function cutGeo(e,A,n,L,M){const N=new THREE.Matrix3().getNormalMatrix(M),nm=Object.keys(A).filter(k=>!/^rb/.test(k)),Z=nm.map(k=>A[k].itemSize),S=nm.map(k=>k==='position'&&e?e.Pc:k==='normal'&&e&&e.Nc?e.Nc:A[k].array),w=Z.reduce((a,b)=>a+b,0),ip=nm.indexOf('position'),op=Z.slice(0,ip).reduce((a,b)=>a+b,0),ino=nm.indexOf('normal'),on=ino<0?-1:Z.slice(0,ino).reduce((a,b)=>a+b,0),sc=nm.map(k=>k==='normal'&&A[k].normalized&&!(e&&e.Nc)?(A[k].array instanceof Int8Array?1/127:1/32767):1),O=[],v=new V3(),ix=e?null:A._ix;
  const get=i=>{const r=new Float32Array(w);let o=0;for(let k=0;k<nm.length;k++)for(let c=0;c<Z[k];c++)r[o++]=S[k][i*Z[k]+c]*sc[k];v.set(r[op],r[op+1],r[op+2]).applyMatrix4(M);r[op]=v.x;r[op+1]=v.y;r[op+2]=v.z;if(on>=0){v.set(r[on],r[on+1],r[on+2]).applyMatrix3(N).normalize();r[on]=v.x;r[on+1]=v.y;r[on+2]=v.z}return r};
  const flip=M.determinant()<0;for(let t=0;t+2<n;t+=3){let P=[0,flip?2:1,flip?1:2].map(j=>get(ix?ix[t+j]:t+j));
    for(const [a,b,c,d] of L){const D=P.map(q=>a*q[op]+b*q[op+1]+c*q[op+2]-d);if(D.every(x=>x>=0))continue;const Q=[];for(let i=0;i<P.length;i++){const j=(i+1)%P.length,x=D[i],y=D[j];if(x>=0)Q.push(P[i]);if((x>=0)!==(y>=0)){const f=x/(x-y),r=new Float32Array(w);for(let k=0;k<w;k++)r[k]=P[i][k]+(P[j][k]-P[i][k])*f;Q.push(r)}}P=Q;if(P.length<3)break}
    for(let i=1;i+1<P.length;i++)O.push(P[0],P[i],P[i+1])}
  if(!O.length)return null;const g=new THREE.BufferGeometry();let o=0;nm.forEach((k,q)=>{const T=k==='position'||k==='normal'&&A[k].array instanceof Float32Array?Float32Array:A[k].array.constructor,m=k==='normal'&&A[k].normalized?(T===Int8Array?127:32767):1,a=new T(O.length*Z[q]);O.forEach((r,i)=>{for(let c=0;c<Z[q];c++)a[i*Z[q]+c]=r[o+c]*m});o+=Z[q];g.setAttribute(k,new THREE.BufferAttribute(a,Z[q],A[k].normalized))});g.computeBoundingSphere();return g}
// one skin of a panel cut for one piece
const skinCut=q=>{const m=q.src,g=m.geometry,A=Object.assign({},g.attributes),e=q.e&&g===q.e.G?q.e:null;if(g.index)Object.defineProperty(A,'_ix',{value:g.index.array,enumerable:false});const n=e?e.n:g.index?g.index.count:Math.min(g.attributes.position.count,g.drawRange.count);q.g=g;q.v=g.attributes.position.version;return cutGeo(e,A,n,q.L,q.M)};
function build(H,C){if(H._tfg)H.root.remove(H._tfg);const G=H._tfg=new THREE.Group(),X=H.tcp={C,N:[],R:[],S:[],i:0,on:false};H.root.add(G);innerGeo();let mm=null;H.root.traverse(o=>{if(!mm&&o.userData.mech&&o.geometry.userData.mk&&o.geometry.userData.mk[1]==='_'&&o.material.userData.mech)mm=o.material});
  const node=()=>{const n=new THREE.Group();n.matrixAutoUpdate=false;n.visible=false;G.add(n);return n},rob=new Set(H.root.userData.rob||[]),car=new Map(),inv=new THREE.Matrix4();
  H.parts.forEach((p,i)=>{car.set(C.names[i],{p,M:p.carM})});
  for(const k in TFCUT)for(const s of[1,-1]){const S=s>0?'R':'L',[pn,pl]=TFCUT[k],P=C.P[k+S];if(!P)continue;const T=car.get(pn+S)||car.get(pn),n=node(),L=pl.map(q=>[q[0]*s,q[1],q[2],q[3]]),E={n,P,p:T.p,src:pn};X.N.push(E);
    const W=(o,m)=>{if(rob.has(o))return;if(o.isMesh&&o.geometry&&!o.userData.scorch){const e=T.p.form&&T.p.form.find(x=>x.m===o),q={src:o,e,L,M:m,E,m:null},g=skinCut(q);if(g){const r=q.m=new THREE.Mesh(g,o.material);r.castShadow=o.castShadow;r.receiveShadow=o.receiveShadow;r.renderOrder=o.renderOrder;r.userData.tfp=1;n.add(r);X.S.push(q)}}for(const c of o.children){if(T.p.slide&&c===T.p.slide.g){W(c,m);continue}/* the bonnet's inner part may stand slid aside */if(c.matrixAutoUpdate)c.updateMatrix();const z=c.userData.ed0;W(c,z?M().compose(z.p,z.q,z.s).premultiply(m):M().multiplyMatrices(m,c.matrix))}};W(T.p.g,T.M);
    mechMesh('t_'+k,s<0,mm,n)}
  for(const [k,pn,t0,t1] of C.back)for(const s of[1,-1]){const T=car.get(pn+(s>0?'R':'L'))||car.get(s>0?pn:pn+'L'),n=node();mechMesh('t_'+k,s<0,mm,n);X.R.push({n,p:T.p,I:T.M.clone().invert(),t0,t1})}
  X.lk=[];for(const l of C.link)for(const s of[1,-1]){const S=s>0?'R':'L',a=node(),b=node(),e=X.N.find(E=>E.P===C.P[l.to+S]),T=car.get(l.to+S)||car.get(l.to);mechMesh('t_barrel',false,mm,a);mechMesh('t_rod',false,mm,b);X.lk.push({a,b,s,l,p:e?e.p:T.p,o:e?e.n:T.p.g,bn:l.bone})}
  return X}
// a panel dented since the last change is cut again, a few pieces a frame and only while the whole panel is out of sight
function fresh(X,u){const t=performance.now();for(;X.i<X.S.length&&performance.now()-t<3;X.i++){const q=X.S[X.i],c=X.C.cut[q.E.src];if(u>=c)return;const m=q.src,g=m.geometry;if(q.m.material!==m.material)q.m.material=m.material;if(g===q.g&&(q.e&&g===q.e.G||g.attributes.position.version===q.v))continue;const p=q.E.p;if(p.form&&p.fw)formSet(p,0);const n=skinCut(q);if(n){q.m.geometry.dispose();q.m.geometry=n}}}
const pcs=(H,C)=>H.tcp&&H.tcp.C===C?H.tcp:build(H,C);
function pieces(F,H,C,u){const X=pcs(H,C);if(!X.on){X.on=true;X.i=0}fresh(X,u);const x=u*C.n;
  for(const E of X.N){const b=C.cut[E.src],v=u<b&&!E.p.lost;E.n.visible=v;if(!v)continue;const S=E.P,B=x<S.sw?S.a:S.b;x<S.sw?smp(S.A,x,_p,_q):smp(S.B,x-S.sw,_p,_q);E.n.matrix.compose(_p,_q,_s.set(1,1,1));if(B!=='root')E.n.matrix.premultiply(rel.get(/[RL]$/.test(B)?H.bn[B.slice(0,-1)][B.endsWith('R')?1:-1]:H.bn[B]));E.n.matrixWorldNeedsUpdate=true}
  for(const E of X.R){const v=u>E.t0&&u<E.t1&&!E.p.lost;E.n.visible=v;if(v){E.n.matrix.multiplyMatrices(E.p.g.matrix,E.I);E.n.matrixWorldNeedsUpdate=true}}
  links(F,H,C,u,X)}
// rams that hold a part while it is on its way: tube on a bone, rod on the part, one slides in the other
const UP=new V3(0,1,0);
function links(F,H,C,u,X){for(const k of X.lk){const l=k.l,[t0,t1]=l.t,m=k.a,r=k.b,v=u>t0&&u<t1&&!k.p.lost;m.visible=r.visible=v;if(!v)continue;const g=Math.min(1,(u-t0)/.03,(t1-u)/.03),a=l.a,b=l.b;_p.set(a[0]*k.s,a[1],a[2]).applyMatrix4(rel.get(H.bn[k.bn]));_s.set(b[0]*k.s,b[1],b[2]).applyMatrix4(k.o.matrix);v0.subVectors(_s,_p);const d=v0.length(),w=g*l.w;_q.setFromUnitVectors(UP,v0.multiplyScalar(1/d));const y=Math.max(d/.96,Math.min(1,d/.62));r.matrix.compose(_s,_q,v0.set(w,y,w));m.matrix.compose(_p,_q,v0.set(w,y,w));m.matrixWorldNeedsUpdate=r.matrixWorldNeedsUpdate=true}}
const linksOff=H=>{const X=H.tcp;if(!X)return;X.on=false;for(const E of X.N)E.n.visible=false;for(const E of X.R)E.n.visible=false;for(const q of X.lk)q.a.visible=q.b.visible=false};
const boot=()=>{for(const k in ALL){const F=ALL[k],c=CL[F.type];if(c)pcs(F.H,c.A)}};
// the robot's back pieces come out as soon as the roof has locked, not at the very end
const kin=(F,k)=>{const C=pick(F);return C&&C.kin[k[0]]||k};
// size of the inner robot pieces: they stay small only as long as the closed panels hide them
const sz=(C,k,u)=>{const T=C.rev[k]||C.rev[k.replace(/-?1$/,'')];if(!T)return 1;return Math.max(.001,trk(T,u,_o)[0])};
const pick=F=>{const P=F.P,c=CL[F.type];return c&&P.K>0&&P.K<1&&!P.tfa?c.A:null};
CL.speed={A:load({dur:2,names:['nose','floorF','cabin','rearWin','floorM',...['R','L'].flatMap(s=>['hood','fender','wheelF','door','window','quarter','trunk','floorR','wheelR','tail'].map(n=>n+s)),'noseL'],live:[.89,1],kin:{.84:[.5,.6],.38:[.74,.82]},cut:{tail:.56,hood:.5,fender:.47,rearWin:.54},back:[['nose','nose',.001,.56],['quarter','quarter',.001,.37]],link:[{t:[.305,.57],bone:'chest',a:[.64,.86,-.16],to:'wheelF',b:[-.13,0,0],w:1.15},{t:[.305,.57],bone:'chest',a:[.64,.62,-.14],to:'wheelF',b:[-.13,-.1,0],w:.75},
    {t:[.2,.53],bone:'hips',a:[.16,.12,-.2],to:'tailA',b:[.10,.52,-2.16],w:.95},{t:[.2,.53],bone:'hips',a:[.3,-.02,-.2],to:'tailA',b:[.28,.74,-2.16],w:.75},{t:[.27,.55],bone:'chest',a:[.3,.0,-.2],to:'cabin',b:[.42,.08,-.44],w:.8},{t:[.27,.55],bone:'chest',a:[.34,.3,-.2],to:'cabin',b:[.42,.09,-.04],w:.8}],
  fx:[[.27,'hand',1,.6],[.305,'hand',-1,.6],[.35,'ft',1,.7],[.38,'ft',-1,.7],[.5,0,.5],[.57,0,.5],[.62,'ft',1,1],[.88,'ft',-1,1]],
  rev:{hips:[[0,1],[1,1]],waist:[[0,1],[1,1]],chest:[[0,.82],[.29,.83],[.37,1]],neck:[[0,.05],[.42,.05],[.48,1]],head:[[0,.05],[.42,.05],[.49,1]],sh:[[0,1],[1,1]],el:[[0,1],[1,1]],hand:[[0,1],[1,1]],th:[[0,1],[1,1]],kn:[[0,1],[1,1]],ft:[[0,1],[1,1]]}},TFDATA.speed.A)};
// how long one change takes: calm = the clip's own time, in a fight or on the move as quick as ever; chosen when the change starts
const dur=F=>{const P=F.P,c=CL[F.type];if(!c||P.tfa)return F.S.tf;if(P.K<=0||P.K>=1||F.tcM!==P.mode){F.tcM=P.mode;const up=P.mode==='robot',v=up?Math.hypot(P.vel.x,P.vel.z):Math.abs(P.carSpd||0);
    F.tcD=v<6&&(G.free||!opponentsOf(F).some(O=>O.P.hp>0&&O.P.pos.distanceTo(P.pos)<40))?c.A.dur*(up?1:.8):F.S.tf}return P.state==='move'||P.state==='guard'||P.state==='win'?F.tcD:Math.min(F.tcD,.7)};// struck in the middle of it: he closes up at once
// with hands and feet on the ground he does not slide about; the full pace is back as he comes up
const grip=F=>{const P=F.P;return CL[F.type]&&P.K<.85&&!P.tfa&&!P.wasAir?.1+.9*ss(.58,.85,P.K):1};
// what is heard and seen when a hand, a foot or a panel comes home
function fx(F,H,C,u){const a=F.prevK,P=F.P;if(a==null||a===u||Math.abs(u-a)>.2||P.hp<=0)return;const up=u>a,near=F.isPlayer||P.pos.distanceTo(FIGHTERS[0].P.pos)<30;if(!near)return;
  for(const m of C.fx){if(up?!(a<m[0]&&u>=m[0]):!(a>=m[0]&&u<m[0]))continue;
    if(!m[1]){noise(.07,.22*m[2],2600);tone(210,.07,'square',.05*m[2],120);continue}
    if(!up){if(m[2])noise(.08,.16,1500);continue}if(P.wasAir)continue;const w=m[3];
    for(const s of m[2]?[m[2]]:[1,-1]){v0.setFromMatrixPosition(H.bn[m[1]][s].matrixWorld);const y=P.pos.y;puff(v0.x,y+.15,v0.z,5+5*w,3,.45+.3*w);if(m[1]==='hand'||!m[2])burst(v0.x,y+.12,v0.z,m[2]?7:4,5,.7)}
    noise(.14+.08*w,.4*Math.min(1.2,w+.2),m[2]?900:600);tone(m[2]?85:62,.16+.08*w,'square',.1*w,38);if(F.isPlayer)shake=Math.max(shake,m[2]?.16+.12*w:.42)}
  if(!up&&a>=.035&&u<.035&&!P.wasAir){puff(P.pos.x,P.pos.y+.15,P.pos.z,7,3,.7);noise(.14,.35,800);tone(80,.16,'square',.09,40);if(F.isPlayer)shake=Math.max(shake,.2)}}
return{dur,grip,fx,sync,CL,pick,own,prep,body,panel,pieces,boot,build,linksOff,kin,sz,rel}})();
