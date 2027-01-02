// ---------- camera: behind the player, turning to keep the opponent in view ----------
const camT=new V3(),camDir=new V3(),camL=new V3(),_cl=new V3();let camYawV=0,camPitchV=.3,camDist=10;
let camFallP=0;const _pvB=new THREE.Box3(),PVZ={z:1};
// the view widens with the speed over the ground, on foot and as a car alike (degrees); being knocked about does not count
const SFOV={v0:4,k:.3,max:25};
function spdFov(F){const P=F.P,q=F.S0?F.S.run/F.S0.run:1;/* some maps make everybody faster: that does not count */if(!started||P.hp<=0||['hurt','down','getup','held','stun'].includes(P.state))return 0;return clamp((Math.hypot(P.vel.x,P.vel.z)/q-SFOV.v0)*SFOV.k,0,SFOV.max)}
// the rev counter: 27 bars, the speed and the gear; only what has changed is written
const GAUGE=(()=>{let h='';for(let i=0;i<27;i++){const a=(135+i*10.38)*PI/180,c=Math.cos(a),q=Math.sin(a),x=[-q,c],p=r=>[61+c*r,61+q*r],w=3.6,A=p(52);h+=`<path d="M${(A[0]-x[0]*w).toFixed(1)} ${(A[1]-x[1]*w).toFixed(1)}L${(A[0]+x[0]*w).toFixed(1)} ${(A[1]+x[1]*w).toFixed(1)}"/>`}
  const e=$('gauge');e.innerHTML='<circle cx="61" cy="61" r="58" fill="#080a0d" fill-opacity=".28" stroke="#fff" stroke-opacity=".35"/>'+h+'<text class="v" x="60" y="68">0</text><text class="u" x="61" y="81">km/h</text><text class="g" x="61" y="106">N</text>';
  return{e,b:[...e.querySelectorAll('path')],v:e.querySelector('.v'),g:e.querySelector('.g'),n:0,gear:1,rpm:.1,sv:'',sg:'',t:0}})(),GEAR=[0,.15,.29,.44,.6,.78,1.03];
function updGauge(F){const P=F.P,G1=GAUGE;if(time-G1.t<.05&&time>=G1.t)return;const dt=Math.min(.2,Math.max(0,time-G1.t));G1.t=time;const q=F.S0?F.S.carMax/F.S0.carMax:1,v=Math.abs(P.carSpd),f=v/F.S.boost;/* some maps make everybody faster: that does not count */
  while(G1.gear<6&&f>GEAR[G1.gear])G1.gear++;while(G1.gear>1&&f<GEAR[G1.gear-1]*.9)G1.gear--;
  G1.rpm=lerp(G1.rpm,clamp(P.carSpd<-.5?.2+f*1.5:f/GEAR[G1.gear]*.95,.12,1),1-Math.exp(-14*dt));const n=Math.round(G1.rpm*27);if(n!==G1.n){for(let i=0;i<27;i++)G1.b[i].classList.toggle('i',i<n);G1.n=n}
  const sv=''+Math.round(v/q*4.2),sg=P.carSpd<-.5?'R':v<.5?'N':''+G1.gear;if(sv!==G1.sv)G1.v.textContent=G1.sv=sv;if(sg!==G1.sg)G1.g.textContent=G1.sg=sg;if(G1.e.classList.contains('nos')!==!!F.inp.boost)G1.e.classList.toggle('nos',!!F.inp.boost)}
let camWh=0;const snapWh=()=>!started||G.snapCam;
function updCam(dt){if(CB.on&&cbCam(dt))return;if(OW2.on&&started&&!OW2W.on)return ow2Cam(dt);const PL=FIGHTERS[0],P=PL.P,O=opp(PL).P,s=PL.H.HSC;
  const k=ease(P.K);camT.set(P.pos.x,P.pos.y+(PL.stair?PL.stair.off:0)+(PL.ledge?PL.ledge.off:0)+lerp(2.7,3.5,k)*s+(PL.fly||0)*.45,P.pos.z);/* up with him a little when he leaps out of the car */
  {/* he goes through the other one: the view stays back with both of them, then comes after him */const c=P.state==='atkW'&&P.whT&&P.whA>105&&P.whA<143?5.2*s:0;camWh=snapWh()?0:lerp(camWh,c,1-Math.exp(-(c>camWh?16:3.2)*dt));if(camWh>.01){camT.x-=Math.sin(P.whD)*camWh;camT.z-=Math.cos(P.whD)*camWh}}
  let want=lerp(9,10.5,k)*(1+(s-1)*1.25)*SET.dist*.014;
  const dx=P.pos.x-O.pos.x,dz=P.pos.z-O.pos.z,d=Math.hypot(dx,dz);
  if(!started&&PREV){const Q=PREV.P;
    // frame the whole robot by its real height (tall robots stay in view), zoomable, and keep it on the right of the screen
    /* measured once, standing as a robot: a car is low and long: as he turns into one, the view sinks to it (the floor rises on the screen) and steps closer */if(!PREV._h||(PREV._hn||0)<1&&Q.K>=1){PREV._hn=Q.K>=1?(PREV._hn||0)+dt:0;_pvB.setFromObject(PREV.H.root);PREV._h=clamp(_pvB.max.y-Q.pos.y,1.2,40)}
    const h=PREV._h||4,asp=Math.max(.6,camera.aspect);ck=1-ease(clamp(Q.K,0,1));want=h*(1.75-.4*ck)*PVZ.z/Math.min(1,asp*.75);
    const off=want*.577*asp*.38;camT.set(Q.pos.x-Math.cos(camYawV)*off,Q.pos.y+h*lerp(.5,.13,ck),Q.pos.z+Math.sin(camYawV)*off)}
  else if(!started){camYaw+=dt*.12;camPitch=lerp(camPitch,.16,dt);want=12;camT.set(ARENA.x,3,ARENA.z)}
  else{dragT-=dt;if(G.squadBattle)balMid(dt,P,O,d,s);
    if(SET.auto&&dragT<=0&&!(P.climbW>0)&&G.state!=='intro'&&P.state!=='down'&&P.state!=='getup'){let ty=null;
      if(!G.free&&(O.hp>0&&d<45||P.state==='atkW')&&P.mode==='robot'){ty=P.state==='atkW'?P.whD+PI:Math.atan2(dx,dz);/* his great blow goes far past the others: the view stays on his way */if(G.squadBattle)ty+=balCam(ty,d/s)}
      else if(P.mode==='car'?Math.abs(P.carSpd)>3:Math.hypot(P.vel.x,P.vel.z)>1.5&&P.state!=='atkW')ty=P.face+PI;
      const wp=P.state==='atkW'&&P.whT&&P.whA>87&&P.whA<150&&ty!==null;if(wp)ty-=.85;/* his last cut is seen from behind his right: he is not hidden by the one he goes through */if(ty!==null)camYaw=lerpAng(camYaw,ty,1-Math.exp(-(P.mode==='car'?3:wp?5.5:1.8)*dt));camPitch=lerp(camPitch,P.mode==='car'?.17:.21,1-Math.exp(-1.5*dt))}}
  // the view eases toward the wanted angle, so drags and auto-follow never snap
  const snap=(started||PREV)&&G.snapCam;if(snap)G.snapCam=false;
  const ky=snap?1:1-Math.exp(-(dragT>0?16:7)*dt);camYawV=lerpAng(camYawV,camYaw,ky);camPitchV=lerp(camPitchV,camPitch,ky);
  {const air=started&&P.mode==='robot'?P.pos.y-(P.gy??P.pos.y):0,fall=started&&P.vy<-5&&air>2.5?clamp((-P.vy-5)/22,0,1):0;camFallP=lerp(camFallP,.5*fall,1-Math.exp(-(fall>0?3:2)*dt))}
  const cpv=clamp(camPitchV+camFallP,-1.2,1.35);camDir.set(Math.sin(camYawV)*Math.cos(cpv),Math.sin(cpv),Math.cos(camYawV)*Math.cos(cpv));
  let rd=rayDist(camT,camDir,want);
  // showroom: a wall right behind would pull the camera into the robot, so it rises over the head until it has room
  if(started&&P.pos.x>20000&&rd<want){const fp=PL.H._fp,rr=((fp&&fp[(P.mode==="car"?"car":"robot")+s])||{r:2}).r,mn=Math.min(want,rr*1.6+1.2);
    for(let a=cpv+.15;rd<mn&&a<=1.45;a+=.15){camDir.set(Math.sin(camYawV)*Math.cos(a),Math.sin(a),Math.cos(camYawV)*Math.cos(a));rd=rayDist(camT,camDir,want)}}
  const dRay=Math.max(1.5,rd-.6);camDist=dRay<camDist||snap?dRay:lerp(camDist,dRay,1-Math.exp(-4*dt));const dd=camDist;
  camera.position.copy(camT).addScaledVector(camDir,dd);camera.position.y=Math.max(.6,camera.position.y);{const th=terrH(camera.position.x,camera.position.z,camT.y)+1.2;if(camera.position.y<th)camera.position.y=th}
  if(!SET.shake)shake=0;if(shake>0){camera.position.x+=(Math.random()-.5)*shake;camera.position.y+=(Math.random()-.5)*shake;shake=Math.max(0,shake-dt*1.8)}
  _cl.copy(camT);if(started&&typeof SET!=='undefined'&&SET.auto){const la=(P.mode==='car'?5.5:3)*s;_cl.x-=Math.sin(camYawV)*la;_cl.z-=Math.cos(camYawV)*la;_cl.y+=.4*s}{const ly=camL.y;camL.lerp(_cl,snap?1:1-Math.exp(-10*dt));camL.y=snap?_cl.y:lerp(ly,_cl.y,1-Math.exp(-35*dt))}
  camera.lookAt(camL);
  const fov=60+spdFov(PL)+(camera.aspect<1?14:0);/* upright: more of the street to the sides */if(snap){camera.fov=fov;camera.updateProjectionMatrix()}else if(Math.abs(camera.fov-fov)>.05){camera.fov=lerp(camera.fov,fov,1-Math.exp(-(fov>camera.fov?4:2.6)*dt));camera.updateProjectionMatrix()}
  if(eng){const on=P.mode==='car'||P.K<.98;eng.g.gain.setTargetAtTime(on?.035+P.carSpd*.0008:0,AC.currentTime,.1);eng.o.frequency.setTargetAtTime(38+P.carSpd*2.6,AC.currentTime,.08)}
  skyDome.position.copy(camera.position);worldTick(camera.position,dt);updParked(camera.position,dt);$('spd').textContent=(P.carSpd<-.5?'R ':'')+Math.round(Math.abs(P.carSpd)*4.2)+' km/h';if(P.mode==='car')updGauge(PL)}
// ---------- both robots exist from the start; the start screen decides who plays whom ----------
const ALL={};for(const t of['speed','mixer','g1','g2','g3','g4','g5']){ALL[t]=makeFighter(t);await ldStep()}
FIGHTERS.length=0;FIGHTERS.push(ALL.speed,ALL.mixer);ALL.speed.isPlayer=true;
for(const k in ALL)if(k!=='speed'&&k!=='mixer'){ALL[k].H.root.visible=false;resetFighter(ALL[k],90000,90000,0)}
// parked cars across the city use the mass-production vehicles: pose each one as a car once and bake it
{const V=[],paint=[];for(const k of['g1','g2','g3','g4','g5']){await ldStep();const F=ALL[k],P=F.P;P.K=0;P.mode='car';for(let i=0;i<45;i++){pose(F,.02);applyHero(F,.02)}
  await ldStep();let g=null;{const M=gcarMats(GRUNT[k]),c0=M.paint.color.clone(),t0=M.trim.color.clone();M.paint.color.set(GCITY[k]);M.trim.color.set(GCITY[k]).multiplyScalar(k==='g2'?.55:.42);/* the city's cars near by in their ordinary colours too, like the far ones */try{g=bakeCar(F)}catch(e){g=null}M.paint.color.copy(c0);M.trim.color.copy(t0)}V.push(g);paint.push(GCITY[k]||0x888888);resetFighter(F,90000,90000,0);for(let i=0;i<45;i++){pose(F,.02);applyHero(F,.02)}}
 await ldStep();buildParked(V,paint)}
// head hatch: each hood half (shoulder top, right where the head comes up) is cut in two along a line measured in robot pose.
// the inner piece (next to the head) drops under the outer piece and slides outward beneath it, opening a slot for the head,
// then slides back and rises flush once the head is through. the cut is exact, so the car mode has no gap.
const hatchSplit=(geo,M,sx,c)=>geoCut(geo,M,v=>v.x*sx-c);// returns [outerGeo, innerGeo] split at root-space plane x*sx = c (M: mesh -> root)
// the triangles of a geometry cut in two: rf gives the distance of a point (put into root space by M) from the cut; returns [side >= 0, side < 0]
function geoCut(geo,M,rf){const names=[],Z=[],P=geo.attributes&&geo.attributes.position,v=new V3();let W=0,n=0,D;
  if(P&&P.array){for(const k of['position','normal','uv','color'])if(geo.attributes[k]){names.push(k);Z.push(geo.attributes[k].itemSize);W+=geo.attributes[k].itemSize}
    const idx=geo.index?(geo.index.array||geo.index):null,S=names.map(k=>geo.attributes[k].array);n=idx?idx.length:P.count;D=new Float64Array(n*W);
    for(let q=0,o=0;q<n;q++){const i=idx?idx[q]:q;for(let k=0;k<S.length;k++){const A=S[k],s=Z[k];for(let m=0;m<s;m++)D[o++]=A[i*s+m]}}}
  else if(geo.tris){names.push('position');Z.push(W=3);D=[];for(const t of geo.tris)for(const p of t)D.push(p[0],p[1],p[2]);n=D.length/3}
  else return null;
  const R=new Float64Array(n),N=[0,0];for(let q=0;q<n;q++){const o=q*W;R[q]=rf(v.set(D[o],D[o+1],D[o+2]).applyMatrix4(M))}
  for(let t=0;t+2<n;t+=3){let a=0,b=0;for(let m=0;m<3;m++)if(R[t+m]>=0)a++;else if(R[t+m]<0)b++;N[0]+=a===2?2:a?1:0;N[1]+=b===2?2:b?1:0}
  const out=N.map(c=>c?Z.map(s=>new Float32Array(c*3*s)):null),at=[0,0],Q=new Float64Array(4*W);
  const put=(sd,A,o)=>{const O=out[sd],i=at[sd]++;for(let k=0;k<O.length;k++){const s=Z[k],B=O[k];for(let m=0;m<s;m++)B[i*s+m]=A[o++]}};
  for(let t=0;t+2<n;t+=3)for(let sd=0;sd<2;sd++){const a=sd?R[t]<0:R[t]>=0,b=sd?R[t+1]<0:R[t+1]>=0,c=sd?R[t+2]<0:R[t+2]>=0;if(!a&&!b&&!c)continue;if(a&&b&&c){for(let m=0;m<3;m++)put(sd,D,(t+m)*W);continue}
      let p=0;for(let m=0;m<3;m++){const i=t+m,j=t+(m+1)%3,x=m===0?a:m===1?b:c,y=m===0?b:m===1?c:a;if(x){for(let g=0;g<W;g++)Q[p*W+g]=D[i*W+g];p++}if(x!==y){const w=R[i]/(R[i]-R[j]);for(let g=0;g<W;g++)Q[p*W+g]=D[i*W+g]+(D[j*W+g]-D[i*W+g])*w;p++}}
      for(let m=1;m+1<p;m++){put(sd,Q,0);put(sd,Q,m*W);put(sd,Q,(m+1)*W)}}
  return out.map(O=>{if(!O)return null;const g=new THREE.BufferGeometry();names.forEach((k,i)=>g.setAttribute(k,new THREE.BufferAttribute(O[i],Z[i])));return g})}
// what is measured on a standing mass-production unit at load is measured in the square stand it was built for (clip asm), whatever its stand in the game looks like
const poseAsm=F=>{const M=MCLIP.base_g,q=M.idle;if(F.type!=='speed'&&M.asm)M.idle=M.asm;for(let i=0;i<45;i++){pose(F,.02);applyHero(F,.02)}M.idle=q};
for(const k of['speed','g1','g2','g3','g4','g5']){await ldStep();const F=ALL[k];if(!F)continue;const P=F.P,keep=[P.pos.x,P.pos.z,P.face];P.K=1;P.mode='robot';poseAsm(F);
  const H=F.H;H.root.updateMatrixWorld(true);
  // Chugo stands side on: his bonnet is measured along the chest, not along the way he faces, or the cut would move with the pose
  const inv=k==='speed'?new THREE.Matrix4().makeRotationX(-.12).multiply(H.bn.chest.matrixWorld.clone().invert()):H.root.matrixWorld.clone().invert();
  for(const idx of[5,15]){const p=H.parts[idx];if(!p)continue;const pts=[],meshes=[];
    p.g.traverse(o=>{if(!o.isMesh)return;const m=new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld),g=o.geometry,v=new V3();meshes.push([o,m]);
      if(g.attributes&&g.attributes.position&&g.attributes.position.getX){const A=g.attributes.position;for(let i=0;i<A.count;i++)pts.push(v.set(A.getX(i),A.getY(i),A.getZ(i)).applyMatrix4(m).clone())}
      else if(g.tris)for(const t of g.tris)for(const q of t)pts.push(new V3(q[0],q[1],q[2]).applyMatrix4(m))});
    if(pts.length<3)continue;const sx=Math.sign(pts.reduce((a,q)=>a+q.x,0))||1,mx=Math.max(...pts.map(q=>q.x*sx)),mn=Math.min(...pts.map(q=>q.x*sx));
    const c=mn+(mx-mn)*HATCH_CUT;
    const ip=pts.filter(q=>q.x*sx<c),y0=Math.min(...ip.map(q=>q.y)),y1=Math.max(...ip.map(q=>q.y));
    const sl=new THREE.Group();p.g.add(sl);const ginv=p.g.matrixWorld.clone().invert();let nIn=0,vent=null;
    for(const [o,m] of meshes){if(Array.isArray(o.material))continue;const r=hatchSplit(o.geometry,m,sx,c);if(!r)continue;
      const rel=new THREE.Matrix4().multiplyMatrices(ginv,o.matrixWorld);
      if(r[1]){const im=new THREE.Mesh(r[1],o.material);im.castShadow=o.castShadow;im.receiveShadow=o.receiveShadow;im.matrixAutoUpdate=false;im.matrix.copy?im.matrix.copy(rel):(im.matrix.elements=rel.elements.slice());nIn++;
        // Chugo's bonnet vent would lie squashed under the neck on the robot's chest top: it shows in car mode only
        // (a group of its own, because the detail levels switch the meshes themselves)
        if(k==='speed'&&o.material!==mCar&&o.material!==mCarLip){if(!vent){sl.add(vent=new THREE.Group());(H.root.userData.carOnly||(H.root.userData.carOnly=[])).push(vent)}vent.add(im)}else sl.add(im)}
      if(r[0])o.geometry=r[0];else o.parent.remove(o)}
    // drop = straight down by the inner piece's thickness (+ a hair), then slide outward by its width (+ a hair) under the outer piece
    const gi=p.g.matrix.clone().invert(),hp=new V3(sx*c,y1,0),L=q=>q.clone().applyMatrix4(gi),h0=L(hp);
    const dn=L(hp.clone().add(new V3(0,-(y1-y0)-.02,0))).sub(h0),out=L(hp.clone().add(new V3(sx*(c-mn+.03),0,0))).sub(h0);
    p.slide={g:sl,dn,out};H.hatch=true}
  resetFighter(F,keep[0],keep[1],keep[2])}
const bn_=(F,k,s)=>F.H.bn[k][s];
// ===== slabshot (mixer): the chassis is cut into pieces (MIXER_CUTS) that each move from their truck place to their robot place =====
{const F=ALL.mixer;if(F&&typeof MIXER_CUTS!=='undefined'){const P=F.P,keep=[P.pos.x,P.pos.z,P.face],H=F.H,pr=H.parts;P.K=0;P.mode='car';for(let i=0;i<45;i++){pose(F,.02);applyHero(F,.02)}
  H.root.updateMatrixWorld(true);const invR0=H.root.matrixWorld.clone().invert();
  const M0=pr.map(p=>p.g.matrix.clone());F.MX={M0,invR0};
  // generic plane split of one geometry (M: mesh -> root car space); returns [side n.v>=c, side n.v<c]
  const splitGeo=(geo,M,n,c)=>geoCut(geo,M,v=>v.dot(n)-c)||[geo,null];
  {const p=pr[7],gwi=p.g.matrixWorld.clone().invert(),src=[];
    p.g.traverse(o=>{if(o.isMesh&&o.visible&&!Array.isArray(o.material))src.push({o,geo:o.geometry,M:new THREE.Matrix4().multiplyMatrices(invR0,o.matrixWorld),rel:new THREE.Matrix4().multiplyMatrices(gwi,o.matrixWorld)})});
    for(const nm in MIXER_CUTS){const L=MIXER_LAYOUT[nm];if(!L)continue;const g=new THREE.Group();g.matrixAutoUpdate=false;H.root.add(g);
      for(const s of src){let geo=s.geo;for(const [nv,c] of MIXER_CUTS[nm]){if(!geo)break;geo=splitGeo(geo,s.M,new V3(...nv),c)[0]}
        if(geo){const m=new THREE.Mesh(geo,s.o.material);m.castShadow=true;m.receiveShadow=s.o.receiveShadow;m.matrixAutoUpdate=false;m.matrix.copy(s.rel);g.add(m);
          // the drum pedestal's front plate reaches into the driver's cab: it is there once the cab interior is gone
          if(nm==='ped'&&s.o.material===MIX_MAT.paint)(H.root.userData.rob||(H.root.userData.rob=[])).push(m)}}
      const bone=mixerBone(H.bn,L.b),q={g,bone,w0:.3,w1:.75,name:nm,carM:p.carM.clone(),pR:new V3(...L.p),qR:new Q4(...L.q),sR:new V3(1,1,1),pC:new V3(),qC:new Q4(),sC:new V3()};
      new THREE.Matrix4().multiplyMatrices(invR0,bone.matrixWorld).invert().multiply(M0[7]).decompose(q.pC,q.qC,q.sC);pr.push(q)}
    p.skip=true;p.g.visible=false}
  // drum core: not needed, the two drum halves close with no gap
  pr[10].skip=true;pr[10].g.visible=false;
  resetFighter(F,keep[0],keep[1],keep[2])}}
resetFighter(ALL.speed,ARENA.x+5,ARENA.z,-PI/2);resetFighter(ALL.mixer,ARENA.x-5,ARENA.z,PI/2);

for(const k in ALL){await ldStep();panelForms(ALL[k].H)}
// ---------- performance: small robot parts cast no shadow ----------
{const _bs=new V3(),_v1t=new V3(),_q1t=new Q4();for(const k in ALL){await ldStep();const H=ALL[k].H;H.root.updateMatrixWorld(true);
  H.root.traverse(o=>{if(!o.isMesh||!o.geometry)return;const g=o.geometry;if(!g.boundingSphere)g.computeBoundingSphere();if(!g.boundingSphere)return;o.matrixWorld.decompose(_v1t,_q1t,_bs);
    const r=g.boundingSphere.radius*Math.max(_bs.x,_bs.y,_bs.z)/(H.root.scale.x||1);if(r<.45)o.castShadow=false});H.lod=0}}
for(const k in ALL){const H=ALL[k].H;H.MCH=[];H.root.traverse(o=>{if(o.userData.mech)H.MCH.push(o)});hideRest(H.root)}
// No part of a robot is ever hidden for being far away (wheels, waist and head went missing); only the finest of the machinery inside gets its light version.
function robotLod(F){const H=F.H;if(!H.MCH||!H.root.visible)return;const d=camera.position.distanceTo(F.P.pos)/H.HSC,l=d>(H.lod?66:72)?1:0;if(l===H.lod)return;H.lod=l;for(const o of H.MCH)o.userData.far=l}
