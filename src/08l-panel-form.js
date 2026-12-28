// ---------- car panels in robot shape: while a panel moves to its place on the robot it bends into an armour plate ----------
// The shapes are lattices made in Blender (tools/car2-blender/panel_form.py -> PFORM). A mesh is cut once along the lattice lines, so the folds are
// crisp and the car looks as before; both shapes are worked out at load, and only the panels in motion are written again.
const _pfA=new THREE.Matrix4(),_pfB=new THREE.Matrix4();
// shift of the point (x, y, z) in lattice space; cell (ci, cj, ck) fixed by the caller or -1 = looked up; J: also the 3 x 3 derivative
function pfAt(f,x,y,z,o,c,J){const b=f.b,n=f.n,d=f.d,n0=n[0],n1=n[1],m0=n0-1,m1=n1-1,m2=n[2]-1,u0=(x-b[0])/b[3]*m0,u1=(y-b[1])/b[4]*m1,u2=(z-b[2])/b[5]*m2;
  const i0=c?c[0]:Math.max(0,Math.min(m0-1,Math.floor(u0))),i1=c?c[1]:Math.max(0,Math.min(m1-1,Math.floor(u1))),i2=c?c[2]:Math.max(0,Math.min(m2-1,Math.floor(u2))),h0=m0/b[3],h1=m1/b[4],h2=m2/b[5];
  let t0=u0-i0,t1=u1-i1,t2=u2-i2;if(t0<0)t0=0;else if(t0>1)t0=1;if(t1<0)t1=0;else if(t1>1)t1=1;if(t2<0)t2=0;else if(t2>1)t2=1;
  let o0=0,o1=0,o2=0,a0=0,a1=0,a2=0,b0=0,b1=0,b2=0,c0=0,c1=0,c2=0;
  for(let k=0;k<2;k++)for(let j=0;j<2;j++)for(let e=0;e<2;e++){const p=((i0+e)+n0*((i1+j)+n1*(i2+k)))*3,wx=e?t0:1-t0,wy=j?t1:1-t1,wz=k?t2:1-t2,w=wx*wy*wz,v0=d[p]*1e-4,v1=d[p+1]*1e-4,v2=d[p+2]*1e-4;o0+=v0*w;o1+=v1*w;o2+=v2*w;
    if(J){const E=e?1:-1,F=j?1:-1,G=k?1:-1;a0+=v0*E*h0*wy*wz;a1+=v0*F*h1*wx*wz;a2+=v0*G*h2*wx*wy;b0+=v1*E*h0*wy*wz;b1+=v1*F*h1*wx*wz;b2+=v1*G*h2*wx*wy;c0+=v2*E*h0*wy*wz;c1+=v2*F*h1*wx*wz;c2+=v2*G*h2*wx*wy}}
  o[0]=o0;o[1]=o1;o[2]=o2;if(J){J[0]=a0;J[1]=a1;J[2]=a2;J[3]=b0;J[4]=b1;J[5]=b2;J[6]=c0;J[7]=c1;J[8]=c2}return o}
// triangles cut along every lattice plane. Q.d: rows of st numbers, one for each corner (lattice coordinates in the last three), Q.n rows, three to a triangle; cuts
// add rows. Returns the row numbers of the corners of the pieces; what comes of a triangle stays together, in order
function pfCut(Q,st,f){const AX=[],CC=[];for(let a=0;a<3;a++)for(let i=1;i<f.n[a]-1;i++){AX.push(st-3+a);CC.push(f.b[a]+f.b[a+3]*i/(f.n[a]-1))}
  const np=AX.length;let O=new Int32Array(Q.n*2),m=0;
  const mix=(A,B,u,v)=>{const w=u/(u-v);if((Q.n+1)*st>Q.d.length){const D=new Float64Array(Q.d.length*2);D.set(Q.d);Q.d=D}const D=Q.d,a=A*st,b=B*st,n=Q.n*st;for(let g=0;g<st;g++)D[n+g]=D[a+g]+(D[b+g]-D[a+g])*w;return Q.n++};
  const go=(k,A,B,C)=>{for(;k<np;k++){const x=AX[k],c=CC[k],D=Q.d;let r=D[A*st+x]-c,s=D[B*st+x]-c,t=D[C*st+x]-c;if(Math.abs(r)<1e-5)r=0;if(Math.abs(s)<1e-5)s=0;if(Math.abs(t)<1e-5)t=0;
      if(!((r>0||s>0||t>0)&&(r<0||s<0||t<0)))continue;
      const e=r*s<0?mix(A,B,r,s):-1,g=s*t<0?mix(B,C,s,t):-1,h=t*r<0?mix(C,A,t,r):-1;
      for(let q=1;q>-2;q-=2){const P=[];if(r*q>=0)P.push(A);if(e>=0)P.push(e);if(s*q>=0)P.push(B);if(g>=0)P.push(g);if(t*q>=0)P.push(C);if(h>=0)P.push(h);for(let i=1;i+1<P.length;i++)go(k+1,P[0],P[i],P[i+1])}
      return}
    if(m+3>O.length){const N=new Int32Array(O.length*2+3);N.set(O);O=N}O[m++]=A;O[m++]=B;O[m++]=C};
  for(let q=0,n=Q.n;q<n;q+=3)go(0,q,q+1,q+2);return O.subarray(0,m)}
function pfMesh(m,M,f){const g0=m.geometry,g=g0.index?g0.toNonIndexed():g0;if(!g.attributes||!g.attributes.position||Array.isArray(m.material))return null;
  const nm=Object.keys(g.attributes),A=nm.map(k=>g.attributes[k]);let st=3;const of={};nm.forEach((k,i)=>{of[k]=st-3;st+=A[i].itemSize});
  const e=M.elements,N=g.attributes.position.count,Q={d:new Float64Array(Math.max(1,N)*st*2),n:N};
  for(let k=0,o=0;k<A.length;k++){const at=A[k],z=at.itemSize,B=at.array,D=Q.d;if(B&&!at.isInterleavedBufferAttribute)for(let i=0;i<N;i++)for(let c=0;c<z;c++)D[i*st+o+c]=B[i*z+c];
    else for(let i=0;i<N;i++)for(let c=0;c<z;c++)D[i*st+o+c]=c===0?at.getX(i):c===1?at.getY(i):c===2?at.getZ(i):at.getW(i);o+=z}
  for(let i=0,D=Q.d,q=of.position;i<N;i++,q+=st){const x=D[q],y=D[q+1],z=D[q+2],o=i*st+st;D[o-3]=e[0]*x+e[4]*y+e[8]*z+e[12];D[o-2]=e[1]*x+e[5]*y+e[9]*z+e[13];D[o-1]=e[2]*x+e[6]*y+e[10]*z+e[14]}
  // triangles that move come first, only that part of the buffers is written again while the panel bends
  const C=pfCut(Q,st,f),D=Q.d,n=C.length,L=new Int32Array(n),_o=[0,0,0],mvs=r=>{const a=r*st+st;pfAt(f,D[a-3],D[a-2],D[a-1],_o);return Math.abs(_o[0])+Math.abs(_o[1])+Math.abs(_o[2])>2e-5};let nm1=0;
  {const mv=new Uint8Array(n/3);for(let q=0;q<n;q+=3)if(mvs(C[q])||mvs(C[q+1])||mvs(C[q+2])){mv[q/3]=1;L[nm1++]=C[q];L[nm1++]=C[q+1];L[nm1++]=C[q+2]}if(!nm1)return null;for(let q=0,w=nm1;q<n;q+=3)if(!mv[q/3]){L[w++]=C[q];L[w++]=C[q+1];L[w++]=C[q+2]}}
  const G=new THREE.BufferGeometry();
  nm.forEach((k,i)=>{const at=A[i],s=at.itemSize,B=new at.array.constructor(n*s);for(let v=0,q=of[k];v<n;v++)for(let c=0,r=L[v]*st+q;c<s;c++)B[v*s+c]=D[r+c];const na=new THREE.BufferAttribute(B,s,at.normalized);if(k==='position'||k==='normal')na.setUsage(THREE.DynamicDrawUsage);G.setAttribute(k,na)});
  const Pc=G.attributes.position.array.slice(),Pr=new Float32Array(n*3),Na=G.attributes.normal,Nc=Na?Na.array.slice():null,Nr=Na&&!f.s?new Float32Array(n*3):null;// f.s: a small shift, the shading stays the car's
  const I=_pfB.copy(M).invert().elements,o=[0,0,0],J=new Float64Array(9),c=[0,0,0];
  for(let v=0;v<n;v++){const q=L[v]*st+st-3,x=D[q],y=D[q+1],z=D[q+2];
    if(v%3===0){const b=L[v+1]*st+st-3,d=L[v+2]*st+st-3;for(let k=0;k<3;k++){const m1=f.n[k]-1;c[k]=Math.max(0,Math.min(m1-1,Math.floor(((D[q+k]+D[b+k]+D[d+k])/3-f.b[k])/f.b[k+3]*m1)))}}
    pfAt(f,x,y,z,o,c,J);const X=x+o[0],Y=y+o[1],Z=z+o[2],w=v*3;Pr[w]=I[0]*X+I[4]*Y+I[8]*Z+I[12];Pr[w+1]=I[1]*X+I[5]*Y+I[9]*Z+I[13];Pr[w+2]=I[2]*X+I[6]*Y+I[10]*Z+I[14];
    if(Nr){const a=Nc[w],b=Nc[w+1],d=Nc[w+2],nx=I[0]*a+I[1]*b+I[2]*d,ny=I[4]*a+I[5]*b+I[6]*d,nz=I[8]*a+I[9]*b+I[10]*d;// to lattice space: inverse transpose of M
      const A0=J[0]+1,A1=J[1],A2=J[2],B0=J[3],B1=J[4]+1,B2=J[5],C0=J[6],C1=J[7],C2=J[8]+1;// cofactors of the bent cell
      const sx=(B1*C2-B2*C1)*nx+(B2*C0-B0*C2)*ny+(B0*C1-B1*C0)*nz,sy=(A2*C1-A1*C2)*nx+(A0*C2-A2*C0)*ny+(A1*C0-A0*C1)*nz,sz=(A1*B2-A2*B1)*nx+(A2*B0-A0*B2)*ny+(A0*B1-A1*B0)*nz;
      const rx=e[0]*sx+e[1]*sy+e[2]*sz,ry=e[4]*sx+e[5]*sy+e[6]*sz,rz=e[8]*sx+e[9]*sy+e[10]*sz,l=Math.hypot(rx,ry,rz)||1;Nr[w]=rx/l;Nr[w+1]=ry/l;Nr[w+2]=rz/l}}
  {const b=new THREE.Box3().setFromArray(Pc).union(new THREE.Box3().setFromArray(Pr));G.boundingBox=b;G.boundingSphere=b.getBoundingSphere(new THREE.Sphere())}
  Object.assign(G.userData,g0.userData);m.geometry=G;return{m,G,n:nm1*3,Pc,Pr,Nc,Nr,f,M:M.clone(),I:_pfB.clone(),at:0}}
function panelForms(H){const D=typeof PFORM!=='undefined'&&PFORM[H.type];if(!D)return;const co=new Set(H.root.userData.carOnly||[]);H.root.updateMatrixWorld(true);
  for(const F0 of D)for(const sd of[1,-1]){const ids=sd>0?F0.r:F0.l;if(!ids)continue;const f=sd>0?F0:{...F0,b:F0.b.slice(),d:F0.d.slice()};
    if(sd<0){// mirrored lattice
      const [nx,ny,nz]=f.n;f.b[0]=-(F0.b[0]+F0.b[3]);for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=(i+nx*(j+ny*k))*3,b=(nx-1-i+nx*(j+ny*k))*3;f.d[a]=-F0.d[b];f.d[a+1]=F0.d[b+1];f.d[a+2]=F0.d[b+2]}}
    for(const id of ids){const p=H.parts[id];if(!p||p.skip)continue;const B=new THREE.Matrix4(),m=F0.m&&F0.m[id];if(m)B.set(m[0],m[3],m[6],m[9],m[1],m[4],m[7],m[10],m[2],m[5],m[8],m[11],0,0,0,1);
      const inv=new THREE.Matrix4().copy(p.g.matrixWorld).invert(),E=p.form||(p.form=[]),W=(o,c)=>{if(co.has(o))return;if(o.isMesh&&o.geometry){const r=pfMesh(o,new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld).premultiply(B),f);if(r)E.push(r)}
          else if(o.isSprite){const P=new THREE.Matrix4().multiplyMatrices(inv,o.parent.matrixWorld).premultiply(B),a=o.position.clone().applyMatrix4(P),s=pfAt(f,a.x,a.y,a.z,[0,0,0]);E.push({s:o,a:o.position.clone(),b:a.add(new V3(...s)).applyMatrix4(P.invert())})}
          for(const q of[...o.children])W(q)};
      W(p.g);p.fw=0}}}
// the bent share w of a panel: 0 in the car, 1 on the robot
// a dent still being worked out in this panel: it is finished over the next frames and the panel bends on after it, instead of all at once in one frame
function formWait(p){if(DENTQ&&DENTQ.length&&p.form.some(e=>e.m&&DENTQ.some(J=>J.has(e.m)))&&(p.fq=(p.fq||0)+1)<30){DENTQ.rush=true;return true}p.fq=0;return false}
function formSet(p,w){p.fw=w;if(DENTQ&&DENTQ.length)dentFlush(J=>p.form.some(e=>e.m&&J.has(e.m)));for(const e of p.form){if(e.s){e.s.position.lerpVectors(e.a,e.b,w);continue}
    const mix=(at,a,b)=>{const o=at.array,n=e.n;for(let i=0;i<n;i++)o[i]=a[i]+(b[i]-a[i])*w;at.updateRange.offset=0;at.updateRange.count=n<o.length?n:-1;at.needsUpdate=true};
    mix(e.G.attributes.position,e.Pc,e.Pr);if(e.Nr)mix(e.G.attributes.normal,e.Nc,e.Nr);
    // a dented copy keeps its dents: its points follow the same bending (in two steps, it is the dearer way)
    if(e.m.geometry!==e.G){const q=w<=0?0:w>=1?1:.5;if(q!==e.at)formDent(e,e.at,q)}e.at=w<=0?0:w>=1?1:.5}}
// (it is worked out once for all corners that share a point, and the search for the unbent point ends as soon as it stands still: the numbers are the same)
const PFW={id:new Uint32Array(1<<16),ht:new Int32Array(1<<17),o:new Float64Array(3)};
function pfWeld(U,n){if(PFW.id.length<n)PFW.id=new Uint32Array(n*2);let c=4096;while(c<n*2)c*=2;if(c>PFW.ht.length)PFW.ht=new Int32Array(c);const H=PFW.ht,id=PFW.id,m=c-1;H.fill(-1,0,c);
  for(let v=0,p=0;v<n;v++,p+=3){const x=U[p],y=U[p+1],z=U[p+2];let h=Math.imul(x,0x9E3779B1)^Math.imul(y,0x85EBCA6B)^Math.imul(z,0xC2B2AE35);h=(h^h>>>15)&m;
    for(;;){const q=H[h];if(q<0){H[h]=v;id[v]=v;break}if(U[q*3]===x&&U[q*3+1]===y&&U[q*3+2]===z){id[v]=q;break}h=h+1&m}}return id}
// pfAt without its lists
function pfShift(f,x,y,z,o){const b=f.b,n=f.n,d=f.d,n0=n[0],n1=n[1];let m=n0-1,u=(x-b[0])/b[3]*m;const i=Math.max(0,Math.min(m-1,Math.floor(u)));let s=u-i;s=s<0?0:s>1?1:s;m=n1-1;u=(y-b[1])/b[4]*m;const j=Math.max(0,Math.min(m-1,Math.floor(u)));let t=u-j;t=t<0?0:t>1?1:t;
  m=n[2]-1;u=(z-b[2])/b[5]*m;const k=Math.max(0,Math.min(m-1,Math.floor(u)));let r=u-k;r=r<0?0:r>1?1:r;let X=0,Y=0,Z=0;
  for(let q=0;q<8;q++){const e=q&1,g=q>>1&1,h=q>>2,p=(i+e+n0*(j+g+n1*(k+h)))*3,w=(e?s:1-s)*(g?t:1-t)*(h?r:1-r);X+=d[p]*1e-4*w;Y+=d[p+1]*1e-4*w;Z+=d[p+2]*1e-4*w}o[0]=X;o[1]=Y;o[2]=Z}
function formDent(e,w0,w1){const G=e.m.geometry,A=G.attributes&&G.attributes.position&&G.attributes.position.array;if(!A)return;const M=e.M.elements,I=e.I.elements,f=e.f,o=PFW.o,A0=A.slice(),n=A.length/3,id=pfWeld(new Uint32Array(A0.buffer),n);
  for(let v=0,i=0;v<n;v++,i+=3){if(id[v]!==v){const j=id[v]*3;A[i]=A[j];A[i+1]=A[j+1];A[i+2]=A[j+2];continue}
    const x=A[i],y=A[i+1],z=A[i+2],X=M[0]*x+M[4]*y+M[8]*z+M[12],Y=M[1]*x+M[5]*y+M[9]*z+M[13],Z=M[2]*x+M[6]*y+M[10]*z+M[14];let a=X,b=Y,c=Z;
    if(w0>0)for(let k=0;k<7;k++){pfShift(f,a,b,c,o);const p=X-o[0]*w0,q=Y-o[1]*w0,r=Z-o[2]*w0;if(p===a&&q===b&&r===c)break;a=p;b=q;c=r}
    pfShift(f,a,b,c,o);a+=o[0]*w1;b+=o[1]*w1;c+=o[2]*w1;A[i]=I[0]*a+I[4]*b+I[8]*c+I[12];A[i+1]=I[1]*a+I[5]*b+I[9]*c+I[13];A[i+2]=I[2]*a+I[6]*b+I[10]*c+I[14]}
  upRange(G.attributes.position,0,A.length/3-1);bendNormals(G,A0);G.computeBoundingSphere()}
