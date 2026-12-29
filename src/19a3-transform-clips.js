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
const M=()=>new THREE.Matrix4(),mT=M(),mU=M(),_1=new V3(1,1,1),_p=new V3(),_s=new V3(),_q=new Q4(),v0=new V3(),q0=new Q4(),e0=new THREE.Euler();
// the tracks: see mkjs.py
const[TFDATA,raw]=(()=>{const z=txU8(TFRAW.d);TFRAW.d='';return tfUnpack(z,TFRAW.j,TFRAW.k,TFRAW.n)})();
const DEC=new Map(),dec=(t,w)=>{let a=DEC.get(t[0]);if(!a)DEC.set(t[0],a=dec0(t,w));return a},dec0=([at,n,ref],w)=>{
  const a=new Float32Array(n*w);for(let k=0;k<w;k++){let v=0;for(let i=0;i<n;i++){v+=raw[at+k*n+i];a[i*w+k]=v/5000}}if(ref!==undefined){const r=dec([ref,n],w);for(let i=0;i<a.length;i++)a[i]+=r[i]}/* the difference to a track of the first way */a.w=w;return a};
// between two samples (places run through four of them, turns through two)
function smp(a,x,p,q){const w=a.w,n=a.length/w-1,i=Math.min(n-1,Math.max(0,Math.floor(x))),f=clamp(x-i,0,1),A=i*w,B=A+w,o=w-4;
  if(p&&o){const z=Math.max(0,i-1)*w,c=Math.min(n,i+2)*w,f2=f*f,f3=f2*f;for(let k=0;k<3;k++)_o[k]=.5*(2*a[A+k]+(a[B+k]-a[z+k])*f+(2*a[z+k]-5*a[A+k]+4*a[B+k]-a[c+k])*f2+(3*a[A+k]-a[z+k]-3*a[B+k]+a[c+k])*f3);p.set(_o[0],_o[1],_o[2])}
  let d=a[A+o]*a[B+o]+a[A+o+1]*a[B+o+1]+a[A+o+2]*a[B+o+2]+a[A+o+3]*a[B+o+3];d=d<0?-1:1;q.set(a[A+o]+(a[B+o]*d-a[A+o])*f,a[A+o+1]+(a[B+o+1]*d-a[A+o+1])*f,a[A+o+2]+(a[B+o+2]*d-a[A+o+2])*f,a[A+o+3]+(a[B+o+3]*d-a[A+o+3])*f).normalize()}
const rel=new Map();// bone -> its matrix in the robot's space at this moment
const at=(b,p)=>{let m=rel.get(b);if(!m)rel.set(b,m=M());m.compose(b.position,b.quaternion,b.scale);if(p)m.premultiply(p);return m};
// c: small steps aside that keep the parts clear of each other
const add=(a,c)=>{if(!c)return a;const b=dec(c,3),o=a.slice();o.w=a.w;for(let i=0,n=b.length/3;i<n;i++)for(let k=0;k<3;k++)o[i*a.w+k]+=b[i*3+k];return o};
const load=(C,D)=>{C.n=D.n-1;C.B={};C.P={};for(const k in D.bones)C.B[k]=add(dec(D.bones[k],/^(hips|neck|sh.|truck|cab|rear)$/.test(k)?7:4),D.c&&D.c[k]);C.G=Object.keys(C.B).filter(k=>/^(truck|cab|rear)$/.test(k));for(const k in D.parts){const p=D.parts[k];C.P[k]=Object.assign({},C.of&&C.of.P[k],{cut:0},p,{A:add(dec(p.A,7),p.cA),B:add(dec(p.B,7),p.cB)});if(!C.P[k].cut)delete C.P[k].cut}C.parts=C.P;C.F=D.f?dec(D.f,7):null;C.up=D.l;C.len=C.of?C.of.len:D.len;C.cuts=C.of?C.of.cuts:D.cuts||TFCUT;for(const k in C.cut)for(const q of[k,k+'R',k+'L']){const S=C.P[q];if(S&&C.names.includes(q)){S.cut=C.cut[k];S.f=[C.cut[k]-.001,C.cut[k]]}}return C};
function body(F,H,C,u,live,lw=0){const bn=H.bn,an=H.AN,x=u*C.n,B=C.B;for(const g of C.G){smp(B[g],x,_p,_q);let m=rel.get(g);if(!m)rel.set(g,m=M());m.compose(_p,_q,_1)}for(const o of H.POSB)if(o!==bn.hips)o.position.copy(o.userData.rp);
  smp(B.hips,x,bn.hips.position,bn.hips.quaternion);smp(B.waist,x,0,bn.waist.quaternion);smp(B.chest,x,0,bn.chest.quaternion);smp(B.neck,x,bn.neck.position,bn.neck.quaternion);smp(B.head,x,0,bn.head.quaternion);
  for(const s of[1,-1]){const S=s>0?'R':'L';smp(B['sh'+S],x,bn.sh[s].position,bn.sh[s].quaternion);for(const k of['el','hand','th','kn','ft'])smp(B[k+S],x,0,bn[k][s].quaternion);if(C.len)for(const k in C.len){const L=C.len[k],i=Math.min(C.n-1,x|0);bn[k][s].position.multiplyScalar(lerp(L[i],L[i+1],x-i))}/* limbs that slide out of themselves */}
  const y=s=>at(bn.ft[s],at(bn.kn[s],at(bn.th[s],at(bn.hips)))).elements[13];
  if(live){const k=Math.max(ss(C.live[0],C.live[1],u),lw*ss(.25,.5,u));if(k>0){const w=k<1&&!(lw>0)?Math.min(y(1),y(-1)):0;for(const o of H.POSB){const a=an.get(o);o.quaternion.slerp(a?q0.setFromEuler(e0.set(a.x,a.y,a.z)):q0.set(0,0,0,1),k);if(o===bn.hips)o.position.lerp(v0.set(F.hxC||0,F.hyCur,F.hzC||0),k)}
    if(w)bn.hips.position.y+=lerp(w,H.MIX?.112:F.type==='speed'?.131:.146,k)-Math.min(y(1),y(-1))}}// half way between the two poses the feet still stand on the ground
  const h=at(bn.hips),c=at(bn.chest,at(bn.waist,h));at(bn.head,at(bn.neck,c));for(const s of[1,-1]){at(bn.hand[s],at(bn.el[s],at(bn.sh[s],c)));at(bn.ft[s],at(bn.kn[s],at(bn.th[s],h)))}}
// the legs may have been set on a step or a kerb since: the panels go by where the bones really are
const sync=(H,invR)=>{for(const b of H.POSB){const m=rel.get(b);if(m)m.multiplyMatrices(invR,b.matrixWorld)}};
const own=(H,C)=>{const m=H.tcs||(H.tcs=new Map());let o=m.get(C);if(!o)m.set(C,o={ok:null,rd:null});return o};
function prep(F,H,C){const O=own(H,C),ok=O.ok=new Map(),b=n=>n==='root'?null:C.B[n]&&C.G.includes(n)?n:/[RL]$/.test(n)?H.bn[n.slice(0,-1)][n.endsWith('R')?1:-1]:H.bn[n];H.parts.forEach((p,i)=>{const S=C.P[C.names[i]];if(S)ok.set(p,{S,a:b(S.a),b:b(S.b)})})}
const m0=new THREE.Matrix4();
function panel(F,H,C,p,u){const K=own(H,C).ok.get(p);if(!K)return false;const S=K.S,cu=S.cut||0;if(u<cu){m0.makeScale(0,0,0);p.g.matrix.copy(m0);p.g.matrixWorldNeedsUpdate=true;return true}const x=u*C.n,m=p.g.matrix,b=x<S.sw?K.a:K.b;x<S.sw?smp(S.A,x,_p,_q):smp(S.B,x-S.sw,_p,_q);
  _s.copy(p.sC);if(cu)_s.copy(p.sR);else if(S.z)_s.lerp(p.sR,ss(S.z[0],S.z[1],u));else if(u>.5)_s.copy(p.sR);m.compose(_p,_q,_s);if(b)m.premultiply(rel.get(b));p.g.matrixWorldNeedsUpdate=true;return true}
// ---- the cut pieces: no panel shrinks, it comes apart along the cuts of TFCUT and folds up; behind every piece sits its inner sheet from Blender. Both are
// there only while he changes. The paint of a piece is the car's own panel, cut once at load; a panel dented since is cut again when the change starts
function innerGeo(){if(MECH_T.t_nose)return;const z=txU8(TFIN_D.d),keep=MECH_U;TFIN_D.d='';MECH_U=SH_INFL(z,new Uint8Array(TFIN_D.n));for(const k in TFIN_T){MECH_T[k]=TFIN_T[k];mechGeo(k,false);if(!/^t_(barrel|rod)$/.test(k))mechGeo(k,true)}MECH_U=keep}
function cutGeo(e,A,n,L,M){const N=new THREE.Matrix3().getNormalMatrix(M),nm=Object.keys(A).filter(k=>!/^rb/.test(k)),Z=nm.map(k=>A[k].itemSize),S=nm.map(k=>k==='position'&&e?e.Pc:k==='normal'&&e&&e.Nc?e.Nc:A[k].array),w=Z.reduce((a,b)=>a+b,0),ip=nm.indexOf('position'),op=Z.slice(0,ip).reduce((a,b)=>a+b,0),ino=nm.indexOf('normal'),on=ino<0?-1:Z.slice(0,ino).reduce((a,b)=>a+b,0),sc=nm.map(k=>k==='normal'&&A[k].normalized&&!(e&&e.Nc)?(A[k].array instanceof Int8Array?1/127:1/32767):1),O=[],v=new V3(),ix=e?null:A._ix;
  const F=new Float32Array(9),nz=Z.length,get=(i,f)=>{const r=new Float32Array(w);let o=0;for(let k=0;k<nz;k++){const a=S[k],z=Z[k],q=sc[k];for(let c=0;c<z;c++)r[o++]=a[i*z+c]*q}r[op]=F[f];r[op+1]=F[f+1];r[op+2]=F[f+2];if(on>=0){v.set(r[on],r[on+1],r[on+2]).applyMatrix3(N).normalize();r[on]=v.x;r[on+1]=v.y;r[on+2]=v.z}return r};
  const flip=M.determinant()<0,PA=S[ip],pz=Z[ip];for(let t=0;t+2<n;t+=3){const i0=ix?ix[t]:t,i1=ix?ix[t+(flip?2:1)]:t+(flip?2:1),i2=ix?ix[t+(flip?1:2)]:t+(flip?1:2);
    // the corners first: most triangles lie wholly outside
    for(let j=0;j<3;j++){const a=(j===0?i0:j===1?i1:i2)*pz;v.set(PA[a],PA[a+1],PA[a+2]).applyMatrix4(M);F[j*3]=v.x;F[j*3+1]=v.y;F[j*3+2]=v.z}
    let off=false;for(const q of L){const a=q[0],b=q[1],c=q[2],d=q[3];if(!(a*F[0]+b*F[1]+c*F[2]-d>=0)&&!(a*F[3]+b*F[4]+c*F[5]-d>=0)&&!(a*F[6]+b*F[7]+c*F[8]-d>=0)){off=true;break}}if(off)continue;
    let P=[get(i0,0),get(i1,3),get(i2,6)];
    for(const q of L){const a=q[0],b=q[1],c=q[2],d=q[3],D=[];let all=true;for(let i=0;i<P.length;i++){const p=P[i],x=a*p[op]+b*p[op+1]+c*p[op+2]-d;D.push(x);if(!(x>=0))all=false}if(all)continue;
      const Q=[];for(let i=0;i<P.length;i++){const j=(i+1)%P.length,x=D[i],y=D[j];if(x>=0)Q.push(P[i]);if((x>=0)!==(y>=0)){const f=x/(x-y),r=new Float32Array(w);for(let k=0;k<w;k++)r[k]=P[i][k]+(P[j][k]-P[i][k])*f;Q.push(r)}}P=Q;if(P.length<3)break}
    for(let i=1;i+1<P.length;i++)O.push(P[0],P[i],P[i+1])}
  if(!O.length)return null;const g=new THREE.BufferGeometry();let o=0;nm.forEach((k,q)=>{const T=k==='position'||k==='normal'&&A[k].array instanceof Float32Array?Float32Array:A[k].array.constructor,m=k==='normal'&&A[k].normalized?(T===Int8Array?127:32767):1,a=new T(O.length*Z[q]);{const z=Z[q];for(let i=0;i<O.length;i++){const r=O[i];for(let c=0;c<z;c++)a[i*z+c]=r[o+c]*m}}o+=Z[q];g.setAttribute(k,new THREE.BufferAttribute(a,Z[q],A[k].normalized))});g.computeBoundingSphere();return g}
// one skin of a panel cut for one piece
const skinCut=q=>{const m=q.src,g=m.geometry,A=Object.assign({},g.attributes),e=q.e&&g===q.e.G?q.e:null;if(g.index)Object.defineProperty(A,'_ix',{value:g.index.array,enumerable:false});const n=e?Math.min(e.n,g.attributes.position.count):g.index?g.index.count:Math.min(g.attributes.position.count,g.drawRange.count);q.g=g;q.v=g.attributes.position.version;return cutGeo(e,A,n,q.L,q.M)};
// the inner sheet of a mass-production panel is taken from its own paint: a dark plate a little behind it, closed at the rims
const PLA=.022;
// ribs, hinges and rams that sit on it, placed in Blender: strips of four-point stations and tubes, mirrored for the left side
const KG=['g3','g1','g2','g4','g5'],kitO={};
function kit(g,k,s,pos,nor,uv){const mx=g==='mixer',T=mx?MXKIT:TFKIT,D=mx?MXKIT_D:TFKIT_D,S=T[k];if(!S)return;let kd=kitO[mx];if(!kd){const z=SH_INFL(txU8(D.d),new Uint8Array(D.n)),h=z.length>>1,N=new Int16Array(h),A={};for(let i=0;i<h;i++)N[i]=z[i]|z[h+i]<<8;D.d='';let o=0;for(const q in T){A[q]=o;for(const [,m] of T[q])o+=m?m*12:7}kd=kitO[mx]={N,A}}
  const kitN=kd.N;let o=kd.A[k];const b=mx?0:KG.indexOf(g)*D.w,num=()=>{const v=kitN[o]+(b?kitN[b+o]:0);o++;return v/4000},pt=()=>[num()*s,num(),num()];
  const quad=(a,b,c,d,col,aa,ab,ac,ad,N)=>{const u=[0,1,2].map(i=>c[i]-a[i]),v=[0,1,2].map(i=>d[i]-b[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],l=Math.hypot(...n)||1;if(l<1e-9)return;n.forEach((x,i)=>n[i]=x/l);
    for(const [p,ao,m] of[[a,aa,0],[b,ab,1],[c,ac,2],[a,aa,0],[c,ac,2],[d,ad,3]]){pos.push(...p);nor.push(...(N?N[m]:n));uv.push((col+.5)/32,(ao*31+.5)/32)}};
  for(const [col,m] of S){if(m){const Q=[];for(let i=0;i<m;i++)Q.push([pt(),pt(),pt(),pt()]);const cen=r=>[0,1,2].map(i=>(r[0][i]+r[1][i]+r[2][i]+r[3][i])/4),c0=cen(Q[0]),c1=cen(Q[1]),A=[0,1,2].map(i=>Q[0][1][i]-Q[0][0][i]),B=[0,1,2].map(i=>Q[0][3][i]-Q[0][0][i]),D=[0,1,2].map(i=>c1[i]-c0[i]);
      const f=(A[1]*B[2]-A[2]*B[1])*D[0]+(A[2]*B[0]-A[0]*B[2])*D[1]+(A[0]*B[1]-A[1]*B[0])*D[2]>0,T=(a,b,c,d,x,y,z,w)=>f?quad(a,b,c,d,col,x,y,z,w):quad(d,c,b,a,col,w,z,y,x),L=.45,H=.95,K=[L,H,H,L];
      for(let i=0;i+1<m;i++)for(let j=0;j<4;j++){const e=(j+1)%4;T(Q[i][j],Q[i][e],Q[i+1][e],Q[i+1][j],K[j],K[e],K[e],K[j])}
      T(Q[0][3],Q[0][2],Q[0][1],Q[0][0],L,H,H,L);const Z=Q[m-1];T(Z[0],Z[1],Z[2],Z[3],L,H,H,L)}
    else{const a=pt(),b=pt(),r=num(),d=[0,1,2].map(i=>b[i]-a[i]),l=Math.hypot(...d)||1;d.forEach((x,i)=>d[i]=x/l);const h=Math.abs(d[1])<.9?[0,1,0]:[1,0,0],u=[d[1]*h[2]-d[2]*h[1],d[2]*h[0]-d[0]*h[2],d[0]*h[1]-d[1]*h[0]],ul=Math.hypot(...u);u.forEach((x,i)=>u[i]=x/ul);const v=[d[1]*u[2]-d[2]*u[1],d[2]*u[0]-d[0]*u[2],d[0]*u[1]-d[1]*u[0]],n=r>.05?14:8,e=Math.min(r*.25,l*.2);
      const ring=(c,q,t)=>[0,1,2].map(i=>c[i]+u[i]*Math.cos(t)*q+v[i]*Math.sin(t)*q),dir=t=>[0,1,2].map(i=>u[i]*Math.cos(t)+v[i]*Math.sin(t)),a1=a.map((x,i)=>x+d[i]*e),b1=b.map((x,i)=>x-d[i]*e);
      for(let i=0;i<n;i++){const t=i/n*6.2831853,w=(i+1)/n*6.2831853,x=dir(t),y=dir(w);quad(ring(a1,r,t),ring(a1,r,w),ring(b1,r,w),ring(b1,r,t),col,.85,.85,.85,.85,[x,y,y,x]);quad(ring(a,r-e,w),ring(a1,r,w),ring(a1,r,t),ring(a,r-e,t),7,.9,.9,.9,.9);quad(ring(b,r-e,t),ring(b1,r,t),ring(b1,r,w),ring(b,r-e,w),7,.9,.9,.9,.9);
        quad(a,ring(a,r-e,w),ring(a,r-e,(t+w)/2),ring(a,r-e,t),col,.6,.7,.7,.7);quad(b,ring(b,r-e,t),ring(b,r-e,(t+w)/2),ring(b,r-e,w),col,.6,.7,.7,.7)}}}}
function lining(L,k,s,mat,n,ty){let best=null,ba=0;for(const m of L){if(m.material.transparent)continue;const P=m.geometry.attributes.position.array;let a=0;for(let i=0;i+8<P.length;i+=9){const x=P[i+3]-P[i],y=P[i+4]-P[i+1],z=P[i+5]-P[i+2],u=P[i+6]-P[i],v=P[i+7]-P[i+1],w=P[i+8]-P[i+2];a+=Math.hypot(y*w-z*v,z*u-x*w,x*v-y*u)}if(a>ba){ba=a;best=m}}
  const pos=[],nor=[],uv=[];
  if(best){const g=best.geometry,P=g.attributes.position.array,Na=g.attributes.normal,nq=Na.normalized?(Na.array instanceof Int8Array?1/127:1/32767):1,Nn=Na.array,ed=new Map(),ids=new Map(),d=new Float64Array(9),q=new Float64Array(9),K=[0,0,0],u0=(0+.5)/32,w0=(.62*31+.5)/32,u7=(7+.5)/32,w7=(.9*31+.5)/32;
    // corners in the same 2 mm cell count as one: a number for each cell
    const id=o=>{const k=((Math.round(P[o]*500)+65536)*131072+Math.round(P[o+1]*500)+65536)*131072+Math.round(P[o+2]*500)+65536;let i=ids.get(k);if(i===undefined)ids.set(k,i=ids.size);return i};
    for(let i=0;i+8<P.length;i+=9){const cz=(P[i+2]+P[i+5]+P[i+8])/3,cx=(P[i]+P[i+3]+P[i+6])/3,cy=(P[i+1]+P[i+4]+P[i+7])/3,ix=-cx,iy=.45-cy,iz=clamp(cz,-1.6,1.6)-cz;
      for(let o=0;o<9;o+=3){const x=Nn[i+o]*nq,y=Nn[i+o+1]*nq,z=Nn[i+o+2]*nq,l=(Math.hypot(x,y,z)||1)*(x*ix+y*iy+z*iz<0?-1:1);d[o]=x/l;d[o+1]=y/l;d[o+2]=z/l}
      for(let o=0;o<9;o++)q[o]=P[i+o]+d[o]*PLA;
      const a0=q[3]-q[0],a1=q[4]-q[1],a2=q[5]-q[2],b0=q[6]-q[0],b1=q[7]-q[1],b2=q[8]-q[2],f=(a1*b2-a2*b1)*d[0]+(a2*b0-a0*b2)*d[1]+(a0*b1-a1*b0)*d[2],o1=f<0?2:1,o2=f<0?1:2,A=o1*3,B=o2*3;
      pos.push(q[0],q[1],q[2],q[A],q[A+1],q[A+2],q[B],q[B+1],q[B+2]);nor.push(d[0],d[1],d[2],d[A],d[A+1],d[A+2],d[B],d[B+1],d[B+2]);uv.push(u0,w0,u0,w0,u0,w0);
      K[0]=id(i);K[1]=id(i+3);K[2]=id(i+6);for(let j=0;j<3;j++){const a=j===0?0:j===1?o1:o2,b=j===0?o1:j===1?o2:0;if(K[a]===K[b])continue;const r=K[b]*1048576+K[a];if(ed.has(r))ed.delete(r);else{const x=a*3,y=b*3;ed.set(K[a]*1048576+K[b],[P[i+x]+d[x]*.005,P[i+x+1]+d[x+1]*.005,P[i+x+2]+d[x+2]*.005,P[i+y]+d[y]*.005,P[i+y+1]+d[y+1]*.005,P[i+y+2]+d[y+2]*.005,q[x],q[x+1],q[x+2],q[y],q[y+1],q[y+2],d[x],d[x+1],d[x+2]])}}}
    for(const e of ed.values()){const x=e[3]-e[0],y=e[4]-e[1],z=e[5]-e[2],m0=y*e[14]-z*e[13],m1=z*e[12]-x*e[14],m2=x*e[13]-y*e[12],l=Math.hypot(m0,m1,m2)||1,n0=m0/l,n1=m1/l,n2=m2/l;
      pos.push(e[0],e[1],e[2],e[3],e[4],e[5],e[9],e[10],e[11],e[0],e[1],e[2],e[9],e[10],e[11],e[6],e[7],e[8]);for(let i=0;i<6;i++){nor.push(n0,n1,n2);uv.push(u7,w7)}}}
  kit(ty,k,s,pos,nor,uv);if(!pos.length)return;const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));G.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));G.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));G.computeBoundingSphere();
  const r=new THREE.Mesh(G,mat);r.castShadow=r.receiveShadow=true;r.userData.hard=1;r.userData.lin=1;n.add(r)}
// where a child of a closed panel sits (its own matrix may hold a pose, or nothing yet at load)
function rest(c,m){const z=c.userData.ed0;if(z)return M().compose(z.p,z.q,z.s).premultiply(m);if(c.matrixAutoUpdate)c.updateMatrix();return M().multiplyMatrices(m,c.matrix)}
// the end of a ram on a panel: the innermost point of the panel where it is wanted, a little under the skin
function snap(l,s,o){let d=1e9,r=null;const w=l.snap.map(x=>x?1:25);const W=(n,m)=>{if(n.isMesh&&n.geometry&&!n.material.transparent&&!n.userData.mk){const P=n.geometry.attributes.position;for(let i=0;i<P.count;i++){v0.fromBufferAttribute(P,i).applyMatrix4(m);const q=w[0]*(v0.x*s-l.b[0])**2+w[1]*(v0.y-l.b[1])**2+w[2]*(v0.z-l.b[2])**2;if(q<d){d=q;r=[v0.x*s,v0.y,v0.z]}}}for(const c of n.children){W(c,rest(c,m))}};W(o,M());return r?Object.assign({},l,{b:r.map((x,i)=>x+l.snap[i])}):l}
function build(H,C){if(H._tfg)H.root.remove(H._tfg);const G=H._tfg=new THREE.Group(),X=H.tcp={C,N:[],R:[],S:[],i:0,on:false};H.root.add(G);innerGeo();let mm=null;H.root.traverse(o=>{if(!mm&&o.userData.mech&&o.geometry.userData.mk&&o.geometry.userData.mk[1]==='_'&&o.material.userData.mech)mm=o.material});
  const node=()=>{const n=new THREE.Group();n.matrixAutoUpdate=false;n.visible=false;G.add(n);return n},rob=new Set(H.root.userData.rob||[]),car=new Map(),inv=new THREE.Matrix4();
  H.parts.forEach((p,i)=>{car.set(C.names[i],{p,M:p.carM})});
  for(const k in C.cuts)for(const s of[1,-1]){const S=s>0?'R':'L',[pn,pl]=C.cuts[k],P=C.P[k+S];if(!P)continue;const T=car.get(pn+S)||car.get(pn),n=node(),L=pl.map(q=>[q[0]*s,q[1],q[2],q[3]]),E={n,P,k:k+S,p:T.p,src:pn};X.N.push(E);
    const W=(o,m)=>{if(rob.has(o))return;if(o.isMesh&&o.geometry&&!o.userData.scorch){const e=T.p.form&&T.p.form.find(x=>x.m===o),q={src:o,e,L,M:m,E,m:null},g=skinCut(q);if(g){const r=q.m=new THREE.Mesh(g,o.material);r.castShadow=o.castShadow;r.receiveShadow=o.receiveShadow;r.renderOrder=o.renderOrder;r.userData.tfp=1;n.add(r);X.S.push(q)}}for(const c of o.children){if(T.p.slide&&c===T.p.slide.g){W(c,m);continue}/* the bonnet's inner part may stand slid aside */W(c,rest(c,m))}};W(T.p.g,T.M);
    if(C.cuts===TFCUT)mechMesh('t_'+k,s<0,mm,n);else lining(X.S.filter(q=>q.E===E&&q.m).map(q=>q.m),k,s,mm,n,C.type)}
  for(const [k,pn,t0,t1] of C.back)for(const s of[1,-1]){const T=car.get(pn+(s>0?'R':'L'))||car.get(s>0?pn:pn+'L')||car.get(pn),n=node();if(C.cuts===TFCUT)mechMesh('t_'+k,s<0,mm,n);else{const L=[];const W=(o,m)=>{if(rob.has(o))return;if(o.isMesh&&o.geometry&&!o.userData.scorch){const e=T.p.form&&T.p.form.find(x=>x.m===o),g=skinCut({src:o,e,L:[],M:m});if(g)L.push(new THREE.Mesh(g,o.material))}for(const c of o.children){W(c,rest(c,m))}};if(s>0||pn!=='nose'){if(C.type!=='mixer')W(T.p.g,T.M);/* his kit lies on the panel's own inner side */lining(L,k,s,mm,n,C.type)}}X.R.push({n,p:T.p,I:T.M.clone().invert(),t0,t1})}
  X.lk=[];for(const l of C.link)for(const s of[1,-1]){const S=s>0?'R':'L',a=node(),b=node(),e=X.N.find(E=>E.P===C.P[l.to+S]),T=car.get(l.to+S)||car.get(l.to);mechMesh('t_barrel',false,mm,a);mechMesh('t_rod',false,mm,b);X.lk.push({a,b,s,l:l.snap?snap(l,s,e?e.n:T.p.g):l,p:e?e.p:T.p,o:e?e.n:T.p.g,bn:l.bone})}
  return X}
// a panel dented since the last change is cut again, a few pieces a frame and only while the whole panel is out of sight
function fresh(X,u){const t=performance.now();for(;X.i<X.S.length&&performance.now()-t<3;X.i++){const q=X.S[X.i],c=X.C.cut[q.E.src];if(u>=c)return;const m=q.src,g=m.geometry;if(q.m.material!==m.material)q.m.material=m.material;if(g===q.g&&(q.e&&g===q.e.G||g.attributes.position.version===q.v))continue;const p=q.E.p;if(p.form&&p.fw)formSet(p,0);const n=skinCut(q);if(n){q.m.geometry.dispose();q.m.geometry=n}}}
const pcs=(H,C)=>H.tcp&&H.tcp.C===(C.of||C)?H.tcp:build(H,C.of||C);
function pieces(F,H,C,u){const X=pcs(H,C);if(!X.on){X.on=true;X.i=0}fresh(X,u);const x=u*C.n;
  for(const E of X.N){const b=C.cut[E.src],v=u<b&&!E.p.lost;E.n.visible=v;if(!v)continue;const S=C.P[E.k],B=x<S.sw?S.a:S.b;x<S.sw?smp(S.A,x,_p,_q):smp(S.B,x-S.sw,_p,_q);E.n.matrix.compose(_p,_q,_s.set(1,1,1));if(B!=='root')E.n.matrix.premultiply(rel.get(/[RL]$/.test(B)?H.bn[B.slice(0,-1)][B.endsWith('R')?1:-1]:H.bn[B]));E.n.matrixWorldNeedsUpdate=true}
  for(const E of X.R){const v=u>E.t0&&u<E.t1&&!E.p.lost;E.n.visible=v;if(v){E.n.matrix.multiplyMatrices(E.p.g.matrix,E.I);E.n.matrixWorldNeedsUpdate=true}}
  links(F,H,C,u,X)}
// rams that hold a part while it is on its way: tube on a bone, rod on the part, one slides in the other
const UP=new V3(0,1,0);
function links(F,H,C,u,X){for(const k of X.lk){const l=k.l,[t0,t1]=l.t,m=k.a,r=k.b,v=u>t0&&u<t1&&!k.p.lost;m.visible=r.visible=v;if(!v)continue;const g=Math.min(1,(u-t0)/.03,(t1-u)/.03),a=l.a,b=l.b;_p.set(a[0]*k.s,a[1],a[2]).applyMatrix4(rel.get(H.bn[k.bn].isObject3D?H.bn[k.bn]:H.bn[k.bn][k.s]));_s.set(b[0]*k.s,b[1],b[2]).applyMatrix4(k.o.matrix);v0.subVectors(_s,_p);const d=v0.length(),w=g*l.w;_q.setFromUnitVectors(UP,v0.multiplyScalar(1/d));const y=Math.max(d/.96,Math.min(1,d/.62));r.matrix.compose(_s,_q,v0.set(w,y,w));m.matrix.compose(_p,_q,v0.set(w,y,w));m.matrixWorldNeedsUpdate=r.matrixWorldNeedsUpdate=true}}
const linksOff=H=>{const X=H.tcp;if(!X)return;X.on=false;for(const E of X.N)E.n.visible=false;for(const E of X.R)E.n.visible=false;for(const q of X.lk)q.a.visible=q.b.visible=false};
const boot=k=>{const F=ALL[k],c=CL[F.type];if(c)pcs(F.H,c.A)};
// the robot's back pieces come out as soon as the roof has locked, not at the very end
const kin=(F,k)=>{const C=pick(F);return C&&C.kin[k[0]]||k};
// the ways at speed throw the whole body: leaps, somersaults, rolls, a spin over the road (R.fling in tfrig.py). Everything in it moves as one, so no part can meet
// another; where he is in the game stays as it was. F.fly: how high the leap has him just then (hop: from, to, height), F.fli: thrown at all
const QI=new Q4(),fling=(F,root,s)=>{const C=pick(F);F.fly=0;if(!C||!C.F){F.fli=false;return}smp(C.F,F.P.K*C.n,_p,_q);if(F.tcW>0){/* struck in the middle of it: he falls the way the blow has it */const w=1-F.tcW;_q.slerp(QI,1-w);_p.multiplyScalar(w)}F.fli=_q.w*_q.w<.9995||_p.y>.05;const a=C.hop;if(a&&F.P.K>a[0]&&F.P.K<a[1]){const t=(F.P.K-a[0])/(a[1]-a[0]);F.fly=4*a[2]*t*(1-t)*s}if(!F.fli)return;
  if(C.up){/* in the air by the game's own height: should the road come sooner than the clip has it, he stays above it */const x=F.P.K*C.n,i=Math.min(C.n-1,x|0);_p.y=Math.max(_p.y,_p.y+lerp(C.up[i],C.up[i+1],x-i)-Math.max(0,F.P.pos.y-(F.P.gy??F.P.pos.y))/s)}
  root.position.add(_p.multiplyScalar(s).applyQuaternion(root.quaternion));root.quaternion.multiply(_q)};
// size of the inner robot pieces: they stay small only as long as the closed panels hide them
const sz=(C,k,u)=>{const T=C.rev[k]||C.rev[k.replace(/-?1$/,'')];if(!T)return 1;return Math.max(.001,trk(T,u,_o)[0])};
const pick=F=>{const P=F.P,c=CL[F.type];return c&&P.K>0&&P.K<1&&!P.tfa?c[F.tfc]||c.A:null};
CL.speed={A:load({dur:2,names:['nose','floorF','cabin','rearWin','floorM',...['R','L'].flatMap(s=>['hood','fender','wheelF','door','window','quarter','trunk','floorR','wheelR','tail'].map(n=>n+s)),'noseL'],live:[.80,1],kin:{.84:[.5,.6],.38:[.74,.82]},cut:{tail:.56,hood:.5,fender:.47,rearWin:.54},back:[['nose','nose',.001,.56],['quarter','quarter',.001,.37]],link:[{t:[.305,.57],bone:'chest',a:[.64,.86,-.16],to:'wheelF',b:[-.13,0,0],w:1.15},{t:[.305,.57],bone:'chest',a:[.64,.62,-.14],to:'wheelF',b:[-.13,-.1,0],w:.75},
    {t:[.2,.53],bone:'hips',a:[.16,.12,-.2],to:'tailA',b:[.10,.52,-2.16],w:.95},{t:[.2,.53],bone:'hips',a:[.3,-.02,-.2],to:'tailA',b:[.28,.74,-2.16],w:.75},{t:[.27,.55],bone:'chest',a:[.3,.0,-.2],to:'cabin',b:[.42,.08,-.44],w:.8},{t:[.27,.55],bone:'chest',a:[.34,.3,-.2],to:'cabin',b:[.42,.09,-.04],w:.8}],
  fx:[[.27,'hand',1,.6],[.305,'hand',-1,.6],[.35,'ft',1,.7],[.38,'ft',-1,.7],[.5,0,.5],[.57,0,.5],[.62,'ft',1,1],[.88,'ft',-1,1]],
  rev:{hips:[[0,1],[1,1]],waist:[[0,1],[1,1]],chest:[[0,.82],[.29,.83],[.37,1]],neck:[[0,.05],[.42,.05],[.48,1]],head:[[0,.05],[.42,.05],[.49,1]],sh:[[0,.48],[.13,.5],[.17,.66],[.22,1]],el:[[0,.7],[.045,.72],[.11,1]],hand:[[0,.8],[.05,.82],[.11,1]],th:[[0,.78],[.16,.8],[.26,1]],kn:[[0,.78],[.12,.8],[.22,1]],ft:[[0,.8],[.12,.82],[.2,1]]}},TFDATA.speed.A)};
// the mass-production robots share one clip, baked for each car's own size
const GN=CL.speed.A.names.slice(0,25);
for(const g of['g1','g2','g3','g4','g5'])CL[g]={A:load({type:g,dur:1.9,names:GN,live:[.80,1],kin:{.84:[.56,.66],.5:[.5,.58],.46:[.48,.56],.38:[.80,.88]},cut:{tail:.55,hood:.5,trunk:.5,rearWin:.54},back:[['nose','nose',.001,.55],['quarter','quarter',.001,.345],['fender','fender',.001,.6]],
  link:[{t:[.29,.56],bone:'chest',a:[.64,.80,-.16],to:'wheelF',b:[-.13,0,0],w:1.1},{t:[.29,.56],bone:'chest',a:[.64,.56,-.14],to:'wheelF',b:[-.13,-.1,0],w:.75},{t:[.03,.52],snap:[-.075,0,0],bone:'chest',a:[.62,.30,-.30],to:'door',b:[-.6,.12,-.05],w:.8},{t:[.03,.52],snap:[-.075,0,0],bone:'chest',a:[.62,.10,-.30],to:'door',b:[-.6,.12,-.3],w:.7},
    {t:[.18,.53],snap:[0,0,.075],bone:'hips',a:[.16,.12,-.2],to:'tailA',b:[.10,.52,-1.4],w:.95},{t:[.18,.53],snap:[0,0,.075],bone:'hips',a:[.3,-.02,-.2],to:'tailA',b:[.28,.74,-1.4],w:.75},{t:[.26,.54],snap:[0,-.07,0],bone:'chest',a:[.3,.0,-.2],to:'cabin',b:[.42,-.8,-.44],w:.8},{t:[.26,.54],snap:[0,-.07,0],bone:'chest',a:[.34,.3,-.2],to:'cabin',b:[.42,-.8,-.08],w:.8},{t:[.25,.93],bone:'kn',a:[.16,-.36,-.10],to:'wheelR',b:[-.10,0,0],w:.95}],
  fx:[[.25,'hand',1,.6],[.265,'hand',-1,.6],[.338,'ft',1,.6],[.352,'ft',-1,.6],[.5,0,.5],[.56,0,.5],[.585,'ft',1,.9],[.69,'ft',-1,.9],[.87,0,.7]],
  rev:{hips:[[0,1],[1,1]],waist:[[0,1],[1,1]],chest:[[0,.82],[.27,.83],[.35,1]],neck:[[0,.05],[.41,.05],[.47,1]],head:[[0,.05],[.41,.05],[.48,1]],sh:[[0,.62],[.05,.64],[.13,1]],el:[[0,.78],[.05,.8],[.12,1]],hand:[[0,1],[1,1]],th:[[0,.78],[.10,.8],[.19,1]],kn:[[0,.78],[.10,.8],[.19,1]],ft:[[0,.8],[.12,.82],[.2,1]]}},TFDATA[g].A)};
// Slabshot: he heaves the whole truck up on his back and turns upright inside the cab (mixer.py)
CL.mixer={A:load({type:'mixer',dur:2.8,names:[...MIX_PN,...['TL','KL','EL','AL','F'].map(n=>'frame'+n),'ped',...['ER','TR','KR','AR'].map(n=>'frame'+n)],live:[.90,1],fist:.53,off:.47,kin:{.8:[.72,.8]},cut:{},
  back:[['mroof','roof',.44,.72],['mcab','cab',.5,.70],['mdoor','door',.032,.93],['mdoorF','doorF',.032,.93]],
  link:[{t:[.46,.72],bone:'hips',a:[.3,-.05,-.25],to:'frameA',b:[.4,0,-2],w:1.1},{t:[.44,.76],bone:'chest',a:[.42,.95,-.55],to:'drum',b:[1,-0.4,0.75],snap:[-.16,0,0],w:1.5},{t:[.44,.76],bone:'hips',a:[.35,.0,-.25],to:'drum',b:[1,-0.7,-0.65],snap:[-.16,0,0],w:1.3},{t:[.50,.80],bone:'hips',a:[.18,-.1,-.25],to:'aframe',b:[0.45,-0.3,0],w:1.2},
    {t:[.52,.87],bone:'chest',a:[.2,.75,-.5],to:'chute',b:[-0.2,-0.12,-0.11],w:1.2},{t:[.46,.87],bone:'chest',a:[.14,.3,-.5],to:'chxA',b:[0,0.05,0.15],w:1},{t:[.46,.87],bone:'chest',a:[.3,.1,-.5],to:'chxB',b:[0,0.05,0.15],w:1},
    {t:[.46,.80],bone:'chest',a:[.25,1.0,-.5],to:'ped',b:[0.35,1.05,1.7],w:1.2},{t:[.50,.68],bone:'chest',a:[.5,.2,.3],to:'cab',b:[0.55,-0.35,-0.02],w:1.4},{t:[.50,.68],bone:'chest',a:[.45,.9,.2],to:'cab',b:[0.55,0.35,-0.02],w:1.1},
    {t:[.735,.935],bone:'hips',a:[.5,-.05,.1],to:'door',b:[-0.01,-0.6,0.5],w:1.7},{t:[.735,.935],bone:'chest',a:[.6,-.1,.25],to:'door',b:[-0.01,-0.6,-0.1],w:1.3}],
  fx:[[.262,'hand',1,1.3],[.282,'hand',-1,1.3],[.43,'ft',1,1.2],[.455,0,.6],[.50,'ft',-1,1.2],[.57,0,.5],[.68,0,.9],[.745,0,.5],[.80,0,.7],[.87,0,.7]],
  rev:{hips:[[0,.5],[.26,.55],[.36,1]],waist:[[0,.6],[.26,.6],[.36,1]],chest:[[0,.5],[.42,.58],[.54,1]],neck:[[0,.05],[.72,.05],[.79,1]],head:[[0,.05],[.72,.05],[.80,1]],sh:[[0,.3],[.04,.35],[.12,.66],[.40,.7],[.50,1]],el:[[0,.35],[.025,.4],[.085,.88],[.42,.9],[.5,1]],hand:[[0,.35],[.03,.4],[.10,1]],th:[[0,.55],[.34,.62],[.44,1]],kn1:[[0,.5],[.36,.55],[.44,1]],'kn-1':[[0,.5],[.43,.55],[.51,1]],ft1:[[0,.45],[.36,.5],[.44,1]],'ft-1':[[0,.45],[.43,.5],[.51,1]]}},TFDATA.mixer.A)};
// how long one change takes: calm = the clip's own time, in a fight or on the move as quick as ever; chosen when the change starts
const dur=F=>{const P=F.P,c=CL[F.type];if(!c||P.tfa)return F.S.tf;if(P.K<=0||P.K>=1||F.tcM!==P.mode){F.tcM=P.mode;const up=P.mode==='robot',v=up?Math.hypot(P.vel.x,P.vel.z):Math.abs(P.carSpd||0),w=c[F.tfc];
    F.tcD=w&&w.of?w.dur*F.S.tf:v<6&&(G.free||!opponentsOf(F).some(O=>O.P.hp>0&&O.P.pos.distanceTo(P.pos)<40))?c.A.dur*(up?1:.8):F.S.tf}return P.state==='move'||P.state==='guard'||P.state==='win'?F.tcD:Math.min(F.tcD,.7)};// struck in the middle of it: he closes up at once
// time till the ground, as he flies now
const fall=P=>{const h=Math.max(0,P.pos.y-(P.gy??P.pos.y));return(P.vy+Math.sqrt(P.vy*P.vy-2*GRAV*h))/-GRAV};
// B, and E off a car at speed: he runs on as he lands
const runs=F=>F.tfc==='B'||F.tfc==='E'&&F.tfR;
// which way he changes, chosen as it starts (moves.py): out of the car at speed he runs on (B) or, with nobody at the stick, brakes sliding (C); from a run into
// the car he throws himself forward (D); in the air he opens (E) or shuts (F) as he flies and lands as what he has become; everything else is the calm way (A). The robot page shows A only: nobody moves there
const start=(F,held)=>{const P=F.P,c=CL[F.type];if(!c)return;if(!c.B){F.tfc='A';return}if(P.K>.02&&P.K<.98)return;const up=P.mode==='robot',v=Math.abs(up?P.carSpd||0:Math.hypot(P.vel.x,P.vel.z));
  F.tfV=v;P.roT=0;
  const air=F.tfJ||P.wasAir&&P.pos.y>(P.gy||0)+.6||P.vy>5;F.tcA=false;F.tfR=held&&v>F.S.run*.42;
  F.tfc=P.wet||P.conc>0?'A':air?up?'E':'F':up?v>F.S.run*.42?held?'B':'C':'A':v>F.S.run*.42?'D':'A';if(!c[F.tfc])F.tfc='A';
  if(/[EF]/.test(F.tfc)&&!F.tfJ&&P.vy>-40){/* pressed late in the jump: a last push, just enough to come round before the road is there */const t=c[F.tfc].air,h=Math.max(0,P.pos.y-(P.gy||0));if(fall(P)<t){P.vy=-GRAV*t/2-h/t;P.airTop=P.pos.y}}};
// the last part of it runs out slowly (going up) or gets under way slowly (going down): he comes to rest in his stand instead of stopping dead
const pace=F=>{const P=F.P,c=CL[F.type],C=c&&c[F.tfc];
  if(C&&C.land&&(F.tfc==='E')===(P.mode==='robot')&&!P.tfa&&P.wasAir&&P.state==='move'&&P.K>0&&P.K<1){/* in the air the change keeps step with the fall: he is ready to land just as the road comes */const l=P.mode==='robot'?C.land-P.K:P.K-C.land;return l<=.005?.35:clamp(l/Math.max(.05,fall(P))*F.tcD,.6,1.9)}
  if(F.tfc==='E'&&P.mode==='robot'&&!P.tfa&&P.state==='move'&&P.K>C.land-.05&&P.K<1)return runs(F)?.75:F.H.MIX?.75:.5;/* down: the weight sinks in before he rises */
  return c&&!P.tfa&&P.state==='move'&&!/[BDF]/.test(F.tfc)&&!runs(F)?1-(F.tcD>F.S.tf?.5:.3)*ss(.82,.97,P.K):1};
// with hands and feet on the ground he does not slide about; the full pace is back as he comes up. Running out of the car he never loses it
const grip=F=>{const P=F.P;return CL[F.type]&&P.K<.85&&!P.tfa&&!P.wasAir&&!runs(F)?.1+.9*ss(.58,.85,P.K):1};
// C: he slides, losing his speed evenly until he comes up; what is left of it from one picture to the next (0: walks and stands as always)
const skid=F=>{const P=F.P;if(F.tfc!=='C'||P.mode!=='robot'||P.K<=0||P.K>=.72||P.tfa||P.state!=='move'){F.skK=0;return 0}const f=k=>1.03-k/.72,a=f(F.skK||0),b=f(P.K);F.skK=P.K;return clamp(b/a,.5,1)};
// B: he keeps the car's speed through the leap and runs out of it by himself, whatever the stick does; the speed he goes at (0: walks as always)
const carry=(F,dt)=>{const P=F.P,r=F.S.run;if(!runs(F)||P.mode!=='robot'||P.tfa||P.state!=='move'||P.wet||P.legLost||P.K<=0||!CL[F.type])return 0;if(P.K>=1){P.roT=Math.max(0,(P.roT||0)-dt);return P.roT>0?r:0}P.roT=.45;return r*lerp(clamp(F.tfV/r,1,1.4),1,ss(.45,.84,P.K))};
// D: the car that comes down is already driving; it does so for a moment without the pedal too
const dash=(F,dt)=>{const P=F.P;if(!(F.tfc==='D'||F.tfc==='F'&&F.tfV>F.S.run*.42)||P.mode!=='car'||P.tfa||P.state!=='move'||P.wet||P.K>=1||!CL[F.type])return 0;if(P.K<=0){P.roT=Math.max(0,(P.roT||0)-dt);if(!P.roT)return 0}else P.roT=.45;return F.S.carMax*.72};
// the car's jump (the jump button at the wheel): he kicks himself off the road, just as high as the change needs to be ready for the ground again
const leap=F=>{const P=F.P,C=pick(F);if(P.K<=0&&P.mode==='robot')return;if(!C||!C.sky||P.mode!=='robot'||P.state!=='move'||P.wasAir){F.tfJ=0;return}if(P.K<C.sky)return;F.tfJ=0;P.vy=-GRAV*(C.land-C.sky)*F.tcD/2;P.wasAir=true;P.airTop=P.pos.y;sfx.jump();BLOW.off(F,F.H,F.H.MIX?1.7:1.1)};
// hands and feet that slide over the road at speed throw sparks and dust
function slide(F,H,C,u){const P=F.P,v=Math.hypot(P.vel.x,P.vel.z);if(v<7||P.wasAir||!C.drag||!(F.isPlayer||P.pos.distanceTo(FIGHTERS[0].P.pos)<45))return;
  for(const [b,s,a,e] of C.drag){if(u<a||u>e||Math.random()>.55)continue;v0.setFromMatrixPosition(H.bn[b][s].matrixWorld);const y=(P.gy||P.pos.y)+.08,f=1/v;if(b==='hand'||Math.random()<.5)fxSparks(v0.x,y,v0.z,-P.vel.x*f*.8,.32,-P.vel.z*f*.8,b==='hand'?5:3,4+v*.22,.45,.028,P.vel.x*.45,P.vel.z*.45);if(Math.random()<.35)puff(v0.x,y+.1,v0.z,1,2.5,.6)}}
// the leaps: off the road, down on both feet, down on the nose of the car, down on its tail. The road takes the weight: dust, chips and, where metal meets it, sparks
const thud=(F,w,f,n)=>{noise(.12+.16*w,.42*w,n||620);tone(f,.12+.14*w,'square',.1*w,30);if(F.isPlayer)shake=Math.max(shake,.16+.26*w)};
const axle=(F,z)=>{const P=F.P,s=F.H.HSC,f=fwd(F);return v0.set(P.pos.x+f.x*z*s,(P.gy||P.pos.y)+.06,P.pos.z+f.z*z*s)};
const BLOW={off(F,H,w){const P=F.P;for(const z of[2,-1.8]){const p=axle(F,z);fxDust(p.x,p.y,p.z,2.2*w,.75);fxStones(p.x,p.y,p.z,6*w,7,.1);fxSparks(p.x,p.y,p.z,0,.4,0,9*w,9,.6,.028,P.vel.x*.4,P.vel.z*.4)}thud(F,.7*w,72,800)},
  up(F,H,w){const y=F.P.gy||F.P.pos.y;for(const s of[1,-1]){v0.setFromMatrixPosition(H.bn.ft[s].matrixWorld);fxDust(v0.x,y+.05,v0.z,1.9*w,.7);fxStones(v0.x,y,v0.z,3*w,5,.08)}thud(F,.45*w,84,900)},
  dn(F,H,w){const P=F.P,y=P.gy||P.pos.y;for(const s of[1,-1]){v0.setFromMatrixPosition(H.bn.ft[s].matrixWorld);fxDust(v0.x,y+.05,v0.z,2.7*w,.8);fxStones(v0.x,y,v0.z,7*w,7,.11);fxSparks(v0.x,y+.1,v0.z,P.vel.x*.02,.4,P.vel.z*.02,10*w,8,.8,.028,P.vel.x*.4,P.vel.z*.4)}thud(F,w,58)},
  nose(F,H,w){const P=F.P,f=fwd(F),p=axle(F,2);fxSparks(p.x,p.y,p.z,-f.x*.6,.4,-f.z*.6,34*w,13,.55,.03,P.vel.x*.5,P.vel.z*.5);fxDust(p.x,p.y,p.z,2.4*w,.75);fxStones(p.x,p.y,p.z,6*w,7,.09);thud(F,.9*w,66)},
  tail(F,H,w){const P=F.P,p=axle(F,-1.8);fxSparks(p.x,p.y,p.z,0,.35,0,14*w,9,.7,.028,P.vel.x*.5,P.vel.z*.5);fxDust(p.x,p.y,p.z,2*w,.7);thud(F,.6*w,74)}};
// what is heard and seen when a hand, a foot or a panel comes home
function fx(F,H,C,u){slide(F,H,C,u);const a=F.prevK,P=F.P;if(C.cyc!==undefined&&a<C.live[0]&&u>=C.live[0]&&u-a<.2)P.cyc=C.cyc;/* he goes on running on the foot that is just coming down */const near=F.isPlayer||P.pos.distanceTo(FIGHTERS[0].P.pos)<30,air0=F.tcA;F.tcA=P.wasAir;if(near&&C.hit&&air0&&!P.wasAir&&P.hp>0&&u>0&&u<1)BLOW[C.hit[0]](F,H,C.hit[1]);/* the landing itself, whenever it comes */
  if(a==null||a===u||Math.abs(u-a)>.2||P.hp<=0)return;const up=u>a;if(!near)return;
  for(const m of C.fx){if(up?!(a<m[0]&&u>=m[0]):!(a>=m[0]&&u<m[0]))continue;if(BLOW[m[1]]){if(!P.wasAir)BLOW[m[1]](F,H,m[3]);continue}
    if(!m[1]){noise(.07,.22*m[2],2600);tone(210,.07,'square',.05*m[2],120);continue}
    if(!up){if(m[2])noise(.08,.16,1500);continue}if(P.wasAir)continue;const w=m[3];
    for(const s of m[2]?[m[2]]:[1,-1]){v0.setFromMatrixPosition(H.bn[m[1]][s].matrixWorld);const y=P.pos.y;puff(v0.x,y+.15,v0.z,5+5*w,3,.45+.3*w);if(m[1]==='hand'||!m[2])burst(v0.x,y+.12,v0.z,m[2]?7:4,5,.7)}
    noise(.14+.08*w,.4*Math.min(1.2,w+.2),m[2]?900:600);tone(m[2]?85:62,.16+.08*w,'square',.1*w,38);if(F.isPlayer)shake=Math.max(shake,m[2]?.16+.12*w:.42)}
  if(!up&&a>=.035&&u<.035&&!P.wasAir){puff(P.pos.x,P.pos.y+.15,P.pos.z,7,3,.7);noise(.14,.35,800);tone(80,.16,'square',.09,40);if(F.isPlayer)shake=Math.max(shake,.2)}}
// the three ways at speed: everything but the movement itself is the first way's
const more=(g,o)=>{const A=CL[g].A;for(const k in o)if(TFDATA[g][k])CL[g][k]=load(Object.assign({},A,{of:A,B:null,P:null},o[k]),TFDATA[g][k])};
more('speed',{B:{dur:1.4,live:[.80,.97],cyc:.90,hop:[.355,.72,2.3],drag:[['hand',1,.24,.33],['hand',-1,.24,.33]],fx:[[.265,'hand',1,.7],[.275,'hand',-1,.7],[.355,'up',0,.8],[.47,0,.5],[.57,0,.5],[.72,'dn',0,1]]},
  C:{dur:1.5,live:[.82,1],drag:[['hand',1,.27,.66],['ft',-1,.38,.74],['ft',1,.36,.68]],fx:[[.27,'hand',1,.6],[.305,'hand',-1,.6],[.385,'ft',-1,.8],[.5,0,.5],[.57,0,.5],[.785,'ft',1,.8]]},
  D:{dur:1.2,live:[.80,1],hop:[.335,.80,2.9],drag:[],fx:[[.80,'up',0,1],[.62,0,.5],[.5,0,.5],[.335,'nose',0,1],[.17,'tail',0,1]]}});
const TL={speed:1.4,g1:1.38,g2:1.3,g3:1.36,g4:1.34,g5:1.42};// how long it takes altogether; the jumps are all about as high
const EFX={live:[.86,1],land:.72,sky:.04,hit:['dn',1.15]},FFX={live:[.87,1],land:.29,drag:[],hit:['nose',1.1]};
more('speed',{E:{dur:TL.speed/STATS.speed.tf,air:.86,...EFX,drag:[['hand',1,.755,.835],['ft',1,.73,.84],['ft',-1,.73,.84]],fx:[[.2,0,.5],[.36,0,.5],[.5,0,.5],[.61,0,.5],[.765,'hand',1,1]]},F:{dur:.9,air:.80,...FFX,fx:[[.72,0,.5],[.55,0,.5],[.45,0,.5],[.17,'tail',0,1]]}});
for(const g of['g1','g2','g3','g4','g5']){const m=g==='g2'||g==='g4'?-1:1;more(g,{E:{dur:TL[g]/STATS[g].tf,air:.80,...EFX,drag:[['hand',1,.765,.835],['hand',-1,.765,.835],['ft',1,.74,.84],['ft',-1,.74,.84]],fx:[[.22,0,.5],[.38,0,.5],[.5,0,.5],[.6,0,.5],[.768,'hand',m,.8],[.785,'hand',-m,.8]]},F:{dur:1.1/STATS[g].tf,air:.76,...FFX,fx:[[.7,0,.5],[.55,0,.5],[.45,0,.5],[.165,'tail',0,1]]},
  B:{dur:1.3,live:[.80,.97],cyc:m>0?.90:.40,hop:[.235,.695,2.5],drag:[['hand',m,.70,.78]],fx:[[.235,'tail',0,.9],[.36,0,.5],[.5,0,.5],[.56,0,.5],[.695,'dn',0,1],[.71,'hand',m,.7]]},
  C:{dur:1.4,live:[.82,1],drag:[['hand',1,.25,.63],['hand',-1,.26,.65],['ft',1,.34,.65],['ft',-1,.34,.68]],fx:[[.25,'hand',1,.7],[.265,'hand',-1,.7],[.345,0,.7],[.5,0,.5],[.56,0,.5],[.755,'ft',m,.8],[.79,'ft',-m,.8]]},
  D:{dur:1.15,live:[.80,1],hop:[.33,.80,3.1],drag:[],fx:[[.80,'up',0,1],[.6,0,.5],[.48,0,.5],[.33,'nose',0,1],[.165,'tail',0,1]]}})}
more('mixer',{E:{dur:1.2,air:.70,live:[.90,1],land:.70,sky:.33,hit:['dn',1.8],drag:[],fx:[[.262,'hand',1,1.3],[.282,'hand',-1,1.3],[.45,0,.6],[.57,0,.5],[.64,0,.7],[.76,0,.9]]},F:{dur:.73,air:.78,live:[.90,1],land:.35,drag:[],hit:['nose',1.8],fx:[[.72,0,.6],[.6,0,.6],[.5,0,.5],[.18,'tail',0,1.7]]},
  B:{dur:1.35,live:[.905,.995],cyc:.15,hop:[.475,.70,1.45],drag:[['hand',1,.26,.45],['hand',-1,.27,.45]],fx:[[.262,'hand',1,1.2],[.282,'hand',-1,1.2],[.475,'up',0,1.5],[.57,0,.5],[.70,'dn',0,1.7]]},
  C:{dur:1.45,live:[.90,1],drag:[['hand',1,.26,.52],['hand',-1,.27,.52],['ft',1,.43,.75],['ft',-1,.5,.71]],fx:CL.mixer.A.fx},D:{dur:1.2,live:[.84,1],hop:[.35,.80,2],drag:[],fx:[[.80,'up',0,1.5],[.6,0,.6],[.35,'nose',0,1.6],[.18,'tail',0,1.6]]}});
return{fling,start,carry,dash,leap,dur,pace,grip,skid,fx,sync,CL,pick,own,prep,body,panel,pieces,boot,build,linksOff,kin,sz,rel}})();
