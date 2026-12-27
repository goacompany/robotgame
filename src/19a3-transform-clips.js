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
const dec=(b,w)=>{const t=txU8(b),n=t.length>>1,a=new Float32Array(n);for(let i=0;i<n;i++){const x=t[2*i]|t[2*i+1]<<8;a[i]=(x>32767?x-65536:x)/8000}a.w=w;return a};
// between two samples (places run through four of them, turns through two)
function smp(a,x,p,q){const w=a.w,n=a.length/w-1,i=Math.min(n-1,Math.max(0,Math.floor(x))),f=clamp(x-i,0,1),A=i*w,B=A+w,o=w-4;
  if(p&&o){const z=Math.max(0,i-1)*w,c=Math.min(n,i+2)*w,f2=f*f,f3=f2*f;for(let k=0;k<3;k++)_o[k]=.5*(2*a[A+k]+(a[B+k]-a[z+k])*f+(2*a[z+k]-5*a[A+k]+4*a[B+k]-a[c+k])*f2+(3*a[A+k]-a[z+k]-3*a[B+k]+a[c+k])*f3);p.set(_o[0],_o[1],_o[2])}
  let d=a[A+o]*a[B+o]+a[A+o+1]*a[B+o+1]+a[A+o+2]*a[B+o+2]+a[A+o+3]*a[B+o+3];d=d<0?-1:1;q.set(a[A+o]+(a[B+o]*d-a[A+o])*f,a[A+o+1]+(a[B+o+1]*d-a[A+o+1])*f,a[A+o+2]+(a[B+o+2]*d-a[A+o+2])*f,a[A+o+3]+(a[B+o+3]*d-a[A+o+3])*f).normalize()}
const rel=new Map();// bone -> its matrix in the robot's space at this moment
const at=(b,p)=>{let m=rel.get(b);if(!m)rel.set(b,m=M());m.compose(b.position,b.quaternion,b.scale);if(p)m.premultiply(p);return m};
const load=(C,D)=>{C.n=D.n-1;C.B={};C.P={};for(const k in D.bones)C.B[k]=dec(D.bones[k],/^(hips|neck|sh.)$/.test(k)?7:4);for(const k in D.parts){const p=D.parts[k];C.P[k]=Object.assign({},p,{A:dec(p.A,7),B:dec(p.B,7)})}C.parts=C.P;return C};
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
const _p=new V3(),_s=new V3(),_q=new Q4();
function panel(F,H,C,p,u){const K=own(H,C).ok.get(p);if(!K)return false;const S=K.S,x=u*C.n,m=p.g.matrix,b=x<S.sw?K.a:K.b;x<S.sw?smp(S.A,x,_p,_q):smp(S.B,x-S.sw,_p,_q);
  _s.copy(p.sC);if(S.z)_s.lerp(p.sR,ss(S.z[0],S.z[1],u));else if(u>.5)_s.copy(p.sR);m.compose(_p,_q,_s);if(b)m.premultiply(rel.get(b));p.g.matrixWorldNeedsUpdate=true;return true}
// a front wheel swings up on two struts from the chest until the robot's own wheel arm is there
let stG=null,stM=null;const UP=new V3(0,1,0);
function links(F,H,C,u){const O=own(H,C),L=C.link;if(!L)return;if(!O.lk){if(!stG){stG=new THREE.BoxGeometry(1,1,1);stM=new THREE.MeshStandardMaterial({color:0x31363d,metalness:.85,roughness:.38})}O.lk=[];for(const s of[1,-1])for(let i=0;i<2;i++){const m=new THREE.Mesh(stG,stM);m.matrixAutoUpdate=false;m.castShadow=true;H.root.add(m);O.lk.push([m,s,i,H.parts[C.names.indexOf('wheelF'+(s>0?'R':'L'))]])}}
  const c=rel.get(H.bn.chest);for(const [m,s,i,p] of O.lk){m.visible=u>L.t[0]&&u<L.t[1]&&!p.lost;if(!m.visible)continue;const k=Math.min(1,(u-L.t[0])/.03,(L.t[1]-u)/.03),a=L.a[i],b=L.b[i];_p.set(a[0]*s,a[1],a[2]).applyMatrix4(c);_s.set(b[0]*s,b[1],b[2]).applyMatrix4(p.g.matrix);v0.subVectors(_s,_p);const l=v0.length();_q.setFromUnitVectors(UP,v0.multiplyScalar(1/l));_p.addScaledVector(v0,l/2);m.matrix.compose(_p,_q,_s.set((i?.06:.11)*k,l,(i?.06:.09)*k));m.matrixWorldNeedsUpdate=true}}
const linksOff=H=>{if(H.tcs)for(const O of H.tcs.values())if(O.lk)for(const q of O.lk)q[0].visible=false};
// the robot's back pieces come out as soon as the roof has locked, not at the very end
const kin=(F,k)=>{const C=pick(F);return C&&C.kin[k[0]]||k};
// size of the inner robot pieces: they stay small only as long as the closed panels hide them
const sz=(C,k,u)=>{const T=C.rev[k]||C.rev[k.replace(/-?1$/,'')];if(!T)return 1;return Math.max(.001,trk(T,u,_o)[0])};
const pick=F=>{const P=F.P,c=CL[F.type];return c&&P.K>0&&P.K<1&&!P.tfa?c.A:null};
CL.speed={A:load({dur:2,names:['nose','floorF','cabin','rearWin','floorM',...['R','L'].flatMap(s=>['hood','fender','wheelF','door','window','quarter','trunk','floorR','wheelR','tail'].map(n=>n+s)),'noseL'],live:[.89,1],kin:{.84:[.5,.6],.38:[.74,.82]},link:{t:[.305,.57],a:[[.64,.86,-.16],[.64,.62,-.14]],b:[[-.13,0,0],[-.13,-.1,0]]},
  fx:[[.27,'hand',1,.6],[.305,'hand',-1,.6],[.35,'ft',1,.7],[.38,'ft',-1,.7],[.5,0,.5],[.57,0,.5],[.62,'ft',1,1],[.88,'ft',-1,1]],
  rev:{hips:[[0,.1],[.2,.3],[.32,1]],waist:[[0,.1],[.2,.4],[.32,1]],chest:[[0,.4],[.14,.55],[.24,.7],[.38,1]],neck:[[0,.05],[.42,.05],[.48,1]],head:[[0,.05],[.42,.05],[.49,1]],sh:[[0,.05],[.06,.3],[.12,1]],el:[[0,.05],[.04,.3],[.09,1]],hand:[[0,0],[.09,.05],[.16,1]],th:[[0,0],[.18,0],[.27,.6],[.38,1]],kn:[[0,0],[.22,0],[.31,.6],[.37,1]],ft:[[0,0],[.24,0],[.32,.45],[.38,1]]}},TFDATA.speed.A)};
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
return{dur,grip,fx,sync,CL,pick,own,prep,body,panel,links,linksOff,kin,sz,rel}})();
