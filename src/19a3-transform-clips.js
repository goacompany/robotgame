// ---------- film-like change of shape: clips with their own body motion and a hinged way for every panel ----------
// A clip runs on P.K (0 car, 1 robot). The body is a handful of tracks: trunk, both wrists and both ankles in the robot's own space, the limbs are
// worked out from them (two bones each), so planted hands and feet stay where they are. Every panel has a host that carries it while the car is still
// closed, hinges it opens on, a way over to its place on the robot, and a hinge it locks on. Both ends are exactly the car and the robot as they are.
let TFCX=(()=>{const DG=Math.PI/180,CL={};
// [u, x, y, z, ...] keys; smooth, never past a key
const _o=[0,0,0,0,0,0];
function trk(T,u,o){const n=T.length;if(u<=T[0][0])return cp(T[0],o);if(u>=T[n-1][0])return cp(T[n-1],o);let i=0;while(u>T[i+1][0])i++;const a=T[i],b=T[i+1],d=b[0]-a[0],x=(u-a[0])/d,x2=x*x,x3=x2*x,z=T[i-1],c=T[i+2];
  for(let k=1;k<a.length;k++){const s=(b[k]-a[k])/d;let m0=0,m1=0;if(z){const r=(a[k]-z[k])/(a[0]-z[0]);m0=r*s<=0?0:2/(1/r+1/s)}if(c){const r=(c[k]-b[k])/(c[0]-b[0]);m1=r*s<=0?0:2/(1/r+1/s)}
    o[k-1]=(2*x3-3*x2+1)*a[k]+(x3-2*x2+x)*d*m0+(3*x2-2*x3)*b[k]+(x3-x2)*d*m1}return o}
const cp=(a,o)=>{for(let k=1;k<a.length;k++)o[k-1]=a[k];return o};
const M=()=>new THREE.Matrix4(),mH=M(),mC=M(),mT=M(),mU=M(),mV=M(),mW=M(),v0=new V3(),v1=new V3(),v2=new V3(),v3=new V3(),v4=new V3(),v5=new V3(),q0=new Q4(),q1=new Q4(),q2=new Q4(),q3=new Q4(),e0=new THREE.Euler(),ONE=new V3(1,1,1);
const eu=(q,x,y,z)=>q.setFromEuler(e0.set((x||0)*DG,(y||0)*DG,(z||0)*DG));
// basis with -y along d and z on the side of f
function aim(q,d,f){v3.copy(d).multiplyScalar(-1).normalize();v4.copy(f).addScaledVector(v3,-f.dot(v3));if(v4.lengthSq()<1e-8)v4.set(0,0,1).addScaledVector(v3,-v3.z);v4.normalize();v5.crossVectors(v3,v4);mT.makeBasis(v5,v3,v4);return q.setFromRotationMatrix(mT)}
// two bones: a = joint, b = target, both in the robot's space; pole = the side the middle joint stands out to. knee: +1 folds back, elbow: -1 folds forward
function limb(up,lo,PQ,a,b,pole,l0,l1,sg){v0.subVectors(b,a);const L=Math.min(l0+l1-.004,Math.max(Math.abs(l0-l1)+.02,v0.length()));v0.normalize();
  v1.copy(pole).addScaledVector(v0,-pole.dot(v0));if(v1.lengthSq()<1e-6)v1.set(0,0,sg);v1.normalize();const c=(l0*l0+L*L-l1*l1)/(2*l0*L),s=Math.sqrt(Math.max(0,1-c*c));
  v2.copy(v0).multiplyScalar(c).addScaledVector(v1,s);const f=v5.copy(v1).multiplyScalar(c).addScaledVector(v0,-s).multiplyScalar(sg).clone();aim(q0,v2,f);up.quaternion.copy(PQ).invert().multiply(q0);
  const k=Math.acos(clamp((l0*l0+l1*l1-L*L)/(2*l0*l1),-1,1));lo.quaternion.setFromAxisAngle(v3.set(1,0,0),sg*(Math.PI-k));return q1.copy(q0).multiply(lo.quaternion)}
const rel=new Map();// bone -> its matrix in the robot's space at this moment
const at=(b,p)=>{let m=rel.get(b);if(!m)rel.set(b,m=M());m.compose(b.position,b.quaternion,b.scale);if(p)m.premultiply(p);return m};
function body(F,H,C,u,live,lw=0){const bn=H.bn,an=H.AN,R=(b,T)=>{if(!T)b.quaternion.set(0,0,0,1);else{trk(T,u,_o);eu(b.quaternion,_o[0],T[0].length>2?_o[1]:0,T[0].length>3?_o[2]:0)}};
  for(const o of H.POSB)if(o!==bn.hips)o.position.copy(o.userData.rp);
  trk(C.hips,u,_o);bn.hips.position.set(0,_o[0],_o[1]);eu(bn.hips.quaternion,_o[2]);R(bn.waist,C.waist);R(bn.chest,C.chest);R(bn.neck,C.neck);R(bn.head,C.head);
  if(C.neckP){trk(C.neckP,u,_o);bn.neck.position.set(0,_o[0],_o[1])}
  const h=at(bn.hips),w=at(bn.waist,h),c=at(bn.chest,w);q2.copy(bn.hips.quaternion).multiply(bn.waist.quaternion).multiply(bn.chest.quaternion);const cq=q2.clone();
  for(const s of[1,-1]){const S=s>0?'R':'L',tr=k=>C[k+S]||C[k];
    const sh=bn.sh[s],el=bn.el[s],hd=bn.hand[s];if(C.shP){trk(C.shP,u,_o);sh.position.set(s*_o[0],_o[1],_o[2])}
    v1.copy(sh.position).applyMatrix4(c);const a=v1.clone();trk(tr('hand'),u,_o);const b=new V3(s*_o[0],_o[1],_o[2]);trk(tr('elb'),u,_o);const po=new V3(s*_o[0],_o[1],_o[2]);
    const fq=limb(sh,el,cq,a,b,po,Math.abs(el.position.y),Math.abs(hd.position.y),-1).clone();trk(tr('wr'),u,_o);// wrist: [plant 0..1, bend]: planted = fingers forward and out, palm on the ground
    eu(hd.quaternion,_o[1]);if(_o[0]>.001){const pl=_o[0];aim(q3,v2.set(s*.35,-.12,1),v0.set(0,1,0));hd.quaternion.slerp(q3.premultiply(fq.invert()),pl)}
    const th=bn.th[s],kn=bn.kn[s],ft=bn.ft[s];const j=th.position.clone().applyMatrix4(h);trk(tr('foot'),u,_o);const fb=new V3(s*_o[0],_o[1],_o[2]),fp=_o[3];trk(tr('knee'),u,_o);
    const sq=limb(th,kn,bn.hips.quaternion,j,fb,new V3(s*_o[0],_o[1],_o[2]),Math.abs(kn.position.y),Math.abs(ft.position.y),1).clone();eu(q3,fp,s*8);ft.quaternion.copy(sq.invert().multiply(q3))}
  if(live){const k=Math.max(ss(C.live[0],C.live[1],u),lw*ss(.25,.5,u));if(k>0)for(const o of H.POSB){const a=an.get(o);o.quaternion.slerp(a?q0.setFromEuler(e0.set(a.x,a.y,a.z)):q0.set(0,0,0,1),k);if(o===bn.hips)o.position.lerp(v0.set(F.hxC||0,F.hyCur,F.hzC||0),k)}
    if(k>0&&k<1&&!(lw>0)){// half way between the two poses the feet still stand on the ground
      const y=s=>{const h=at(bn.hips),t=at(bn.th[s],h),n=at(bn.kn[s],t);return at(bn.ft[s],n).elements[13]},a=Math.min(y(1),y(-1)),w=Math.min(trk(C.foot,u,_o)[1],trk(C.footL||C.foot,u,_o)[1]);bn.hips.position.y+=lerp(w,.13,k)-a}}
  at(bn.hips);at(bn.waist,rel.get(bn.hips));at(bn.chest,rel.get(bn.waist));at(bn.neck,rel.get(bn.chest));at(bn.head,rel.get(bn.neck));for(const s of[1,-1]){at(bn.sh[s],rel.get(bn.chest));at(bn.el[s],rel.get(bn.sh[s]));at(bn.hand[s],rel.get(bn.el[s]));at(bn.th[s],rel.get(bn.hips));at(bn.kn[s],rel.get(bn.th[s]));at(bn.ft[s],rel.get(bn.kn[s]))}}
// the legs may have been set on a step or a kerb since: the panels go by where the bones really are
const sync=(H,invR)=>{for(const b of H.POSB){const m=rel.get(b);if(m)m.multiplyMatrices(invR,b.matrixWorld)}};
const back=x=>{const c=1.35;x=1-x;return 1-((c+1)*x*x*x-c*x*x)};// comes home a touch too far, then sits
const ease=(a,b,u)=>{const x=clamp((u-a)/(b-a),0,1);return x*x*x*(x*(x*6-15)+10)};
const AX={x:new V3(1,0,0),y:new V3(0,1,0),z:new V3(0,0,1)};
function hinge(m,h,ax,a,s){if(!a)return m;const A=ax!=='x'?s:1;return m.multiply(mV.makeTranslation(h[0]*s,h[1],h[2])).multiply(mV.makeRotationAxis(AX[ax],a*DG*A)).multiply(mV.makeTranslation(-h[0]*s,-h[1],-h[2]))}
const bone=(H,n,s)=>{const b=H.bn[n];return b.isObject3D?b:b[s]};
const own=(H,C)=>{const m=H.tcs||(H.tcs=new Map());let o=m.get(C);if(!o)m.set(C,o={ok:null,rd:null});return o};
function prep(F,H,C){// what every host carries, in the closed car
  const O=own(H,C),ok=O.ok=new Map();body(F,H,C,0,false);for(let i=0;i<H.parts.length;i++){const p=H.parts[i],n=C.names[i],s=/L$/.test(n)?-1:1,S0=C.parts[n.replace(/[RL]$/,'')]||C.parts[n];if(!S0)continue;const S=s<0&&S0.L?{...S0,...S0.L}:S0;
    const L=(S.on||[['hips',0]]).map(([b,t])=>({b:b==='root'?null:bone(H,b,s),t}));for(const l of L)l.h=l.b?new THREE.Matrix4().copy(rel.get(l.b)).invert():new THREE.Matrix4();ok.set(p,{S,s,L})}}
const _p=new V3(),_s=new V3(),_q=new Q4(),_p2=new V3(),_s2=new V3(),_qa=new Q4(),_qb=new Q4(),_pa=new V3(),_pb=new V3(),_pc=new V3(),_pd=new V3();
function panel(F,H,C,p,u){const K=own(H,C).ok.get(p);if(!K)return false;const {S,s,L}=K,m=p.g.matrix,t=S.t;let l=L[0];
  if(u<t[1]){mW.identity();for(const o of S.open||[]){const n=o.length,sl=typeof o[1]==='number',b=sl?1:3,a=ease(o[b],o[b+1],u)-(n>b+2?ease(o[b+2],o[b+3],u):0);if(sl)mW.multiply(mV.makeTranslation(o[0][0]*a*s,o[0][1]*a,o[0][2]*a));else hinge(mW,o[0],o[1],o[2]*a,s)}
    if(S.sink){trk(S.sink,u,_o);mW.premultiply(mV.makeTranslation(_o[0]*s,_o[1],_o[2]))}
    mW.multiply(p.carM);let k=0;for(let i=1;i<L.length;i++)if(u>=L[i].t)k=i;l=L[k];mU.copy(l.h);if(l.b)mU.premultiply(rel.get(l.b));
    if(k>0){const f=ease(l.t,l.t+.06,u);if(f<1){const j=L[k-1];mT.copy(j.h);if(j.b)mT.premultiply(rel.get(j.b));mT.decompose(_p,_q,_s);mU.decompose(_p2,_qa,_s2);_p2.lerp(_p,1-f);_qa.slerp(_q,1-f);mU.compose(_p2,_qa,ONE)}}
    mU.multiply(mW)}
  const e=ease(t[0],t[1],u),B=rel.get(p.bone);
  if(e<=0){m.copy(mU);p.g.matrixWorldNeedsUpdate=true;return true}
  // his place on the robot, still standing off on its lock hinge
  const z=S.z||[t[0]+(t[1]-t[0])*.55,t[1]],sz=ss(z[0],z[1],u);_s.lerpVectors(p.sC,p.sR,sz);mW.compose(p.pR,p.qR,_s);
  if(S.lock){const k=S.lock,sl=typeof k[1]==='number',b=sl?1:3,a=clamp((u-k[b])/(k[b+1]-k[b]),0,1),w=1-back(a);if(a<1){if(sl)mT.makeTranslation(k[0][0]*w*s,k[0][1]*w,k[0][2]*w);else hinge(mT.identity(),k[0],k[1],k[2]*w,s);mW.premultiply(mT)}}
  if(e<1){mT.copy(B).invert().multiply(mU).decompose(_pa,_qa,_s2);mW.decompose(_pd,_qb,_s2);const V=S.via;
    if(V){const o=typeof V[0]==='number'?[V]:V;let a=0,pi=null,b=1,qi=_qa,q=_qb,k=0;while(k<o.length&&e>o[k][0])k++;// round the points on the way, each with its own turn
      const P=[_pa],T=[0];for(const w of o){P.push(new V3(w[1]*s,w[2],w[3]));T.push(w[0])}P.push(_pd);T.push(1);const i=k,x=(e-T[i])/(T[i+1]-T[i]),A=P[i],E=P[i+1],d=T[i+1]-T[i];
      const g=(j,out)=>j<=0||j>=P.length-1?out.set(0,0,0).addScaledVector(j<=0?P[1]:P[P.length-1],1/(j<=0?T[1]:1-T[j-1])).addScaledVector(j<=0?P[0]:P[j-1],-1/(j<=0?T[1]:1-T[j-1])):out.subVectors(P[j+1],P[j-1]).multiplyScalar(1/(T[j+1]-T[j-1]));
      g(i,_pb);g(i+1,_pc);const x2=x*x,x3=x2*x;_p.set(0,0,0).addScaledVector(A,2*x3-3*x2+1).addScaledVector(_pb,(x3-2*x2+x)*d).addScaledVector(E,3*x2-2*x3).addScaledVector(_pc,(x3-x2)*d);
      const Q=[_qa];for(const w of o){const r=new Q4();w.length>4?eu(r,w[4],w[5]*s,w[6]*s):r.copy(_qa).slerp(_qb,w[0]);Q.push(r)}Q.push(_qb);_q.copy(Q[i]).slerp(Q[i+1],x)}
    else{_p.lerpVectors(_pa,_pd,e);if(S.bump)_p.addScaledVector(_p2.set(S.bump[0]*s,S.bump[1],S.bump[2]),Math.sin(e*Math.PI));_q.copy(_qa).slerp(_qb,e)}
    mW.compose(_p,_q,_s)}
  m.multiplyMatrices(B,mW);p.g.matrixWorldNeedsUpdate=true;return true}
// arms that hold a panel on its way: a sleeve on the body and a rod out of it, only there while the panel travels
let rodG=null,rodM=null;const RY=new V3(0,1,0);
function rods(F,H,C,u){const O=own(H,C);if(!O.rd){if(!rodG){rodG=new THREE.CylinderGeometry(1,1,1,10);rodM=[new THREE.MeshStandardMaterial({color:0x2b2f36,metalness:.85,roughness:.3}),new THREE.MeshStandardMaterial({color:0xaab2bb,metalness:.95,roughness:.22})]}
    O.rd=[];for(const [p,{S,s}] of O.ok)for(const r of S.rod||[]){const g=[0,1].map(i=>{const m=new THREE.Mesh(rodG,rodM[i]);m.matrixAutoUpdate=false;m.castShadow=true;m.userData.tfr=1;H.root.add(m);return m});O.rd.push({p,S,s,b:bone(H,r[0],s),a:new V3(r[1][0]*s,r[1][1],r[1][2]),e:new V3(r[2][0]*s,r[2][1],r[2][2]).applyMatrix4(mT.copy(p.carM).invert()),r:r[3]||.05,t:r[4]||[S.t[0],S.t[1]],g})}}
  for(const q of O.rd){const on=u>q.t[0]&&u<q.t[1]&&!q.p.lost;q.g[0].visible=q.g[1].visible=on;if(!on)continue;v0.copy(q.a).applyMatrix4(rel.get(q.b));v1.copy(q.e).applyMatrix4(q.p.g.matrix);v2.subVectors(v1,v0);const L=Math.max(.001,v2.length());v2.multiplyScalar(1/L);q0.setFromUnitVectors(RY,v2);
    for(let i=0;i<2;i++){const l=i?L*.62:L*.5,m=q.g[i];v3.copy(v0).addScaledVector(v2,i?L-l/2:l/2);m.matrix.compose(v3,q0,v4.set(q.r*(i?.6:1),l,q.r*(i?.6:1)));m.matrixWorldNeedsUpdate=true}}}
const rest=H=>{if(H.tcs)for(const O of H.tcs.values())if(O.rd)for(const q of O.rd)q.g[0].visible=q.g[1].visible=false};
// size of the inner robot pieces: they stay small only as long as the closed panels hide them
const sz=(C,k,u)=>{const T=C.rev[k]||C.rev[k.replace(/-?1$/,'')];if(!T)return 1;return Math.max(.001,trk(T,u,_o)[0])};
const pick=F=>{const P=F.P,c=CL[F.type];return c&&P.K>0&&P.K<1&&!P.tfa?c.A:null};
const WING=[[[0,.228,0],.17,.29],[[.08,.03,0],.02,.08],[[.74,.93,0],'z',135.526,.03,.117]];// front wing and wheel swing up as one
const DOOR={on:[['chest']],open:[[[.82,.5,.5],'y',-70,.03,.12]],t:[.194,.288],bump:[.799,.871,-.278],lock:[[.4,.06,-.15],'z',22.094,.6,.68],rod:[['el',[.2,-.4,-.05],[.82,.5,0]]]};
CL.speed={A:{dur:2,names:['nose','floorF','cabin','rearWin','floorM',...['R','L'].flatMap(s=>['hood','fender','wheelF','door','window','quarter','trunk','floorR','wheelR','tail'].map(n=>n+s)),'noseL'],live:[.84,1],fx:[[.21,'hand',1,.6],[.24,'hand',-1,.6],[.3,'ft',1,.8],[.345,'ft',-1,.8],[.463,0,.5],[.62,0,.4],[.72,0,.6],[.772,'ft',0,1.5]],
  hips:[[0,.6,.24,90],[.05,.563,.24,90.515],[.13,.612,.24,91],[.19,.56,.24,95],[.24,.72,.2,90],[.3,1.12,.05,92],[.4,1.72,-.2,96],[.52,1.28,-.35,75],[.6,1.75,-.2,46],[.7,3.45,0,8],[.78,2.95,0,6],[.85,2.5,-.12,17],[1,3.08,0,0]],
  waist:[[0,0],[.4,0],[.52,10],[.64,-4],[.85,8],[1,0]],chest:[[0,0],[.4,-6],[.52,8],[.66,-10],[.85,6],[1,0]],
  neck:[[0,0],[.44,0],[.54,-40],[.6,-36],[.7,-8],[.85,-20],[1,0]],neckP:[[0,.4,-.02],[.5,.4,-.02],[.6,.85,-.02]],
  shP:[[0,.62,.3,0],[.09,.7,.5,0],[.17,1.2,.72,0],[.86,1.2,.72,0],[.985,1.02,.72,0]],
  hand:[[0,.66,.6,.6],[.07,.691,.739,.71],[.14,1.668,.566,1.123],[.21,1.5,.17,1.75],[.57,1.5,.17,1.75],[.66,1.6,1.6,.5],[.74,1.85,2.9,.2],[.85,1.6,2.4,.5],[1,1.4,2.75,.05]],
  handL:[[0,.66,.6,.6],[.09,.713,.62,.755],[.165,1.646,.559,1.089],[.24,1.55,.17,1.6],[.59,1.55,.17,1.6],[.68,1.65,1.7,.4],[.76,1.9,2.95,.2],[.86,1.6,2.4,.5],[1,1.4,2.75,.05]],
  elb:[[0,.3,0,-1],[.14,1,.168,-.675],[.21,1,.391,-.6],[.5,1,.2,-.8],[.7,.5,-.2,-1],[1,.2,0,-1]],wr:[[0,0,0],[.15,0,20],[.21,1,0],[.56,1,0],[.64,0,15],[1,0,0]],wrL:[[0,0,0],[.17,0,20],[.24,1,0],[.58,1,0],[.66,0,15],[1,0,0]],
  foot:[[0,.4,.35,-.4,0],[.24,.5,.3,-.5,0],[.3,.75,.13,-.55,0],[.61,.75,.13,-.55,0],[.7,.45,.75,-.1,28],[.77,.52,.13,.22,0],[1,.5,.13,0,0]],
  footL:[[0,.4,.35,-.4,0],[.27,.5,.35,-.4,0],[.345,.8,.13,-.3,0],[.61,.8,.13,-.3,0],[.7,.45,.8,.05,35],[.78,.52,.13,-.15,0],[1,.5,.13,0,0]],
  knee:[[0,.15,0,1],[.15,.2,0,1],[.29,1,.1,.7],[.54,1,.1,.7],[.64,.35,0,1],[1,.12,0,1]],
  rev:{hips:[[0,.1],[.18,.3],[.28,1]],waist:[[0,.1],[.18,.4],[.28,1]],chest:[[0,.4],[.14,.55],[.24,.7],[.31,1]],neck:[[0,.05],[.53,.05],[.59,1]],head:[[0,.05],[.47,.05],[.53,1]],sh:[[0,.05],[.09,.4],[.14,1]],el:[[0,0],[.05,0],[.08,.4],[.13,1]],hand:[[0,0],[.05,0],[.08,.3],[.13,1]],th:[[0,0],[.13,0],[.2,.6],[.24,1]],kn:[[0,0],[.2,0],[.245,.6],[.285,1]],ft:[[0,0],[.21,0],[.25,.45],[.295,1]]},
  parts:{nose:{on:[['chest']],open:[[[0,0,.2],.06,.13]],t:[.348,.463],via:[.5,.165,1.104,1.025],rod:[['chest',[.45,.9,.1],[.45,.6,2.05]]]},
    floorF:{on:[['chest']],t:[.08,.2],z:[.08,.2]},floorM:{on:[['chest']],t:[.08,.2],z:[.08,.2]},
    hood:{on:[['chest']],open:[[[-.003,.339,.086],.164,.29],[[.74,.93,0],'z',-71.845,.17,.28]],t:[.424,.466],via:[.5,.545,1.437,-.862],rod:[['chest',[.5,.9,-.3],[.5,.9,1.2],.05,[.2,.51]]]},
    fender:{on:[['chest']],open:WING,t:[.446,.574],bump:[0,.114,0],z:[.47,.55]},
    wheelF:{on:[['chest']],open:WING,t:[.6,.713],via:[.62,.45,.815,-1.245],rod:[['chest',[.5,.8,-.4],[.74,.4,1.45],.07,[.2,.72]]],L:{t:[.647,.769],via:[.563,.595,.842,-1.681],rod:[['chest',[.5,.8,-.4],[.74,.4,1.45],.07,[.2,.77]]]}},
    door:DOOR,window:Object.assign({},DOOR,{rod:0}),
    cabin:{on:[['hips']],t:[.5,.644],via:[.5,0,-.492,-1],rod:[['chest',[.35,.2,-.4],[.35,1.2,-.4]],['chest',[-.35,.2,-.4],[-.35,1.2,-.4]]]},rearWin:{on:[['hips']],t:[.525,.62],via:[.5,0,-.208,-1.05]},trunk:{on:[['hips']],open:[[[0,-.36,0],.03,.09],[[0,-.05,.6],.075,.16]],t:[.36,.6],hide:.165},
    quarter:{on:[['hips']],t:[.284,.424],bump:[.667,0,-.045],rod:[['kn',[.2,-.5,0],[.72,.6,-1]]]},wheelR:{on:[['root'],['hips',.202]],t:[.272,.442],bump:[.763,0,.399]},floorR:{on:[['hips']],t:[.34,.415],lock:[[-.094,-.659,-.197],.62,.722]},
    tail:{on:[['hips']],open:[[[0,0,-.16],.36,.43]],t:[.42,.56],z:[.43,.54]}}}};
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
return{dur,grip,fx,sync,CL,pick,own,prep,body,panel,rods,rest,sz,trk,rel}})();
