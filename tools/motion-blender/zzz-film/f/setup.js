(()=>{const NB=['waist','chest','neck','head','shR','elR','thR','knR','ftR','shL','elL','thL','knL','ftL'];
aftStep=()=>0;footPlant=()=>{};applyLean=()=>{};visFace=F=>F.P.face;ledgeLegs=()=>{};
const D=window.__D,F=FIGHTERS[0];let E=FIGHTERS[1];const s=F.H.HSC,U=window.__du={log:[]};
if(E.type!=='g2'){E.H.root.visible=false;const N=ALL.g2;N.H.root.visible=true;scene.add(N.H.root);N.isPlayer=false;N.H.HSC=N.H.HSC0*1.5;resetFighter(N,F.P.pos.x,F.P.pos.z,0);N.ai=E.ai;FIGHTERS[1]=N;E=N}
if(!window.__b0)window.__b0={p:F.P.pos.clone(),f:F.P.face};const B=window.__b0,f0=B.f,c=Math.cos(f0),n=Math.sin(f0),gy=groundAt(B.p.x,B.p.z,B.p.y+1);
const w=(x,y,z,o=new THREE.Vector3())=>o.set(B.p.x+(x*c+z*n)*s,gy+y*s,B.p.z+(z*c-x*n)*s);U.w=w;
const boneOf=(H,k)=>{const m=k.match(/^(sh|el|th|kn|ft)([RL])$/);return m?H.bn[m[1]][m[2]==='R'?1:-1]:H.bn[k]};
function put(X,R,t,dt){const P=X.P,H=X.H,q=Math.min(R.length-1,t*D.fps),i=Math.min(R.length-2,q|0),u=q-i,a=R[i],b=R[i+1],v=j=>a[j]+(b[j]-a[j])*u;
 P.mode='robot';P.K=1;X.prevK=1;P.hp=X.S.hp;P.act=null;P.hold=null;P.held=null;P.fall=0;P.pitch=P.roll=0;P.vel.set(0,0,0);P.state='atkS';P.mv='slashR';P.st=.3;P.hitDone=true;P.climbW=P.mant=0;
 pose(X,dt);w(v(0),0,v(1),P.pos);P.pos.y=gy;P.face=f0+v(2);
 X.hxC=v(3);X.hyCur=H.HIP+v(4);X.hzC=v(5);const AN=H.AN,qa=new THREE.Quaternion(),qb=new THREE.Quaternion(),eu=new THREE.Euler(),S=(o,j)=>{const e=AN.get(o);qa.setFromEuler(eu.set(a[j],a[j+1],a[j+2],'XYZ'));qb.setFromEuler(eu.set(b[j],b[j+1],b[j+2],'XYZ'));eu.setFromQuaternion(qa.slerp(qb,u),'XYZ');e.x=eu.x;e.y=eu.y;e.z=eu.z};
 S(H.bn.hips,6);NB.forEach((k,m)=>S(boneOf(H,k),9+m*3));H.BLD.c=X===F?1:0;if(X===E){const g=D.gun||[];let c=0;for(let i=0;i<g.length;i++)if(t>=g[i][0])c=i+1<g.length?g[i][1]+(g[i+1][1]-g[i][1])*Math.min(1,(t-g[i][0])/(g[i+1][0]-g[i][0])):g[i][1];H.CAN.c=c;P.can=c>0}P.bladeT=9;P.blade=X===F;applyHero(X,dt);if(a.length>58){const c=X===E?P.can?H.CAN.c:0:0;[[1,51],[-1,55]].forEach(([q,j])=>{const h=H.bn.hand[q],g=H.bn.hands[q];qa.setFromEuler(eu.set(a[j],a[j+1],a[j+2],'XYZ'));qb.setFromEuler(eu.set(b[j],b[j+1],b[j+2],'XYZ'));qa.slerp(qb,u);h.quaternion.identity().slerp(qa,1-Math.min(1,c*3));const o=a[j+3]>.5;g.O.visible=o;g.Fi.visible=!o})}H.root.updateMatrixWorld(true);if(X===E&&D.split)part(X,t)}
let P0=null,W0=null;const I4=new THREE.Matrix4();
function part(X,t){const w=X.H.bn.waist,S=D.split;if(!P0)P0=w.position.clone();if(t<S.t){w.position.copy(P0);X.H.root.updateMatrixWorld(true);return}
 if(!W0){W0=1;const T1=S.t-1e-3;put(X,D.E,T1,1/60);W0=w.matrixWorld.clone();U.W0=W0;put(X,D.E,t,1/60);return}if(W0===1)return;
 const q=Math.min(S.tr.length-1,(t-S.t)*60),i=Math.min(S.tr.length-2,q|0),u=q-i,a=S.tr[i],b=S.tr[i+1],v=j=>a[j]+(b[j]-a[j])*u,p=new THREE.Vector3(),Q=new THREE.Quaternion(),k=new THREE.Vector3();W0.decompose(p,Q,k);
 const d=w_(v(0),v(1),v(2)),q1=new THREE.Quaternion(a[3],a[4],a[5],a[6]).slerp(new THREE.Quaternion(b[3],b[4],b[5],b[6]),u),Y=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),f0+Math.PI);
 const up=o=>{for(let z=o;z;z=z.parent)if(z===w)return true;return false},OW=w.matrixWorld.clone().invert();p.add(d);Q.premultiply(Y.clone().multiply(q1).multiply(Y.clone().invert()));const M=new THREE.Matrix4().compose(p,Q,k),DL=new THREE.Matrix4().multiplyMatrices(M,OW),mv=[];for(const o of [...X.H.parts.filter(q=>q.g&&up(q.bone)).map(q=>q.g),X.H.root.userData.arm1,X.H.root.userData['arm-1']])if(o&&!up(o))mv.push([o,o.matrixWorld.clone().premultiply(DL)]);M.premultiply(I4.copy(w.parent.matrixWorld).invert());M.decompose(w.position,w.quaternion,w.scale);w.updateMatrixWorld(true);for(const[o,m]of mv){m.premultiply(I4.copy(o.parent.matrixWorld).invert());if(o.matrixAutoUpdate)m.decompose(o.position,o.quaternion,o.scale);else o.matrix.copy(m);o.updateMatrixWorld(true)}}
const w_=(x,y,z)=>new THREE.Vector3((x*c+z*n)*s,y*s,(z*c-x*n)*s);
U.put=put;
let T=0,O={},cam=null,last=null;
U.start=(W,H,o)=>{O=o;T=0;fxReset();U.log.length=0;renderer.setPixelRatio(1);renderer.setSize(W,H,false);cam=new THREE.PerspectiveCamera(O.fov||32,W/H,.1,900);for(const e of D.ev)e.done=false;last=null;for(let i=0;i<20;i++){put(F,D.A,0,1/60);put(E,D.E,0,1/60)}
 for(const X of[F,E])X.H.BLD.c=X===F?1:0;for(let i=0;i<30;i++){put(F,D.A,0,1/60)}};
const lerp=(a,b,u)=>a+(b-a)*u,sm=u=>{u=Math.min(1,Math.max(0,u));return u*u*(3-2*u)};
const AT=(R,j,t)=>{let s=0,k=0;const C=D.cutat;for(let d=-.3;d<=.301;d+=.06){let u=t+d;if(C!==undefined){if(t<C&&u>=C)u=C-.01;if(t>=C&&u<C)u=C}const q=Math.max(0,Math.min(R.length-1,u*D.fps))|0,w=1-Math.abs(d)/.36;s+=R[q][j]*w;k+=w}return s/k};
function view(t){if(O.look){const[q,b,sd,ds,yw,ht]=O.look,X=q==='A'?F:E,o=X.H.bn[b][sd],p=o.getWorldPosition(new THREE.Vector3()),zz=new THREE.Vector3(0,0,1).transformDirection(o.matrixWorld),a=(O.own?Math.atan2(zz.x,zz.z):X.P.face)+yw;cam.fov=30;cam.updateProjectionMatrix();cam.position.set(p.x+Math.sin(a)*ds,Math.max(gy+.15,p.y+ht),p.z+Math.cos(a)*ds);cam.up.set(0,1,0);cam.lookAt(p);return}const V=O.cam||D.cam;let i=0;while(i<V.length-2&&t>=V[i+1][0])i++;const a=V[i],b=V[i+1],u=b[0]>a[0]?sm((t-a[0])/(b[0]-a[0])):1,g=(j,d)=>lerp(a[j]??d,b[j]??d,u),m=g(6,.5),mx=AT(D.A,0,t)*(1-m)+AT(D.E,0,t)*m,mz=AT(D.A,1,t)*(1-m)+AT(D.E,1,t)*m,hy=(AT(D.A,4,t)*(1-m)+AT(D.E,4,t)*m)*.35;
 const yw=g(1)*Math.PI/180,D0=g(2)*(O.D||1);cam.fov=g(5,32);cam.updateProjectionMatrix();const p=w(mx+Math.sin(yw)*D0,Math.max(.35,g(3)),mz-Math.cos(yw)*D0);cam.position.copy(p);const sh=U.sh||0;cam.position.y+=Math.sin(t*91)*sh*.18;cam.position.x+=Math.sin(t*77+1)*sh*.12;cam.up.set(0,1,0);cam.lookAt(w(mx,g(4,2.6)+hy,mz));const ro=g(7,0);if(ro)cam.rotateZ(ro*Math.PI/180)}

const M=D.M,f6=k=>k/60,EL=(q,k)=>F.H.bn.el[q].localToWorld(new THREE.Vector3(.25*q,-k,0)),JT=(X,a,q,y=0,z=0)=>(q?X.H.bn[a][q]:X.H.bn[a]).localToWorld(new THREE.Vector3(0,y,z));
const dirW=(x,y,z)=>{const d=w(x,0,z).sub(w(0,0,0)).normalize();d.y=y;return d};
const sp=(p,dx,dy,dz,amt)=>{if(!O.fx)return;amt*=amt>=230?1:.7;const d=dirW(dx,0,dz);meleeSparks(p.x,p.y,p.z,d.x,dy,d.z,amt,true,null);sparks2(p.x,p.y,p.z,d.x*.6,dy*.6,d.z*.6,amt/6|0,14,.9)};
const dust=(p,a,b=1)=>{if(O.fx)fxDust(p.x,gy+.05,p.z,a,b)},stones=(p,n,v,z)=>{if(O.fx)fxStones(p.x,gy,p.z,n,v,z)};
// light: a glint before he strikes, blades leave a thin bow, shots fly as short bright bolts
const glT=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.globalCompositeOperation='lighter';let r=g.createRadialGradient(128,128,0,128,128,60);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.25,'rgba(255,255,255,.45)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,256,256);for(const[a,l,h]of[[0,126,5],[Math.PI/2,90,4],[Math.PI/4,40,3],[-Math.PI/4,40,3]]){g.save();g.translate(128,128);g.rotate(a);g.beginPath();g.moveTo(-l,0);g.quadraticCurveTo(0,-h*.35,0,-h);g.quadraticCurveTo(0,-h*.35,l,0);g.quadraticCurveTo(0,h*.35,0,h);g.quadraticCurveTo(0,h*.35,-l,0);const q=g.createRadialGradient(0,0,0,0,0,l);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(1,'rgba(255,255,255,.1)');g.fillStyle=q;g.fill();g.restore()}const t=new THREE.CanvasTexture(c);return t})();
const GL=window.__gl=window.__gl||{g:[],r:null};for(const o of GL.g)scene.remove(o);GL.g=[];
const glint=(col,sz,L,at)=>{const m=new THREE.SpriteMaterial({map:glT,color:col,blending:THREE.AdditiveBlending,transparent:true,depthTest:false,depthWrite:false,fog:false,toneMapped:false}),o=new THREE.Sprite(m);o.renderOrder=99;o.u={t:0,L,sz,at};o.visible=false;scene.add(o);GL.g.push(o)};
const glTick=dt=>{for(const o of GL.g){const u=o.u;if(u.t>=u.L){o.visible=false;continue}u.t+=dt;const k=Math.min(1,u.t/u.L),a=k<.25?k/.25:1-(k-.25)/.75;o.visible=true;o.position.copy(u.at());o.material.opacity=Math.pow(Math.max(0,a),.8);o.material.rotation=.35-.5*k;const z=u.sz*s*(k<.25?.35+.65*k/.25:1+.25*(k-.25));o.scale.set(z,z,1)}};
if(GL.r){for(const r of GL.r)scene.remove(r.m)}GL.r=[1,-1].map(q=>{const N=34,g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(N*6),3));g.setAttribute('color',new THREE.BufferAttribute(new Float32Array(N*6),3));const ix=[];for(let i=0;i<N-1;i++)ix.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2);g.setIndex(ix);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,side:THREE.DoubleSide,fog:false}));m.frustumCulled=false;scene.add(m);return{q,m,N,h:[]}});
const ribbon=(dt)=>{for(const r of GL.r){const a=EL(r.q,1.75),b=EL(r.q,2.42),L=r.h[0],v=L&&dt>1e-5?b.distanceTo(L.b)/dt/s:0;if(dt>1e-5){r.h.unshift({a,b,v:Math.min(1,Math.max(0,(v-24)/40)),t:T});while(r.h.length>6)r.h.pop()}
  const H=r.h,P=r.m.geometry.attributes.position,C=r.m.geometry.attributes.color,n=H.length;if(n<3||!O.fx){r.m.visible=false;continue}r.m.visible=true;const cr=(k,u,f)=>{const g=j=>H[Math.max(0,Math.min(n-1,j))][f],p0=g(k-1),p1=g(k),p2=g(k+1),p3=g(k+2),o=new THREE.Vector3();for(const z of['x','y','z'])o[z]=.5*(2*p1[z]+(p2[z]-p0[z])*u+(2*p0[z]-5*p1[z]+4*p2[z]-p3[z])*u*u+(3*p1[z]-p0[z]-3*p2[z]+p3[z])*u*u*u);return o};
  for(let i=0;i<r.N;i++){const x=i/(r.N-1)*(n-1),k=Math.min(n-2,x|0),u=x-k,A=cr(k,u,'a'),B=cr(k,u,'b'),e=(H[k].v*(1-u)+H[k+1].v*u)*Math.pow(1-i/(r.N-1),1.3);P.setXYZ(i*2,A.x,A.y,A.z);P.setXYZ(i*2+1,B.x,B.y,B.z);C.setXYZ(i*2,0,0,0);C.setXYZ(i*2+1,.24*e,.27*e,.32*e)}P.needsUpdate=C.needsUpdate=true}};
for(const b of GL.b||[])scene.remove(b.m);GL.b=[];
const bolt=(from,to,T0,T1)=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(.045*s,.02*s,1.3*s,6),new THREE.MeshBasicMaterial({color:0xffd9a0,toneMapped:false,fog:false}));m.visible=false;scene.add(m);GL.b.push({m,from,to,T0,T1})};
const boltTick=()=>{for(const b of GL.b){const u=(T-b.T0)/(b.T1-b.T0);b.m.visible=u>0&&u<1;if(!b.m.visible)continue;b.m.position.lerpVectors(b.from,b.to,u);b.m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),b.to.clone().sub(b.from).normalize())}};
const E_=q=>JT(E,'hand',q),hit=(p,n,x,y,z,sh)=>{sp(p,x,y,z,n);if(O.fx)fxFlash(p.x,p.y,p.z,n/130,1,.1);U.sh=Math.max(U.sh||0,sh)};
const mid=(a,b,u=.5)=>a.clone().lerp(b,u);
const SH=(M.p4||{shots:[]}).shots.map((k,i)=>({k,q:i%2?-1:1}));
const EV=()=>{const e=[],on=(k,f)=>e.push([f6(k),f]);const a=M.p1,b=M.p2,g=M.p3,h=M.p4,j=M.p5,z=M.p6;
 on(a.cut-1,()=>hit(mid(EL(1,2.35),JT(E,'chest',0,.3,.6),.5),120,.6,.35,.5,.55));on(a.cut2,()=>hit(mid(EL(-1,2.35),JT(E,'chest',0,.5,.5),.5),110,-.5,.5,.6,.5));
 on(a.kick+1,()=>{hit(mid(JT(F,'ft',1),JT(E,'sh',-1)),150,-.5,.5,.9,1.4)});
 on(b.par1-17,()=>glint(0xffd27a,4.2,.34,()=>E_(1)));
 on(b.par1,()=>{hit(mid(EL(1,1.5),E_(1)),260,.2,.7,.2,1.3);if(O.fx)fxFlash(E_(1).x,E_(1).y,E_(1).z,4.2,1,.16)});
 on(b.par2-13,()=>glint(0xffd27a,4.2,.3,()=>JT(E,'kn',-1,-.6)));
 on(b.par2,()=>{hit(mid(EL(1,1.7),JT(E,'kn',-1,-1)),240,.6,.7,.1,1.2)});
 on(b.kick,()=>{hit(JT(F,'ft',-1,0,.4),130,0,.4,1,1.7);dust(JT(E,'hips'),4,.9)});
 on(g.slam-27,()=>glint(0xff3a22,6.2,.42,()=>JT(E,'chest',0,.55,.9)));
 on(g.slam,()=>{const p=mid(E_(1),E_(-1));dust(p,7,1);dust(p,4,1);stones(p,22,9,.17);if(O.fx)puff(p.x,gy+.3,p.z,12,9,1.3);sp(p,0,1,-.6,90);U.sh=1.9});
 on(g.kick-1,()=>hit(JT(F,'ft',-1,0,.3),150,.9,.5,-.6,1.5));
 for(const q of SH)on(q.k,()=>{const p=EL(h.shots.indexOf(q.k)%2?-1:1,1.7);hit(p,150,Math.random()-.5,.8,Math.random()-.5,.45)});
 on(h.cut+4,()=>hit(mid(EL(1,2.2),JT(E,'hips',0,-.1,.2),.5),170,.1,.5,.9,1.1));
 on(j.sweep,()=>{hit(JT(F,'ft',1),120,-.8,.4,0,1);dust(JT(F,'ft',1),3.4,.9)});
 on(j.axe+1,()=>hit(JT(F,'ft',1,0,0),190,.2,.6,.3,1.6));
 on(j.axe+4,()=>{const p=JT(E,'hips');dust(p,9,1);dust(p,5,1);stones(p,30,10,.2);if(O.fx)puff(p.x,gy+.3,p.z,14,10,1.4);U.sh=2.4});
 on(z.cut,()=>hit(JT(E,'hips',0,.25,.4),200,.5,.35,1,1.2));on(z.cut+48,()=>{const p=JT(E,'chest');dust(p,5,.9);stones(p,12,7,.14);U.sh=1});
 return e.sort((x,y)=>x[0]-y[0]).map(x=>({t:x[0],f:x[1],d:false}))};
let ev=[];function flush(){for(let i=0;i<400;i++){updFireFx(1/60);if(typeof fxTick==='function')fxTick(1/60);if(typeof updChips==='function')updChips(1/60);if(typeof updShards==='function')updShards(1/60);if(typeof updBlobs==='function')updBlobs(1/60)}}function fxReset(){flush();ev=EV();for(const o of GL.g)scene.remove(o);GL.g=[];for(const r of GL.r)r.h=[];for(const b of GL.b)scene.remove(b.m);GL.b=[];SH.forEach(q=>q.d=0)}
function tick(dt,fd){const T0_=T;T+=dt;if(D.cutat&&T0_<D.cutat-1e-4&&T>=D.cutat-1e-4){flush();for(const r of GL.r)r.h=[]}if(dt>0){put(F,D.A,T,dt);put(E,D.E,T,dt)}fd=fd||dt;
 for(const e of ev)if(!e.d&&T>=e.t-1e-4){e.d=true;e.f()}
 if(O.fx){time+=fd;const R=Math.random,a=M.p1,b=M.p2,g=M.p3,h=M.p4,j=M.p5,z=M.p6,I=(x,y)=>T>=f6(x)&&T<=f6(y)&&dt>0;
  for(const q of SH)if(!q.d&&T>=f6(q.k)-.085){q.d=1;const p=JT(E,'hand',q.q,-.35),to=EL(h.shots.indexOf(q.k)%2?-1:1,1.7);const d=to.clone().sub(p).normalize();fxMuzzle(p.x+d.x*s*.5,p.y+d.y*s*.5,p.z+d.z*s*.5,d,1.15);bolt(p,to,T,f6(q.k));U.sh=Math.max(U.sh||0,.25)}
  if(I(a.cut,a.cut+4)&&R()<dt*75){sp(mid(EL(1,2.35),JT(E,'chest',0,.3,.6)),.3,.5,.5,16)}
  if(I(b.par1+1,b.par1+7)&&R()<dt*75)sp(mid(EL(1,1.5),E_(1)),R()-.5,.8,R()-.5,30);
  if(I(b.kick+2,b.kick+36)&&R()<.7)for(const q of[1,-1]){const p=JT(E,'ft',q);dust(p,1.9,.6);sparks2(p.x,gy+.1,p.z,R()-.5,.5,R()-.5,3,7,.6)}
  if(I(h.cut-12,h.cut+10)){const p=JT(F,'ft',-1);dust(p,1.7,.55);sparks2(p.x,gy+.1,p.z,R()-.5,.5,R()-.5,4,8,.6)}
  if(I(h.cut+4,h.cut+8)&&R()<dt*75)sp(mid(EL(1,2.0),JT(E,'hips',0,-.1,.2),.5),.2,.3,.9,44);
  if(I(h.cut+14,j.sweep)&&R()<.16){const p=JT(E,R()<.5?'chest':'waist',0,.2,.5);sparks2(p.x,p.y,p.z,R()-.5,.6,R()-.5,7,5,.7)}
  if(I(j.sweep-20,j.sweep+4)&&R()<.5)dust(JT(F,'ft',1),1.5,.45);
  if(I(z.cut,z.cut+4)&&R()<dt*75){const p=JT(E,'hips',0,.25,.3);sp(p,R()-.5,.3,1,46)}
  if(I(z.cut+4,z.cut+80)&&R()<dt*27)for(const o of[E.H.bn.hips,E.H.bn.waist]){const p=o.localToWorld(new THREE.Vector3((R()-.5)*.7,o===E.H.bn.hips?.22:.02,(R()-.5)*.5));sparks2(p.x,p.y,p.z,(R()-.5)*.8,.5,(R()-.5)*.8,2,4,.5)}
  if(dt>0)for(const [X,key] of[[F,'stepA'],[E,'stepE']])for(const q of D[key]||[])if(T-dt<q[0]&&T>=q[0]){const p=w(q[1],0,q[2]);dust(p,q[3]?3:1.7,q[3]?.85:.45);if(q[3]){stones(p,5,5,.1);U.sh=Math.max(U.sh||0,.45)}}
  ribbon(dt);glTick(fd);boltTick();updFireFx(fd);if(typeof fxTick==='function')fxTick(fd);if(typeof updChips==='function')updChips(fd);if(typeof updShards==='function')updShards(fd);if(typeof updBlobs==='function')updBlobs(fd)}
 U.sh=(U.sh||0)*Math.pow(.002,fd)}
// the dark a foot and a body keep under them on the road (as the cars have it in the game)
const shT=(()=>{const c=document.createElement('canvas');c.width=64;c.height=128;const x=c.getContext('2d'),I=x.createImageData(64,128);for(let j=0;j<128;j++)for(let i=0;i<64;i++){const px=Math.abs((i+.5)/32-1)*.5,pz=Math.abs((j+.5)/64-1),ax=Math.max(0,px-.1),az=Math.max(0,pz-.5),d=Math.min(1,Math.hypot(ax/.4,az/.5)),a=(1-d)*(1-d)*(1+2*d);I.data[(j*64+i)*4+3]=a*255}x.putImageData(I,0,0);return new THREE.CanvasTexture(c)})();
for(const o of GL.s||[])scene.remove(o);GL.s=[];const patch=()=>{const g=new THREE.PlaneGeometry(1,1);g.rotateX(-Math.PI/2);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({map:shT,color:0,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-8}));m.renderOrder=-1;scene.add(m);GL.s.push(m);return m};
const SHD=[F,E].map(X=>({X,ft:[1,-1].map(q=>({q,m:patch()})),b:[patch(),patch()]})),vA=new THREE.Vector3(),vB=new THREE.Vector3();
const shade=()=>{for(const S of SHD){const H=S.X.H;for(const f of S.ft){const b=H.bn.ft[f.q];b.localToWorld(vA.set(0,0,.2));b.localToWorld(vB.set(0,0,.9));const h=Math.max(0,(vA.y-gy)/s-.13),k=Math.max(0,1-h/1.1);f.m.visible=k>0;f.m.position.set(vA.x,gy+.012,vA.z);f.m.rotation.y=Math.atan2(vB.x-vA.x,vB.z-vA.z);f.m.scale.set((1.5+h*1.2)*s,1,(2.1+h*1.2)*s);f.m.material.opacity=.8*k*k}
  ['hips','chest'].forEach((n,i)=>{const b=H.bn[n].getWorldPosition(vA),h=Math.max(0,(b.y-gy)/s),k=Math.max(0,Math.min(1,1.25-h/5)),m=S.b[i];m.position.set(b.x,gy+.01,b.z);m.scale.set((3+h*.5)*s,1,(3+h*.5)*s);m.rotation.y=S.X.P.face;m.material.opacity=(h<1.6?.75:.34)*k})}};
const show=()=>{view(T);shade();if(!sun.castShadow){sun.castShadow=true;scene.traverse(o=>{if(o.material)for(const m of [].concat(o.material))m.needsUpdate=true})}sunFollow(F,1);cam.updateMatrixWorld(true);camera.position.copy(cam.position);camera.quaternion.copy(cam.quaternion);camera.fov=cam.fov;camera.aspect=cam.aspect;camera.updateProjectionMatrix();camera.updateMatrixWorld(true);renderer.shadowMap.needsUpdate=true;renderFrame()};
U.to=(t,q)=>{if(t-T>.06||!O.film){while(T<t-1e-6)tick(Math.min(1/60,t-T))}else tick(Math.max(0,t-T),Math.max(t-T,.4/60));if(!q)show()};
0})()
