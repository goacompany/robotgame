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
 X.hxC=v(3);X.hyCur=H.HIP+v(4);X.hzC=v(5);const AN=H.AN,S=(o,j)=>{const e=AN.get(o);let A=[v(j),v(j+1),v(j+2)];for(let z=0;z<3;z++){let d=b[j+z]-a[j+z];if(Math.abs(d)>Math.PI)A[z]=a[j+z]}e.x=A[0];e.y=A[1];e.z=A[2]};
 S(H.bn.hips,6);NB.forEach((k,m)=>S(boneOf(H,k),9+m*3));H.BLD.c=X===F?1:0;P.bladeT=9;P.blade=X===F;applyHero(X,dt);H.root.updateMatrixWorld(true);if(X===E&&D.split)part(X,t)}
let P0=null,W0=null;const I4=new THREE.Matrix4();
function part(X,t){const w=X.H.bn.waist,S=D.split;if(!P0)P0=w.position.clone();if(t<S.t){w.position.copy(P0);X.H.root.updateMatrixWorld(true);return}
 if(!W0){W0=1;const T1=S.t-1e-3;put(X,D.E,T1,1/60);W0=w.matrixWorld.clone();U.W0=W0;put(X,D.E,t,1/60);return}if(W0===1)return;
 const q=Math.min(S.tr.length-1,(t-S.t)*60),i=Math.min(S.tr.length-2,q|0),u=q-i,a=S.tr[i],b=S.tr[i+1],v=j=>a[j]+(b[j]-a[j])*u,p=new THREE.Vector3(),Q=new THREE.Quaternion(),k=new THREE.Vector3();W0.decompose(p,Q,k);
 const d=w_(v(0),v(1),v(2)),q1=new THREE.Quaternion(a[3],a[4],a[5],a[6]).slerp(new THREE.Quaternion(b[3],b[4],b[5],b[6]),u),Y=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),f0+Math.PI);
 const up=o=>{for(let z=o;z;z=z.parent)if(z===w)return true;return false},OW=w.matrixWorld.clone().invert();p.add(d);Q.premultiply(Y.clone().multiply(q1).multiply(Y.clone().invert()));const M=new THREE.Matrix4().compose(p,Q,k),DL=new THREE.Matrix4().multiplyMatrices(M,OW),mv=[];for(const o of [...X.H.parts.filter(q=>q.g&&up(q.bone)).map(q=>q.g),X.H.root.userData.arm1,X.H.root.userData['arm-1']])if(o&&!up(o))mv.push([o,o.matrixWorld.clone().premultiply(DL)]);M.premultiply(I4.copy(w.parent.matrixWorld).invert());M.decompose(w.position,w.quaternion,w.scale);w.updateMatrixWorld(true);for(const[o,m]of mv){m.premultiply(I4.copy(o.parent.matrixWorld).invert());if(o.matrixAutoUpdate)m.decompose(o.position,o.quaternion,o.scale);else o.matrix.copy(m);o.updateMatrixWorld(true)}}
const w_=(x,y,z)=>new THREE.Vector3((x*c+z*n)*s,y*s,(z*c-x*n)*s);
U.put=put;
let T=0,O={},cam=null,last=null;
U.start=(W,H,o)=>{O=o;T=0;U.log.length=0;renderer.setPixelRatio(1);renderer.setSize(W,H,false);cam=new THREE.PerspectiveCamera(O.fov||32,W/H,.1,900);for(const e of D.ev)e.done=false;last=null;for(let i=0;i<20;i++){put(F,D.A,0,1/60);put(E,D.E,0,1/60)}
 for(const X of[F,E])X.H.BLD.c=X===F?1:0;for(let i=0;i<30;i++){put(F,D.A,0,1/60)}};
const lerp=(a,b,u)=>a+(b-a)*u,sm=u=>{u=Math.min(1,Math.max(0,u));return u*u*(3-2*u)};
function view(t){// one shot from low at the side: it goes along with the two, comes nearer in the press and lets the enemy fly out
 const A=(R,j)=>{const q=Math.min(R.length-1,t*D.fps)|0;return R[q][j]};
 let mz=0,k=0;for(let d=-.35;d<=.35;d+=.07){const q=Math.max(0,Math.min(D.A.length-1,(t+d)*D.fps))|0;mz+=lerp(D.A[q][1],D.E[q][1],t>3.8?.5:.5);k++}mz/=k;mz+=1.9*sm((t-4.6)/.8);
 const V=O.cam||[[0,11.6,1.3,80],[.56,9.4,1.25,76],[1.3,8.8,1.35,82],[1.8,8.4,1.35,84],[2.6,8.4,1.45,68],[3.1,7.7,1.5,62],[3.6,8.8,1.3,68],[4.3,7.6,1.5,60],[4.7,8.2,1.35,56],[5.3,10.6,1.3,50],[6.5,9.8,1.35,42]];let i=0;while(i<V.length-2&&t>V[i+1][0])i++;const u=sm((t-V[i][0])/(V[i+1][0]-V[i][0])),g=j=>lerp(V[i][j],V[i+1][j],u);
 const D0=g(1)*(O.D||1.2),yw=(O.yaw??g(3))*Math.PI/180*(O.side||1),y=O.y??g(2);const p=w(Math.sin(yw)*D0,y,mz-Math.cos(yw)*D0);cam.position.copy(p);const sh=U.sh||0;cam.position.y+=Math.sin(t*91)*sh*.18;cam.position.x+=Math.sin(t*77+1)*sh*.12;cam.lookAt(w(0,O.ly??2.75,mz))}
const sp=(p,dx,dy,dz,amt)=>{if(!O.fx)return;const d=w(dx,0,dz).sub(w(0,0,0));meleeSparks(p.x,p.y,p.z,d.x,dy,d.z,amt,true,null);sparks2(p.x,p.y,p.z,d.x*.6,dy*.6,d.z*.6,amt/7|0,13,.8)};
const bl=(q,k)=>FIGHTERS[0].H.bn.el[q].localToWorld(new THREE.Vector3(.25*q,-k,0));
function fire(e){const p=e[1]==='stab'?bl(-1,2.4):e[1]==='out'?bl(-1,2.4):e[1]==='slice'?bl(1,1.8):w(e[2],e[3],e[4]);if(e[1]==='clash'){sp(p,.3,.3,.3,120);U.sh=.6}else if(e[1]==='cut'){sp(p,-.3,.5,.8,120);U.sh=.8}else if(e[1]==='stab'){sp(p,-.2,.3,-1,40);U.sh=1.1}else if(e[1]==='out'){sp(p,0,.1,-1,20);U.sh=.3}
 else if(e[1]==='slice'){sp(p,-1,.3,.3,90);U.sh=1.7}else if(e[1]==='land'||e[1]==='drop'){const q=e[1]==='land';U.sh=q?1.6:.8;if(O.fx){fxDust(p.x,gy+.05,p.z,q?7:4,1);fxStones(p.x,gy,p.z,q?14:6,8,.15);puff(p.x,gy+.3,p.z,q?10:5,8,1.2)}}}
function tick(dt){T+=dt;put(F,D.A,T,dt);put(E,D.E,T,dt);
 for(const e of D.ev)if(!e.done&&T>=e[0]-1e-4){e.done=true;fire(e)}
 if(O.fx){time+=dt;if(T>.56&&T<.74){sp(w(.73-.1*(T-.56)/.18,4.2-.4*(T-.56)/.18,.56+.38*(T-.56)/.18),0,.5,.5,12)}if(T>2.66&&T<3.2&&Math.random()<.45){sp(w(.2,4.0,.15),Math.random()-.5,.7,Math.random()-.5,30)}
  if(T>1.38&&T<1.8&&Math.random()<(T<1.44||T>1.6?.8:.25)){const p=bl(-1,2.45-.85*Math.min(1,(T<1.6?(T-1.367)/.083:(1.8-T)/.2))),q=w(Math.random()-.5,0,-1).sub(w(0,0,0));sparks2(p.x,p.y,p.z,q.x,.4+Math.random()*.5,q.z,5,9,.6)}
  if(T>4.33&&T<4.47){const u=(T-4.33)/.14;sp(w(.5-1*u,2.6,3.4),-1,.15,-.2,12)}
  if(T>4.5&&T<5.6&&Math.random()<.5*(5.8-T)){const H=FIGHTERS[1].H.bn;for(const b of[H.hips,H.waist]){const p=b.localToWorld(new THREE.Vector3((Math.random()-.5)*.7,b===H.hips?.22:.02,(Math.random()-.5)*.5));sparks2(p.x,p.y,p.z,(Math.random()-.5)*.8,.5,(Math.random()-.5)*.8,2,4,.5)}}
  if(T>5.22&&T<5.8&&Math.random()<.6){const p=FIGHTERS[1].H.bn.chest.getWorldPosition(new THREE.Vector3());fxDust(p.x,gy+.05,p.z,2.6,.7);sparks2(p.x,gy+.15,p.z,Math.random()-.5,.5,Math.random()-.5,3,8,.7)}
  for(const [R,key] of[[D.stepA,'A'],[D.stepE,'E']])for(const q of R||[])if(T-dt<q[0]&&T>=q[0]){const p=w(q[1],0,q[2]);fxDust(p.x,gy+.05,p.z,q[3]?3.2:2.2,q[3]?.9:.6);U.sh=Math.max(U.sh||0,q[3]?.5:.2)}
  updFireFx(dt);if(typeof fxTick==='function')fxTick(dt);if(typeof updChips==='function')updChips(dt);if(typeof updShards==='function')updShards(dt);if(typeof updBlobs==='function')updBlobs(dt)}
 U.sh=(U.sh||0)*Math.pow(.002,dt)}
U.to=t=>{while(T<t-1e-6)tick(Math.min(1/60,t-T));view(T);cam.updateMatrixWorld(true);camera.position.copy(cam.position);camera.quaternion.copy(cam.quaternion);camera.fov=cam.fov;camera.aspect=cam.aspect;camera.updateProjectionMatrix();camera.updateMatrixWorld(true);if(typeof hud==='function'&&!O.hud){}renderer.shadowMap.needsUpdate=true;renderFrame()};
0})()
