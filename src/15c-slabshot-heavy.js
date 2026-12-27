// ---------- Slabshot's two big ones (V404): the shoulder charge (attack while running) and the blow he winds up (attack held down) ----------
// Charge `hvRam`: he lowers the left shoulder and runs; whoever he meets hangs on his forearm (P.rid) and is driven along until a wall stops both, then sits
// in the wall (P.emb). Without a wall he throws him off. P.rm: {k: 0 runs, 1 drives him, 2 over}. The legs are the running ones (19), the clip has the rest.
// Wound-up blow `hvPow`: grows out of the first forearm swing when the button is still down as the arm is drawn back; the clip waits at POW.h until it is let go.
// Whoever is hit flies to a wall, if there is one within reach, and sits in it. clips: slab_moves / wPin / wRide in tools/motion-blender/clips.py
const RAM={hold:.3,car:.46,v:1.5,max:.95,carry:1,d0:2.15,tell:.5,wall:32,kn:.92/* how high the knees come */,in:.13/* s: how long before he meets him the shoulder goes in */},POW={at:.26,h:.45,full:1,max:2.4,wall:50},PIN={t:.9,y:1,d:.95};
const _hvP=new V3();
const ramOk=(F,d,sp)=>F.H.MIX&&F.P.K>.95&&!legArm(F)&&(F.P.aiRam||sp>F.S.walk*1.15&&F.inp.mag>.5&&d>2.1);
function ramStart(F){const P=F.P,O=opp(F),i=F.inp;let a=P.face;if(F.isPlayer&&i.mag>.3)a=Math.atan2(i.x,i.z);let q=a;
  // at an enemy who is roughly where he runs to
  if(O&&O.P.hp>0){const b=Math.atan2(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z);if(!F.isPlayer||Math.abs(angD(a,b))<.8&&O.P.pos.distanceTo(P.pos)<45)q=b}
  P.face=q;P.rm={k:0,t:0,c:0,T:null,set:new Set(),tell:P.aiRam?RAM.tell:0,v0:Math.hypot(P.vel.x,P.vel.z),x:P.pos.x,z:P.pos.z,st:0,sk:0,n:0};P.aiRam=0}
function ramEnd(F,v){const P=F.P,R=P.rm;R.k=2;P.st=Math.max(P.st,RAM.car);P.vel.multiplyScalar(v)}
function ramUpd(F,dt){const P=F.P,R=P.rm,s=F.H.HSC,M=HMV.hvRam;
  if(R.k===2){P.st+=dt;P.vel.multiplyScalar(Math.pow(.015,dt));if(P.st>=M.d){P.state='move';P.step=0;P.rm=null}return}
  if(R.tell>0){R.tell-=dt;P.st=Math.min(.16,P.st+dt*.5);P.vel.multiplyScalar(Math.pow(.001,dt));const O=opp(F);if(O)P.face=lerpAng(P.face,Math.atan2(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z),1-Math.exp(-7*dt));if(Math.random()<dt*14)fxDust(P.pos.x-Math.sin(P.face)*s,P.gy+.05,P.pos.z-Math.cos(P.face)*s,2.4,.6);R.x=P.pos.x;R.z=P.pos.z;return}
  P.st=Math.min(R.k?RAM.car:RAM.hold,P.st+dt);R.t+=dt;
  // he can be steered, not turned
  {const i=F.inp,O=R.T||opp(F);let w=null,r=1.1;if(F.isPlayer&&i.mag>.3){w=Math.atan2(i.x,i.z);r=1.3}if(!R.k&&O&&O.P.hp>0){const b=Math.atan2(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z);if(Math.abs(angD(P.face,b))<.5){w=b;r=F.isPlayer?2.2:1.1}}
    if(w!==null)P.face+=clamp(angD(P.face,w),-r*dt,r*dt)}
  const f=fwd(F),V=lerp(Math.max(R.v0,F.S.walk),F.S.run*RAM.v,ss(0,.32,R.t));
  // what he really got on: something solid in front of him ends it
  const got=((P.pos.x-R.x)*f.x+(P.pos.z-R.z)*f.z)/dt;R.x=P.pos.x;R.z=P.pos.z;R.st=R.t>.12&&got<V*.3?R.st+dt:0;P.vel.x=f.x*V;P.vel.z=f.z*V;
  R.sk+=V*dt;if(R.sk>1.9){R.sk=0;R.n++;const x=P.pos.x-f.x*.6*s,z=P.pos.z-f.z*.6*s;fxDust(x,P.gy+.05,z,2.6,.6);strike(P.pos.x+f.x*2.4*s,P.pos.y+1.6*s,P.pos.z+f.z*2.4*s,1.8*s,f.x,f.z,26,6);
    if(R.T){const t=R.T.P;sparks2(t.pos.x,t.gy+.15,t.pos.z,-f.x*.4,.5,-f.z*.4,6,8,.7)}}
  const L=opponentsOf(F),y=P.pos.y+3.1*s;{let on=!!R.k;for(const T of L){if(on||T.P.hp<=0)continue;const dx=T.P.pos.x-P.pos.x,dz=T.P.pos.z-P.pos.z,al=dx*f.x+dz*f.z;on=al>0&&Math.abs(dx*f.z-dz*f.x)<2.2*s&&al<RAM.d0*s+V*RAM.in}R.s=appr(R.s||0,on?1:0,dt/RAM.in)}
  for(const T of L){const t=T.P,dx=t.pos.x-P.pos.x,dz=t.pos.z-P.pos.z,al=dx*f.x+dz*f.z,la=dx*f.z-dz*f.x;if(T===R.T||R.set.has(T)||t.hp<=0||!T.H.root.visible||t.thr||t.emb||/^(down|getup|held)$/.test(t.state)||al<0||al>(RAM.d0+(R.k?1.3:.12))*s||Math.abs(la)>1.45*s||Math.abs(t.pos.y-P.pos.y)>2.6*s)continue;
    R.set.add(T);const x=t.pos.x-f.x*T.H.HSC*.7,z=t.pos.z-f.z*T.H.HSC*.7,yb=Math.min(y,t.pos.y+3.3*T.H.HSC);
    if(R.k){const q=la<0?-1:1;hitFx('body',()=>damage(F,T,34,new V3(f.x*.5+f.z*q*.86,0,f.z*.5-f.x*q*.86),'heavy',x,y,z,'side'));continue}
    const car=t.mode!=='robot',bl=!car&&blowBlocked(F,T,yb),hp0=t.hp,ok=damage(F,T,bl?70:M.dmg,f,bl?'block':'heavy',x,y,z,'body');P.st=RAM.hold;
    hitstop=Math.max(hitstop,.07);shake=Math.max(shake,.5);try{sfx.slam();sfx.crash()}catch(e){}strike(x,y,z,2*s,f.x,f.z,30,7);
    if(bl){backLater(F,T,f,6*s);ramEnd(F,.12);return}
    if(!ok||car||t.hp<=0||t.state!=='hurt'){ramEnd(F,.35);return}
    if(t.conc>0)breakCrust(T);R.k=1;R.c=0;R.T=T;t.rid=F;t.hurtT=9;t.st=0;t.kb=0;t.vel.set(0,0,0)}
  if(R.k){const T=R.T,t=T.P;R.c+=dt;if(t.rid!==F){ramEnd(F,.35);return}
    _hvP.set(t.pos.x+f.x*.35,t.pos.y,t.pos.z+f.z*.35);const h=collide(_hvP,1.2*T.H.HSC,LDG,3*T.H.HSC);
    if(h&&h.x*f.x+h.z*f.z<-.45){ramWall(F,T,h,V);return}
    if(R.c>RAM.carry||R.st>.1||R.c>.1&&P.pos.distanceTo(t.pos)<RAM.d0*.72*s/* he hangs on a corner */){ramOff(F,T,f);return}}
  else if(R.st>.07){const x=P.pos.x+f.x*2*s,z=P.pos.z+f.z*2*s;fxDust(x,P.gy+.05,z,5,.9);fxStones(x,y,z,10,8,.14);strike(x,y,z,2*s,f.x,f.z,34,8);shake=Math.max(shake,.45);try{sfx.slam()}catch(e){}ramEnd(F,-.12)}
  else if(R.t>RAM.max)ramEnd(F,.6)}
// into the wall with him, his whole weight behind it
function ramWall(F,T,h,V){const P=F.P,t=T.P,f=new V3(-h.x,0,-h.z),q=T.H.HSC,x=t.pos.x-h.x*q,z=t.pos.z-h.z*q,y=t.pos.y+3*q;t.rid=null;t.st=0;t.hurtT=.5;hitFx('body',()=>damage(F,T,96,f,'heavy',t.pos.x,y,t.pos.z,'body'));
  wallBang(x,y,z,h,t);if(CB.on&&!CB.tr)cbHit(x,y,z,3,f.x,f.z,40,F);if(t.hp<=0){t.thr=null;t.deathT=Math.min(t.deathT||.08,.08)}else if(!wallPin(T,h)){/* no wall high or flat enough: he goes down at the foot of it */t.state='down';t.st=0;t.react=null;t.faceTo=null;t.vel.set(h.x*4,0,h.z*4);t.vy=3}hitstop=Math.max(hitstop,.1);shake=Math.max(shake,.8);if(CB.on)cbSlow(.3,.4);ramEnd(F,-.06)}
function ramOff(F,T,f){const t=T.P,P=F.P,s=T.H.HSC;t.rid=null;t.st=0;t.hurtT=.4;P.thrT=-99;t.hvT=RAM.wall;hitFx('body',()=>damage(F,T,70,f,'down',t.pos.x-f.x*s*.6,t.pos.y+3.2*s,t.pos.z-f.z*s*.6,'push'));t.hvT=0;shake=Math.max(shake,.5);hitstop=Math.max(hitstop,.06);try{sfx.slam()}catch(e){}ramEnd(F,.3)}
// the one on his forearm, every step
function rideTick(F,dt){const P=F.P,A=P.rid,a=A.P;if(a.state!=='atkH'||!a.rm||a.rm.T!==F||a.rm.k!==1||P.hp<=0||P.state!=='hurt'){P.rid=null;if(P.state==='hurt'){P.st=0;P.hurtT=.4}return false}
  const s=A.H.HSC,f=fwd(A),k=1-Math.exp(-30*dt);P.st+=dt;P.face=lerpAng(P.face,Math.atan2(-f.x,-f.z),k);P.vel.set(a.vel.x,0,a.vel.z);P.vy=0;P.fall=appr(P.fall,0,dt*4);
  {/* led by the way he makes meanwhile, or he would sink into him */const h=RAM.d0*s,v=1/30;P.pos.x=lerp(P.pos.x,a.pos.x+f.x*h+a.vel.x*v,k);P.pos.z=lerp(P.pos.z,a.pos.z+f.z*h+a.vel.z*v,k)};P.gy=groundAt(P.pos.x,P.pos.z,P.pos.y+1);P.pos.y=lerp(P.pos.y,P.gy,1-Math.exp(-14*dt));P.wasAir=false;ploughFx(F,dt);hvTimers(P,dt);return true}
const hvTimers=(P,dt)=>{P.comboT-=dt;P.lag=P.lag>P.hp?Math.max(P.hp,P.lag-dt*(P.comboT>0?60:420)):P.hp};
// ---- in the wall ----
function wallBang(x,y,z,n,t){const k=thrNear(t.pos);fxDust(x+n.x,t.gy+.05,z+n.z,6,1);fxStones(x+n.x*.6,y,z+n.z*.6,18,11,.2);puff(x+n.x,y,z+n.z,4,5,1.5);try{sfx.slam();sfx.crash()}catch(e){}shake=Math.max(shake,.7*k)}
const hvTall=(c,y)=>!c.cam&&!c.nc&&(c.h??1.8)>y+9&&(c.y0||0)<y+4;
// The face that is really seen: the pylons of the avenue have a foot, wings and a slot of light between them. Rays from in front along the row of places
// k (m to the side of x,z) -> [depth from there or null]; null where there is no pylon
const _hvR=new THREE.Raycaster(),_hvM=new THREE.Mesh();
function pylonFace(x,z,n,y,K){if(!CB.on||!GAV.pm)return null;const[r,u]=cbR(x,z),i=Math.round((r-GAV.R0)/GAV.L-.5),k=i*2+(u>0?0:1),M=GAV.py[k];if(!M||i<0||Math.abs(r-(GAV.R0+(i+.5)*GAV.L))>11||Math.abs(Math.abs(u)-GAV.PX)>11||CBK.py.get(k)?.f)return null;
  return K.map(q=>{_hvR.ray.origin.set(x+n.x*5+n.z*q,y,z+n.z*5-n.x*q);_hvR.ray.direction.set(-n.x,0,-n.z);_hvR.near=0;_hvR.far=16;let b=null;for(const I of GAV.pm){_hvM.geometry=I.geometry;_hvM.material=I.material;_hvM.matrixWorld.multiplyMatrices(I.matrixWorld,M);const L=[];_hvM.raycast(_hvR,L);for(const h of L)if(b===null||h.distance<b)b=h.distance}return b===null?null:b-5})}
// how the robot sits in the wall: against a flat piece as wide as he is, the nearest one
function wallPin(T,n){const P=T.P,s=T.H.HSC,gy=P.gy||0;if(!mclip(T,'wPin')||P.armLost>1||P.legLost)return false;let c=null,x=P.pos.x,z=P.pos.z;
  /* straight behind him, or a little to the side where only the foot of a pylon was in his way */for(const q of[0,1,-1,2,-2,3,-3])for(let d=0;d<6*s&&!c;d+=.08){x=P.pos.x-n.x*d+n.z*q;z=P.pos.z-n.z*d-n.x*q;nearCols(x,z,o=>{if(!c&&!o.r&&hvTall(o,gy)&&colOver(o,x,z,.01))c=o})}
  if(!c)return false;const y0=(c.y0||0)>gy+1?(c.y0||0)+.25:gy+PIN.y,K=[];for(let k=-9;k<=9;k++)K.push(k);const D=pylonFace(x,z,n,y0+3*s,K);
  if(D){let b=null,bs=1e9;for(let i=1;i<18;i++){const d=D[i];if(d===null)continue;let w=0;while(i-w-1>=0&&i+w+1<19&&D[i-w-1]!==null&&D[i+w+1]!==null&&Math.abs(D[i-w-1]-d)<.32&&Math.abs(D[i+w+1]-d)<.32)w++;const q=Math.abs(K[i])+Math.max(0,d)*.7-Math.min(w,3)*.8;if(w>0&&q<bs){bs=q;b=[K[i],Math.min(...D.slice(i-w,i+w+1)),w]}}
    if(!b)return false;x+=n.z*b[0]-n.x*b[1];z+=-n.x*b[0]-n.z*b[1]}
  P.emb={n:{x:n.x,z:n.z},c,h:c.h,x0:P.pos.x,y0:P.pos.y,z0:P.pos.z,x:x+n.x*PIN.d*s,y:Math.max(y0,Math.min(P.pos.y,y0+2)),z:z+n.z*PIN.d*s,wx:x,wz:z,v:0};
  P.thr=null;P.state='hurt';P.react='body';P.st=0;P.hurtT=PIN.t;P.kb=0;P.vel.set(0,0,0);P.vy=0;P.queued=false;P.faceTo=null;return true}
function embTick(F,dt){const P=F.P,e=P.emb;if(P.state!=='hurt'||P.hp<=0||e.c.h!==e.h){P.emb=null;return false}
  P.st+=dt;const k=ss(0,.1,P.st);P.vel.set(0,0,0);P.vy=0;P.fall=appr(P.fall,0,dt*9);P.face=lerpAng(P.face,Math.atan2(e.n.x,e.n.z),1-Math.exp(-30*dt));P.pos.x=lerp(e.x0,e.x,k);P.pos.z=lerp(e.z0,e.z,k);hvTimers(P,dt);
  const g=P.gy=groundAt(e.x+e.n.x,e.z+e.n.z,e.y+1),u=P.st-(P.hurtT-.32);
  if(u>0){/* he comes out of it and drops to his feet */e.v+=GRAV*.7*dt;P.pos.y=Math.max(g,P.pos.y+e.v*dt);const w=ss(0,.3,u);P.pos.x=e.x+e.n.x*1.1*w*F.H.HSC;P.pos.z=e.z+e.n.z*1.1*w*F.H.HSC;if(!e.d&&P.pos.y<=g+.01){e.d=1;fxDust(P.pos.x,g+.05,P.pos.z,3.2,.7);fxStones(e.x,e.y+2,e.z,8,5,.13);try{sfx.land()}catch(q){}}}else P.pos.y=lerp(e.y0,e.y,k);
  if(P.st>=P.hurtT){P.emb=null;P.state='move';P.wasAir=false;P.inv=.35;P.vel.set(e.n.x*3,0,e.n.z*3)}return true}
// a wall in front of a robot that is thrown the way a: {a, d}, the nearest and least to the side
function hvWall(P,a,far,w){let b=null,bs=1e9;const y=P.gy||0;for(let i=-6;i<=6;i++){const q=a+i/6*w,x=Math.sin(q),z=Math.cos(q);for(let d=4;d<far&&d+Math.abs(i)*2.5<bs;d+=1){let on=false;const X=P.pos.x+x*d,Z=P.pos.z+z*d;nearCols(X,Z,c=>{if(!on&&!(c.r&&c.r<1.5)&&hvTall(c,y)&&colOver(c,X,Z,.1))on=true});if(on){bs=d+Math.abs(i)*2.5;b={a:q,d};break}}}return b}
// ---- winding up ----
function powUpd(F,dt){const P=F.P,s=F.H.HSC,i=F.inp;if(P.mv==='hvSwat'){if(P.step===0&&P.pwH){if(!i.ah)P.pwH=false;else if(P.st>=POW.at&&!P.hitDone){P.mv='hvPow';P.st=0;P.pw=0;P.pwK=0;P.stride=false;P.chain=['hvPow'];P.queued=false;try{tone(60,.7,'sawtooth',.05,95)}catch(e){}}}return false}
  if(P.mv!=='hvPow'||P.pwK)return false;P.pw+=dt;P.vel.multiplyScalar(Math.pow(.004,dt));const O=opp(F);if(O&&O.P.hp>0&&P.pw<.5){/* a step back: room for the arm he holds out */const f=fwd(F),g=3.3*s-O.P.pos.distanceTo(P.pos);if(g>0){const v=Math.min(g*9,9);P.vel.x=-f.x*v;P.vel.z=-f.z*v}}if(O&&O.P.hp>0)P.face=lerpAng(P.face,Math.atan2(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z),1-Math.exp(-9*dt));
  if(P.st<.3)P.st+=dt;else if(i.ah&&P.pw<POW.max){P.st=.3+(POW.h-.3)*(1-Math.exp(-(P.pw-.3)*3));
    // the road under him feels it
    const k=clamp(P.pw/POW.full,0,1);if(Math.random()<dt*(5+12*k)){const a=Math.random()*6.28,r=(1+Math.random())*s;fxStones(P.pos.x+Math.cos(a)*r,P.gy,P.pos.z+Math.sin(a)*r,1,2+3*k,.09);if(Math.random()<.4)fxDust(P.pos.x+Math.cos(a)*r,P.gy+.05,P.pos.z+Math.sin(a)*r,1.8,.4)}
    if(F.isPlayer)shake=Math.max(shake,.05*k);if(P.pw>=POW.full&&P.pw-dt<POW.full){fxDust(P.pos.x,P.gy+.05,P.pos.z,4.5,.8);if(F.isPlayer)shake=Math.max(shake,.22);try{clank(150,0,.13)}catch(e){}}}
  else{P.pwK=clamp(P.pw/POW.full,.45,1);P.st=POW.h;P.thrT=-99;fxDust(P.pos.x-Math.sin(P.face)*s,P.gy+.05,P.pos.z-Math.cos(P.face)*s,4,.8);try{sfx.swing()}catch(e){}return false}
  return true}
// the enemy Slabshot: from some way off the charge (he scrapes the ground first), close by now and then the long wind-up
function hvAI(F,d,dt){const P=F.P,a=F.ai,i=F.inp;if(F.kit!=='mixer'||F.isPlayer||P.mode!=='robot')return;a.hvT=(a.hvT??4)-dt;if(a.pwT>0){a.pwT-=dt;i.ah=true}
  if(a.dpT>0){a.dpT-=dt;if(P.state==='move'&&P.pos.y>(P.gy||0)+3&&P.vy<9){a.dpT=0;i.a=1;return}}/* off the ground: now he lets himself fall (15d) */
  if(P.state!=='move'||P.wasAir||P.K<.95||a.wait||a.hvT>0||G.state!=='fight')return;const s=F.H.HSC,O=opp(F);
  if(O.P.mode==='robot'&&O.P.state!=='down'&&d>3.4*s&&d<8*s&&(a.hvK=(a.hvK||0)+1)%2===0){i.j=1;i.a=0;a.dpT=.8;a.hvT=7+Math.random()*4;return}
  if(O.P.mode==='robot'&&O.P.state!=='down'&&d>4.6*s&&d<12*s){const f=[(O.P.pos.x-P.pos.x)/d,(O.P.pos.z-P.pos.z)/d];let ok=Math.abs(O.P.pos.y-P.pos.y)<1.5;for(let q=2*s;ok&&q<d-2;q+=1.5)nearCols(P.pos.x+f[0]*q,P.pos.z+f[1]*q,c=>{if(ok&&!c.cam&&(c.h??1.8)>P.pos.y+1&&(c.y0||0)<P.pos.y+8&&colOver(c,P.pos.x+f[0]*q,P.pos.z+f[1]*q,2))ok=false});
    if(ok){P.aiRam=1;i.a=1;a.hvT=8+Math.random()*5}else a.hvT=1}
  else if(d<4*s&&Math.random()<dt*1.5){i.a=1;i.ah=true;a.pwT=1.15;a.hvT=8+Math.random()*4}}
