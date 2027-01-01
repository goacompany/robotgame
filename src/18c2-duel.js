// ---------- Gladion against a Force: exchanges (08i2, tools/motion-blender/zzz-film) ----------
// Both bodies were made together in Blender, but what is played are short pieces (DUP), one at a time, and who begins differs:
//   open   Gladion: a slash on the run, and with a second press the turning slash and the kick
//   blows  the Force: two fast blows; golden flash, the attack button parries each, the front kick follows by itself
//   slam   the Force: a leap with both fists, held for a moment that is different every time; red flash, the jump button dodges over to the side, a press then is the kick from behind
//   shots  the Force: guns from afar; golden flash, the attack button strikes the shots aside, a press then is the cut from below
//   daze   he has had enough of it (P.dz) and sways on his feet; the attack button then is the low sweep and the heel (groggy), or, when he is weak (balExec), the cut through the waist (last)
// While the Force winds up, Gladion is free and walks where he likes: he is in the piece only from the press on. Without it the blow lands, if he still stands there.
// State 'atkG' with P.due on Gladion, 'held' with the same P.due on the Force. All times are frames of the data. X.te / X.ta: where the two are in it, X.o: where
// the scene stands, X.f0: which way it runs, X.cE / X.cA: how far each stood from his mark when he came in (worn off by the first contact)
// gates g: w: from here it counts, hit: the blow lands (k: button that answers), or c: a press by e goes on, else both are let go
const DUP={
  open:{g:[{w:69,c:1,e:82,k:'a'}],ea:128,fa:150,ee:150},
  blows:{a:175,e:156,d:[3.4,8.2],g:[{w:175,hit:192,k:'a',dmg:90,r:'head'},{w:206,hit:219,k:'a',dmg:120,r:'body'}],ea:256,fa:284,ee:284,so:228},
  slam:{a:305,e:284,d:[5.4,12],g:[{w:305,hit:332,k:'j',dmg:170,r:'body'},{w:339,c:1,e:353,k:'a'}],ea:376,fa:405,ee:408,so:350},
  shots:{a:418,e:410,d:[5.2,14],g:[{w:418,hit:432,k:'a',dmg:70,r:'body'},{w:461,c:1,e:480,k:'a'}],ea:517,fa:538,ee:540,so:474},
  film:{g:[[24,140,150],[150,274,284],[284,398,408],[408,536,546]].map(([s,w,e])=>({s,w,c:1,e,k:'a'})),ea:690,fa:712,ee:716},
  daze:{e:546,g:[]},
  groggy:{g:[],ea:690,fa:712,ee:716},
  last:{g:[],ea:834,fa:909,ee:1e9}};
// foe: the Forces begin pieces too, with the flash, the parry and the sway (daze). Off: the user wants to strike with the button alone, as before; the Forces fight by their own rules (17a)
const DUE={foe:false,near:3.2,far:13,daze:2.5,T:4.2};
const _duQ=new Q4(),_duR=new Q4(),_duE=new THREE.Euler(),_duM=new THREE.Matrix4(),_duN=new THREE.Matrix4(),_duI=new THREE.Matrix4(),_duA=new V3(),_duB=new V3(),_duC=new V3(),_duU=new Q4();
// a point of the scene in the world: x to Gladion's right, z ahead of him (units of his size)
function dueW(X,x,y,z,o){const c=Math.cos(X.f0),n=Math.sin(X.f0),s=X.s;return(o||new V3()).set(X.o.x+(x*c+z*n)*s,X.o.y+y*s,X.o.z+(z*c-x*n)*s)}
const dueAt=(R,t,j)=>{const q=clamp(t,0,DUEL.n-1),i=Math.min(DUEL.n-2,q|0),a=R[i*DUEL.w+j];return a+(R[(i+1)*DUEL.w+j]-a)*(q-i)};
// back from the world to the scene
const dueL=(X,p)=>{const c=Math.cos(X.f0),n=Math.sin(X.f0),x=(p.x-X.o.x)/X.s,z=(p.z-X.o.z)/X.s;return[x*c-z*n,x*n+z*c]};
const dueOn=X=>X.A.P.due===X;
function dueFree(X,x,z,r){const p=dueW(X,x,0,z,_duA);if(Math.abs(groundAt(p.x,p.z,X.o.y+1)-X.o.y)>.3)return false;return hldFree(p.x,p.z,X.o.y,r*X.s,X.s)}
const dueAble=F=>{const P=F.P;return F===FIGHTERS[0]&&F.type==='speed'&&!G.free&&G.state==='fight'&&!(CB.on&&CB.tr)&&P.hp>0&&P.mode==='robot'&&!P.wasAir&&P.K>=.95&&!P.armLost&&!P.legLost&&!P.emb&&!P.rid&&!P.held&&!P.thr&&!(P.conc>0)&&!(P.climbW>0)&&/^(move|guard|atk[HSA]|dash|hurt)$/.test(P.state)};
const dueFoeOk=(E,y)=>{const e=E.P;return/^g/.test(E.type)&&e.hp>0&&e.mode==='robot'&&e.K>=.95&&!/^(down|getup|held|stun|dash)$/.test(e.state)&&!e.thr&&!e.held&&!e.due&&!e.emb&&!e.rid&&!e.armLost&&!e.legLost&&!(e.climbW>0)&&!e.wasAir&&!(e.conc>0)&&E.H.root.visible&&!E.wreck&&!E.split&&Math.abs(e.pos.y-y)<=.3};
// the scene A, T in it: k: piece, a, e: frames the two begin at. It is laid so that Gladion's mark at a is where he stands and the Force is in the right direction from it
function dueNew(k,A,T,a,e){const P=A.P,t=T.P,s=A.H.HSC,X={k,D:DUP[k],A,T,s,f0:0,o:new V3(0,P.gy??P.pos.y,0),ta:a,te:e,g:0,pr:0,cA:[0,0],cE:[0,0],a0:a,e0:e,wA:a+1,wE:e+1,ev:new Set(),fatal:false,slow:0,j:0,tp:1};
  const ax=dueAt(DUEL.A,a,0),az=dueAt(DUEL.A,a,1),ex=dueAt(DUEL.E,e,0),ez=dueAt(DUEL.E,e,1);X.f0=Math.atan2(t.pos.x-P.pos.x,t.pos.z-P.pos.z)-Math.atan2(ex-ax,ez-az);dueLay(X,a,P.pos);const l=dueL(X,t.pos);X.cE=[l[0]-ex,l[1]-ez];return X}
function dueLay(X,a,p){const q=dueW(X,dueAt(DUEL.A,a,0),0,dueAt(DUEL.A,a,1),_duA);X.o.x+=p.x-q.x;X.o.z+=p.z-q.z}
const dueWay=(X,a,b)=>{for(let f=a;f<=b;f+=12)for(const R of[DUEL.A,DUEL.E])if(!dueFree(X,dueAt(R,f,0),dueAt(R,f,1),1.1))return false;return true};
function dueTake(X){const t=X.T.P;t.state='held';t.held=null;t.hold=null;t.due=X;t.psT=0;t.st=0;t.vel.set(0,0,0);t.vy=0;t.kb=0;t.queued=false;t.landT=0;t.fireT=0;t.can=t.blade=t.gun=false;t.act=null;dueSnap(X.T)}
function dueJoin(X){const F=X.A,P=F.P;P.state='atkG';P.st=0;P.due=X;P.queued=false;P.hitDone=false;P.step=0;P.pin=P.grab=P.act=P.hold=null;P.vel.set(0,0,0);P.kb=0;if(!P.blade)bladeSfx(1);P.blade=true;P.gun=P.can=false;P.bladeT=3.2;P.ms=1;dueSnap(F);X.pa=P.pos.clone();X.j=0}
// Gladion begins (attack button): the whole film of the fight (tools/motion-blender/zzz-film) in its order, both sides of it. Every press is the next exchange (DUF);
// pressed while one still runs, the next follows without a break (gates of DUP.film), else both are let go and the next press takes it up where it was left (T.P.duF).
// DUF: frames he may come in at (by the distance), until when the way to the marks is made up, who makes it (0 Gladion, 1 the Force), the end
const DUF=[[24,50,57,0,140],[150,175,190,1,274],[284,308,330,1,398],[408,424,496,0,536],[546,594,615,0,690],[742,770,780,0,806]];
function dueTry(F){const P=F.P,s=F.H.HSC;if(!dueAble(F))return false;
  const f=fwd(F);let T=null,bs=1e9;for(const E of opponentsOf(F)){const X=E.P.due,dz=X&&X.A===F&&!dueOn(X)&&(X.k==='daze'||X.g>=X.D.g.length||X.solo)&&!(X.k==='film'&&X.te>620);if(!dz&&!dueFoeOk(E,P.pos.y)||dz&&E.P.hp<=0||!dz&&E.P.inv>0)continue;
    const dx=E.P.pos.x-P.pos.x,dz_=E.P.pos.z-P.pos.z,d=Math.hypot(dx,dz_)/s,c=(dx*f.x+dz_*f.z)/(d*s||1);if(d>DUE.far||d<.6)continue;const q=d+(1-c)*5-(dz&&X.k==='daze'?8:0);if(q<bs){bs=q;T=E}}
  // he still lies there or gets up: the press counts as soon as he stands (duePress)
  if(!T){for(const E of opponentsOf(F)){const e=E.P;if(e.hp>0&&e.duF>0&&(e.inv>0||/^(down|getup|held)$/.test(e.state))&&Math.hypot(e.pos.x-P.pos.x,e.pos.z-P.pos.z)<7*s){P.duW=[E,time+3];return true}}return false}
  const t=T.P,d=Math.hypot(t.pos.x-P.pos.x,t.pos.z-P.pos.z)/s,dazed=t.due&&t.due.k==='daze',weak=(dazed||!DUE.foe)&&dueWeak(T);
  if(DUE.foe&&!dazed&&time<(t.opT||0)&&!t.due&&dueFoe(T,F,d*s,0,true,true))return true;
  // he comes in at the frame at which the two are as far from each other as they are now
  const n=weak?5:t.duF|0;for(const k of[...new Set([n,0,4])]){const[a,b,h,who,z]=DUF[k];let f0=a,bd=1e9;for(let q=a;q<=b;q++){const D=Math.hypot(dueAt(DUEL.A,q,0)-dueAt(DUEL.E,q,0),dueAt(DUEL.A,q,1)-dueAt(DUEL.E,q,1)),e=Math.abs(D-d);if(e<bd-.02){bd=e;f0=q}}
    // laid so that Gladion is on his mark and the Force in the right direction: cE is how far off his own he is. Where Gladion goes in, the scene is at the Force and he has the way; one who stands too near is pushed back
    const X=dueNew(k>4?'last':'film',F,T,f0,f0);if(!who){const D=Math.hypot(dueAt(DUEL.A,f0,0)-dueAt(DUEL.E,f0,0),dueAt(DUEL.A,f0,1)-dueAt(DUEL.E,f0,1)),near=k===3?Math.max(0,D-d):k===4?0:Math.max(0,DUE.near-d);
      if(!near||d>D){const x=X.cE[0],y=X.cE[1],p=dueW(X,x,0,y,_duB);X.o.x=p.x;X.o.z=p.z;X.cE=[0,0];X.cA=[-x,-y]}}
    X.wA=h;X.wE=k===3?440:h;if(!dueWay(X,f0,z))continue;
    X.g=k;X.m=.85*T.S.hp/(600*balBig(T)*T.S.def*(F.S.atk||1));t.duF=k;X.fatal=k>4;if(t.due)dueOff(T,'move');dueTake(X);dueJoin(X);return true}
  return false}
// where a body is before the scene has it
const dueJ=H=>H._duj||(H._duj=[...mbones(H),H.bn.hand[1],H.bn.hand[-1]]),DUJ=[...Array(15)].map((_,j)=>6+j*3).concat([51,55]);
function dueSnap(F){F.duS=dueJ(F.H).map(o=>{const a=F.H.AN.get(o);return a?new Q4().setFromEuler(_duE.set(a.x,a.y,a.z)):new Q4()});F.duH=[F.hxC||0,F.hyCur,F.hzC||0,F.vf??F.P.face];F.duT=0}
// out of the scene: the joints rest where they are and go over into what comes next (19)
function dueOff(F,st){const P=F.P;P.due=null;if(st&&(P.state==='atkG'||P.state==='held')){P.state=st;P.st=0;P.step=0}for(const o of dueJ(F.H)){const a=F.H.AN.get(o);if(!a)continue;_duE.setFromQuaternion(_duQ.setFromEuler(_duE.set(a.x,a.y,a.z,'XYZ')),'XYZ');a.x=_duE.x;a.y=_duE.y;a.z=_duE.z;a.vx=a.vy=a.vz=0}F.hxV=F.hyV=F.hzV=0;F.xfK=null;F.vf=P.face;F.vfV=0;if(st){P.vel.set(0,0,0);P.kb=0;P.inv=0}P.queued=false;P.can=false;if(F.ai)F.ai.dqT=time+aiR(.5,1.5)*(F.duP?F.duP.w:1)}
// pose targets: the joints exactly as they were made
function duePose(F,dt){const X=F.P.due,E=F!==X.A,H=F.H,R=E?DUEL.E:DUEL.A,t=clamp(E?X.te:X.ta,0,DUEL.n-1),i=Math.min(DUEL.n-2,t|0),u=t-i,a=i*DUEL.w,b=a+DUEL.w,O=dueJ(H),w=ss(0,E?.16:.12,F.duT),L=j=>R[a+j]+(R[b+j]-R[a+j])*u;F.duT+=dt;
  F.hxC=L(3);F.hyCur=H.HIP+L(4);F.hzC=L(5);if(w<1){const h=F.duH;F.hxC=lerp(h[0],F.hxC,w);F.hyCur=lerp(h[1],F.hyCur,w);F.hzC=lerp(h[2],F.hzC,w)}
  const g=E?H.CAN.c:0;F.duOp=[R[a+54]>.5&&!g,R[a+58]>.5&&!g];
  for(let j=0;j<17;j++){const o=H.AN.get(O[j]),k=DUJ[j];if(!o)continue;_duQ.setFromEuler(_duE.set(R[a+k],R[a+k+1],R[a+k+2],'XYZ')).slerp(_duR.setFromEuler(_duE.set(R[b+k],R[b+k+1],R[b+k+2],'XYZ')),u);if(j>14&&g)_duQ.slerp(_duR.set(0,0,0,1),Math.min(1,g*3));if(w<1)_duQ.copy(_duR.copy(F.duS[j]).slerp(_duQ,w));
    _duE.setFromQuaternion(_duQ,'XYZ');o.x=_duE.x;o.y=_duE.y;o.z=_duE.z;o.vx=o.vy=o.vz=0}}
function duePut(F,X){const P=F.P,E=F!==X.A,t=E?X.te:X.ta,R=E?DUEL.E:DUEL.A,c=E?X.cE:X.cA,k=E?1-ss(X.e0,X.wE,t):1-ss(X.a0,X.wA,t),y=P.pos.y;
  dueW(X,dueAt(R,t,0)+c[0]*k,0,dueAt(R,t,1)+c[1]*k,P.pos);if(!E&&t>592&&t<614){/* his right arm goes by the other's hip as he turns in: a little wider there */const b=.8*ss(592,601,t)*(1-ss(604,614,t)),q=X.T.P.pos,x=P.pos.x-q.x,z=P.pos.z-q.z,l=Math.hypot(x,z)||1;P.pos.x+=x/l*b*X.s;P.pos.z+=z/l*b*X.s}P.pos.y=E?groundAt(P.pos.x,P.pos.z,X.o.y+1):y;const a=X.f0+dueAt(R,t,2);P.face=F.duT<.15?lerpAng(F.duH[3],a,ss(0,.15,F.duT)):a}
const dueBl=(X,q,k)=>X.A.H.bn.el[q].localToWorld(new V3(.25*q,-k,0)),dueBn=(F,a,q,x=0,y=0,z=0)=>(q?F.H.bn[a][q]:F.H.bn[a]).localToWorld(new V3(x,y,z)),dueMix=(a,b,u=.5)=>a.lerp(b,u);
const dueD=(X,x,y,z)=>{const c=Math.cos(X.f0),n=Math.sin(X.f0);return[x*c+z*n,y,z*c-x*n]};
function dueSpk(X,p,x,y,z,n,sp){const d=dueD(X,x,y,z);if(sp)sparks2(p.x,p.y,p.z,d[0],d[1],d[2],n,sp,.6);else{meleeSparks(p.x,p.y,p.z,d[0],d[1],d[2],n,true,null);sparks2(p.x,p.y,p.z,d[0]*.6,d[1]*.6,d[2]*.6,n/7|0,13,.8)}}
function dueSnd(k,b){try{if(k==='clash'){clank(b,0,.22);clank(b*1.51,.02,.12);clank(b*.5,0,.16);sfx.hit()}else if(k==='cut'){bladeSfx(2);clank(b,0,.16);sfx.hit();sfx.slam()}else if(k==='kick'){clank(b,0,.14);sfx.hit();sfx.slam()}else if(k==='wh')sfx.swing();else if(k==='sig'){tone(b,.22,'sine',.16,b*1.02);tone(b*1.5,.3,'sine',.1,b*1.5,.03)}}catch(e){}}
const dueHit=(X,p,x,y,z,n,snd,b,st,sh)=>{dueSpk(X,p,x,y,z,n);fxFlash(p.x,p.y,p.z,n/130,1,.1);dueSnd(snd,b);hitstop=Math.max(hitstop,st);shake=Math.max(shake,sh)};
function dueHurt(X,n,p){hldHurt(X.A,X.T,n*(X.m||1),p.x,p.y,p.z,fwd(X.A))}
const dueWeak=T=>T.P.hp<=Math.max(8,balExec(T));
const dueDz=(X,n)=>{if(!DUE.foe)return;const P=X.T.P;P.dz=(P.dz||0)+n;if(n>=1){P.opT=0;if(dueWeak(X.T))P.dz=Math.max(P.dz,DUE.daze)}};
const dueDust=(X,p,r,n,v)=>{fxDust(p.x,X.o.y+.05,p.z,r,.9);if(n){fxStones(p.x,X.o.y,p.z,n,v,.16);puff(p.x,X.o.y+.3,p.z,n/2|0,8,1.2)}};
// ---- what is seen: the flash before a blow, the bow of light behind the blades, the shots ----
const dueFxG=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.globalCompositeOperation='lighter';let r=g.createRadialGradient(128,128,0,128,128,60);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.25,'rgba(255,255,255,.45)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,256,256);
  for(const[a,l,h]of[[0,126,5],[PI/2,90,4],[PI/4,40,3],[-PI/4,40,3]]){g.save();g.translate(128,128);g.rotate(a);g.beginPath();g.moveTo(-l,0);g.quadraticCurveTo(0,-h*.35,0,-h);g.quadraticCurveTo(0,-h*.35,l,0);g.quadraticCurveTo(0,h*.35,0,h);g.quadraticCurveTo(0,h*.35,-l,0);const q=g.createRadialGradient(0,0,0,0,0,l);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(1,'rgba(255,255,255,.1)');g.fillStyle=q;g.fill();g.restore()}
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),blending:THREE.AdditiveBlending,transparent:true,depthTest:false,depthWrite:false,fog:false,toneMapped:false}));s.renderOrder=99;s.visible=false;scene.add(s);
  const N=22,B=[1,-1].map(q=>{const g=new THREE.BufferGeometry(),ix=[];for(const n of['position','color'])g.setAttribute(n,new THREE.BufferAttribute(new Float32Array(N*6),3));for(let i=0;i<N-1;i++)ix.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2);g.setIndex(ix);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,side:THREE.DoubleSide,fog:false}));m.frustumCulled=false;m.visible=false;scene.add(m);return{q,m,h:[]}});
  const S=[0,1,2].map(()=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(.045,.02,1.3,6),new THREE.MeshBasicMaterial({color:0xffd9a0,toneMapped:false,fog:false}));m.visible=false;scene.add(m);return{m,a:new V3(),b:new V3(),t:9}});
  return{s,t:9,L:.4,z:1,at:null,B,N,S}})();
function dueSig(F,red,at){const u=dueFxG;u.t=0;u.L=red?.44:.36;u.z=(red?9.5:7.5)*F.H.HSC;u.at=at;u.s.material.color.setHex(red?0xff3a22:0xffd27a);dueSnd('sig',red?620:1180)}
// every picture (19, with Gladion's pose)
function dueShow(dt){const u=dueFxG;if(u.t<u.L){u.t+=dt;const k=Math.min(1,u.t/u.L),a=k<.25?k/.25:1-(k-.25)/.75,z=u.z*(k<.25?.35+.65*k/.25:1+.25*(k-.25));u.s.visible=a>0;if(a>0){u.s.position.copy(u.at());u.s.material.opacity=Math.pow(a,.8);u.s.material.rotation=.35-.5*k;u.s.scale.set(z,z,1)}}else u.s.visible=false;
  for(const b of u.S){b.t+=dt/.085;b.m.visible=b.t<1;if(b.t<1)b.m.position.lerpVectors(b.a,b.b,b.t)}
  const F=FIGHTERS[0],X=F&&F.P.due,s=F?F.H.HSC:1;for(const r of u.B){const h=r.h;if(!X||F!==X.A){if(h.length){h.length=0;r.m.visible=false}continue}if(dt<1e-5)continue;
    const a=dueBl(X,r.q,1.75),b=dueBl(X,r.q,2.42),l=h[0],v=l?b.distanceTo(l.b)/dt/s:0;h.unshift({a,b,v:v>140?0:clamp((v-24)/40,0,1)});if(h.length>6)h.pop();const n=h.length;if(n<3){r.m.visible=false;continue}
    const P=r.m.geometry.attributes.position,C=r.m.geometry.attributes.color;let top=0;for(const q of h)top=Math.max(top,q.v);r.m.visible=top>.02;if(top<=.02)continue;
    for(let i=0;i<u.N;i++){const x=i/(u.N-1)*(n-1),k=Math.min(n-2,x|0),w=x-k,e=(h[k].v*(1-w)+h[k+1].v*w)*Math.pow(1-i/(u.N-1),1.3);let j=0;for(const f of['a','b']){const p0=h[Math.max(0,k-1)][f],p1=h[k][f],p2=h[k+1][f],p3=h[Math.min(n-1,k+2)][f],c=z=>.5*(2*p1[z]+(p2[z]-p0[z])*w+(2*p0[z]-5*p1[z]+4*p2[z]-p3[z])*w*w+(3*p1[z]-p0[z]-3*p2[z]+p3[z])*w*w*w);P.setXYZ(i*2+j,c('x'),c('y'),c('z'));j++}
      C.setXYZ(i*2,0,0,0);C.setXYZ(i*2+1,.24*e,.27*e,.32*e)}P.needsUpdate=C.needsUpdate=true}}
// ---- what happens when: frame, what, on the clock of the Force. on: only with Gladion in the piece ----
const DUV=(()=>{const V=[],on=(f,g)=>V.push([f,g,1]),any=(f,g)=>V.push([f,g,0]),wh=f=>on(f,()=>dueSnd('wh')),sig=(f,red,at)=>any(f,X=>dueSig(X.T,red,()=>at(X.T))),J=dueBn;
  wh(46);on(57,X=>{const p=dueMix(dueBl(X,1,2.35),J(X.T,'chest',0,0,.3,.6));dueHit(X,p,.6,.35,.5,120,'cut',330,.05,.35);dueHurt(X,45,p);dueDz(X,.25)});
  wh(84);on(94,X=>{const p=dueMix(dueBl(X,-1,2.35),J(X.T,'chest',0,0,.5,.5));dueHit(X,p,-.5,.5,.6,110,'cut',390,.05,.35);dueHurt(X,30,p)});
  on(107,X=>{const p=dueMix(J(X.A,'ft',1),J(X.T,'sh',-1));dueHit(X,p,-.5,.5,.9,150,'kick',120,.09,.6);dueHurt(X,40,p);dueDz(X,.35);if(dueWeak(X.T))dueDz(X,DUE.daze)});
  sig(174,0,T=>J(T,'hand',1));on(192,X=>{const p=dueMix(dueBl(X,1,1.5),J(X.T,'hand',1));dueHit(X,p,.2,.7,.2,210,'clash',310,.08,.45);fxFlash(p.x,p.y,p.z,4,1,.16)});
  sig(205,0,T=>J(T,'kn',-1,0,-.6));on(219,X=>{const p=dueMix(dueBl(X,1,1.7),J(X.T,'kn',-1,0,-1));dueHit(X,p,.6,.7,.1,200,'clash',360,.08,.45)});
  on(240,X=>{const p=J(X.A,'ft',-1,0,0,.4);dueHit(X,p,0,.4,1,130,'kick',100,.1,.7);dueHurt(X,80,p);dueDz(X,1);dueDust(X,J(X.T,'hips'),4)});
  sig(304,1,T=>J(T,'chest',0,0,.55,.9));any(310,()=>dueSnd('wh'));
  any(332,X=>{const p=dueMix(J(X.T,'hand',1),J(X.T,'hand',-1));dueDust(X,p,7,18,9);dueSpk(X,p,0,1,-.6,80);shake=Math.max(shake,.7);try{sfx.slam();sfx.crash()}catch(e){}});
  on(357,X=>{const p=J(X.A,'ft',-1,0,0,.3);dueHit(X,p,.9,.5,-.6,150,'kick',110,.1,.7);dueHurt(X,85,p);dueDz(X,1)});
  sig(417,0,T=>J(T,'hand',1));[432,442,452].forEach((f,i)=>{const q=i%2?-1:1;any(f-5,X=>{const a=J(X.T,'hand',q,0,-.35,0),b=dueOn(X)?dueBl(X,q,1.7):dueW(X,dueAt(DUEL.A,DUP.shots.a,0),2.6,dueAt(DUEL.A,DUP.shots.a,1)),d=b.clone().sub(a).normalize(),o=dueFxG.S[i];fxMuzzle(a.x+d.x*X.s*.5,a.y+d.y*X.s*.5,a.z+d.z*X.s*.5,d,1.1);o.a.copy(a);o.b.copy(b);o.t=0;o.m.scale.set(X.s,X.s,X.s);o.m.quaternion.setFromUnitVectors(_UP,d);try{sfx.shot?sfx.shot():clank(140,0,.14)}catch(e){}});
    on(f,X=>dueHit(X,dueBl(X,q,1.7),Math.random()-.5,.8,Math.random()-.5,100,'clash',420+i*40,.02,.2))});
  wh(492);on(504,X=>{const p=dueMix(dueBl(X,1,2.2),J(X.T,'hips',0,0,-.1,.2));dueHit(X,p,.1,.5,.9,170,'cut',240,.1,.6);dueHurt(X,105,p);dueDz(X,1)});
  wh(606);on(620,X=>{const p=J(X.A,'ft',1);dueHit(X,p,-.8,.4,0,120,'kick',140,.06,.4);dueHurt(X,55,p);dueDust(X,p,3.4)});
  wh(644);on(655,X=>{const p=J(X.A,'ft',1);dueHit(X,p,.2,.6,.3,190,'kick',80,.1,.7);dueHurt(X,160,p)});on(658,X=>{const p=J(X.T,'hips');dueDust(X,p,8,24,10);shake=Math.max(shake,.9);X.T.P.dz=0;try{sfx.slam();sfx.crash()}catch(e){}});
  wh(774);on(782,X=>{const p=J(X.T,'hips',0,0,.25,.4);dueHit(X,p,.5,.35,1,200,'cut',190,.1,.7)});on(DUEL.ts,X=>dueKill(X));
  on(830,X=>dueLand(X,X.T.H.bn.chest,6,1.3));on(842,X=>dueLand(X,X.T.H.bn.hips,4,.8));on(880,X=>dueRest(X));return V})();
function dueLand(X,b,r,v){const p=b.getWorldPosition(new V3()),y=X.o.y;fxDust(p.x,y+.05,p.z,r,1);fxStones(p.x,y,p.z,r*2,8,.15);puff(p.x,y+.3,p.z,r+3,8,1.2);sparks2(p.x,y+.4,p.z,0,.7,0,14,7,.8);shake=Math.max(shake,.4*v);try{sfx.slam();if(v>1)sfx.crash()}catch(e){}}
// cut in two: he is dead, nothing bursts; both pieces go on along the scene
function dueKill(X){const T=X.T,P=T.P;P.hp=0;P.deathT=0;P.exploded=true;P.burnT=0;T.split=true;X.A.P.combo=X.A.P.comboT>0?X.A.P.combo+1:1;X.A.P.comboT=1.3;shake=Math.max(shake,.5);
  if(CB.on)X.cam=Math.atan2(camera.position.x-P.pos.x,camera.position.z-P.pos.z);if(!G.squadBattle)koEvent(T)}
// both lie: nobody walks through them
function dueRest(X){const T=X.T,y=X.o.y,s=X.s;X.rest=true;T.halves=[[T.H.bn.hips,1.0],[T.H.bn.chest,1.35]].map(([b,r])=>{const p=b.getWorldPosition(new V3());return{grp:new THREE.Object3D(),fp:{x:p.x,z:p.z,ux:Math.sin(X.f0),uz:Math.cos(X.f0),r:r*s,l:.5*s,y}}})}
// ---- the Force begins ----
// each has his own order of attacks, his own pace and his own way of holding the leap back
const dueMan=F=>F.duP||(F.duP=(()=>{const i=Object.keys(ALL).filter(k=>k[0]==='g').indexOf(F.type),O=[['blows','slam','blows','shots'],['slam','blows','shots','slam'],['shots','blows','slam','blows'],['shots','slam','shots','blows'],['slam','shots','slam','blows']][Math.max(0,i)%5];return{O,n:Math.random()*4|0,tp:[1,1.14,1.02,1.08,.9][Math.max(0,i)%5],w:[1,.75,1.1,.9,1.25][Math.max(0,i)%5],hang:[0,.1,.05,.16,.22][Math.max(0,i)%5]}})());
const dueBusy=A=>!!A.P.due||FIGHTERS.some(E=>E.P.due&&E.P.due.A===A&&E.P.hp>0&&E.P.due.k!=='daze');
function dueFoe(F,O,d,see,turn,now){const a=F.ai;if(!DUE.foe||O!==FIGHTERS[0]||!turn||see||!dueAble(O)||!now&&(time<(a.dqT||0)||F.P.state!=='move')||!dueFoeOk(F,O.P.pos.y)||dueBusy(O)||O.P.inv>.05||!now&&O.P.state==='hurt')return false;
  const M=dueMan(F),e=d/O.H.HSC;if(a.dqT===undefined&&!now){a.dqT=time+aiR(.6,1.6);return false}
  for(let i=0;i<4;i++){const k=M.O[(M.n+i)%4],D=DUP[k];if(e<D.d[0]||e>D.d[1])continue;const X=dueNew(k,O,F,D.a,D.e);X.tp=M.tp*(.94+Math.random()*.12);X.hang=k==='slam'?M.hang+Math.random()*.2:0;X.wE=k==='shots'?490:D.g[0].hit-3;if(!dueWay(X,D.a,D.ea)){continue}
    M.n=(M.n+i+1)%4;dueTake(X);X.pq=-9;return true}
  a.dqT=time+.35;return false}
// the buttons, before Gladion does anything else with them (18): the answer to the blow that is coming
function duePress(F){const i=F.inp,W=F.P.duW;if(W){if(time>W[1]||F.P.due||W[0].P.hp<=0)F.P.duW=null;else if(dueAble(F)&&dueFoeOk(W[0],F.P.pos.y)&&W[0].P.inv<=0){F.P.duW=null;dueTry(F);return}}
  if(F!==FIGHTERS[0]||F.P.due||!(i.a||i.j)||G.state!=='fight'&&!CB.mov)return;
  for(const E of FIGHTERS){const X=E.P.due;if(!X||X.A!==F||E===F||X.k==='daze'||X.solo||E.P.hp<=0)continue;const g=X.D.g[X.g];if(!g||!g.hit)continue;if(!i[g.k]||!dueAble(F))return;
    i[g.k]=0;if(X.te>=g.w-9)dueAnswer(X,g);else X.pq=time;return}}
function dueAnswer(X,g){const P=X.A.P;dueLay(X,g.w,P.pos);/* the Force stays where he is: what the scene has moved goes into his way */const l=dueL(X,X.T.P.pos),k=Math.max(.15,1-ss(X.e0,X.wE,X.te));X.cE=[(l[0]-dueAt(DUEL.E,X.te,0))/k,(l[1]-dueAt(DUEL.E,X.te,1))/k];if(1-ss(X.e0,X.wE,X.te)<.15){X.e0=X.te-1e-3;X.wE=g.hit+8;X.cE=[l[0]-dueAt(DUEL.E,X.te,0),l[1]-dueAt(DUEL.E,X.te,1)]}
  X.ta=X.a0=g.w;X.wA=g.w+1;X.cA=[0,0];X.ok=true;X.late=g.hit-X.te<14;dueJoin(X)}
// ---- every step ----
// Gladion
function dueUpd(F,dt){const P=F.P,X=P.due,i=F.inp,t=X.T.P;P.vel.set(0,0,0);P.bladeT=3.2;P.blade=true;P.st=X.ta/60;X.j+=dt;
  // shoved by a wall or by somebody else: the scene goes along
  X.o.x+=P.pos.x-X.pa.x;X.o.z+=P.pos.z-X.pa.z;if(t.due!==X){dueOff(F,'move');return}
  const g=X.D.g[X.g];if(g&&!X.ok&&X.j>.1){if(!F.isPlayer||CB.mov){if(X.te>=g.w+(g.hit?4:2)&&X.au!==X.g){X.au=X.g;if(Math.random()<.8)X.ok=true}}else if(i[g.k]&&X.te>=(g.s??g.w-(g.hit?10:16)))X.ok=true}
  if(X.te>=X.D.ea&&(X.te>=X.D.fa||i.mag>.2||i.a||i.b||i.j||i.t||i.s)){dueOff(F,'move');X.solo=X.won=true;return}
  duePut(F,X);X.pa.copy(P.pos)}
// the Force, and with him the clock of the piece
function dueHeld(F,dt){const P=F.P,X=P.due;P.vel.set(0,0,0);P.vy=0;P.wasAir=false;
  if(P.hp>0){const g=X.D.g[X.g];P.inv=dueOn(X)||!X.solo&&g&&g.hit?Math.max(P.inv,.1):0;const q=X.te,c=X.k==='shots'||X.k==='film'?ss(408,422,q)*(1-ss(464,476,q)):0;P.can=c>0;F.H.CAN.c=c>0?c:appr(F.H.CAN.c,0,dt*8);F.H.BLD.c=appr(F.H.BLD.c,0,dt*6);P.comboT-=dt;P.lag=P.lag>P.hp?Math.max(P.hp,P.lag-dt*(P.comboT>0?60:420)):P.hp}
  dueRun(X,dt);if(P.due!==X)return;duePut(F,X);P.gy=P.pos.y;P.airTop=P.pos.y}
function dueRun(X,dt){const T=X.T,P=T.P,D=X.D,on=dueOn(X),f=dt*60,g=D.g[X.g],t0=X.te;
  if(X.fatal){X.te=Math.min(DUEL.n-1,X.te+f*(on&&X.te>775&&X.te<800?.6:1));X.ta=X.te;dueFx(X,t0,X.te,dt,true);return}
  if(G.state!=='fight'&&!on){dueOff(T,'move');return}
  if(X.k==='daze'){X.dt=(X.dt||0)+dt;const u=(X.dt*.42)%2;X.te=546+34*ss(0,1,u<1?u:2-u);X.ta=X.te;if(Math.random()<dt*9){const p=dueBn(T,Math.random()<.5?'chest':'waist',0,0,.2,.5);sparks2(p.x,p.y,p.z,Math.random()-.5,.6,Math.random()-.5,7,5,.7)}if(X.dt>DUE.T){P.dz=0;dueOff(T,'move')}return}
  let re=1,ra=1;X.slow=Math.max(0,X.slow-dt);
  if(!on&&!X.solo){if(!g||!g.hit)X.solo=true;else{dueFollow(X,g,dt);re=X.te<g.w?X.g?1:X.k==='shots'?.38:X.tp:.66*X.tp;if(X.hang>0&&X.te>317){re=.12;X.hang-=dt}
      if(time-X.pq<.25&&X.te>=g.w-9&&dueAble(X.A)){X.pq=-9;dueAnswer(X,g);return}
      const A=X.A;if((!A.isPlayer||CB.mov)&&X.te>=g.w+6&&X.au!==X.g){X.au=X.g;if(Math.random()<.75&&dueAble(A)){dueAnswer(X,g);return}}
      if(X.te+re*f>=g.hit){X.te=g.hit;X.g++;dueFx(X,t0,X.te,dt,false);dueStrike(X,g);return}}}
  else if(on&&g){
    if(g.hit&&X.ok){/* both are at the blow in the same moment, however late the button came */const la=Math.max(.5,g.hit-X.ta),le=Math.max(0,g.hit-X.te);ra=le<la?Math.min(1.9,1+(la-le)/14):1;re=ra*le/la;if(re>1.3){ra*=1.3/re;re=1.3}if(g.k==='j'&&X.late){ra=Math.min(ra,1.25);re=ra*le/la}
      if(X.ta+ra*f>=g.hit-.01){X.ta=X.te=g.hit;X.g++;X.ok=false;if(g.k==='j'&&X.late)X.slow=.55;dueFx(X,t0,X.te+.01,dt,true);X.te+=.01;X.ta=X.te;return}}
    else if(g.hit){if(X.te>=g.w){ra=X.ta<g.w+2?.2:0;re=.66*X.tp;if(X.te+re*f>=g.hit){X.te=g.hit;X.g++;dueFx(X,t0,X.te,dt,false);dueStrike(X,g);return}}}
    else if(X.ok&&(!g.s||X.te>=g.e-2)){X.g++;X.ok=false;X.slow=0;if(g.s){P.duF=X.g;const q=DUF[X.g];if(!dueWay(X,q[0],q[4])){dueOff(X.A,'move');dueClear(X.A,T,4.4);dueOff(T,'move');return}}}
    else if(X.te>=g.w&&!X.ok){ra=re=g.s?.7:.34;if(X.te>=g.e-.5){if(g.s)P.duF=X.g+1;const A=X.A;dueOff(A,'move');X.solo=true;dueOff(T,'move');if(X.k==='open'){if(DUE.foe&&dueWeak(T))dueDaze(A,T);else dueReel(X)}return}}}
  if(X.slow>0){ra*=.4;re*=.4}
  X.te+=re*f;X.ta=on?X.ta+ra*f:X.te;if(on&&!(g&&g.hit))X.ta=X.te;dueFx(X,t0,X.te,dt,on);if(P.due!==X)return;
  if(!on&&X.te>=(X.won?D.ee:D.so||D.ee)||X.te>=D.ee){if(on)dueOff(X.A,'move');dueClear(X.A,T,X.k==='groggy'||X.k==='film'?4.6:4.4);const op=X.k==='open',c=(P.dz||0)>=DUE.daze&&P.hp>0;
    if(X.k==='groggy'||X.k==='film'){P.duF=5;dueOff(T,'move');P.state='down';P.st=.4;P.fall=1.45;P.react=null;P.faceTo=null;return}
    dueOff(T,'move');if(op)T.ai.dqT=time+aiR(.1,.5);if(c)dueDaze(X.A,T)}}
// he sways, and may be finished
function dueDaze(A,T){if(!dueFoeOk(T,A.P.pos.y))return;const X=dueNew('daze',A,T,546,546),P=T.P;X.f0=P.face-dueAt(DUEL.E,546,2);const q=dueW(X,dueAt(DUEL.E,546,0),0,dueAt(DUEL.E,546,1),_duA);X.o.x+=P.pos.x-q.x;X.o.z+=P.pos.z-q.z;X.cE=[0,0];dueTake(X);P.inv=0;if(SQT.e===T)SQT.e=null}
// before the press the scene goes after Gladion, as far as a robot can
function dueFollow(X,g,dt){const p=dueW(X,dueAt(DUEL.A,g.w,0),0,dueAt(DUEL.A,g.w,1),_duB),x=X.A.P.pos.x-p.x,z=X.A.P.pos.z-p.z,l=Math.hypot(x,z),m=(X.te>g.hit-7?0:9)*X.s*dt,k=l>m?m/l:1;X.o.x+=x*k;X.o.z+=z*k}
// not answered: does it reach him
function dueStrike(X,g){const F=X.A,T=X.T,P=F.P,p=dueW(X,dueAt(DUEL.A,g.w,0),0,dueAt(DUEL.A,g.w,1),_duB),on=dueOn(X),e=Math.hypot(P.pos.x-p.x,P.pos.z-p.z)/X.s;if(!on&&(e>1.5||P.pos.y>X.o.y+1.6*X.s||P.hp<=0))return;
  if(on)dueOff(F,'move');const h=P.mode==='robot'?F.H.bn[g.r==='head'?'head':'chest'].getWorldPosition(new V3()):P.pos.clone().setY(P.pos.y+1),d=dueD(X,0,0,-1),T0=T.P.state;T.P.state='atkH';hitFx('body',()=>damage(T,F,g.dmg,new V3(d[0],0,d[2]),'heavy',h.x,h.y,h.z,g.r));T.P.state=T0;const n=X.D.g[X.g];if(!n||!n.hit)dueClear(F,T,4.4);hitstop=Math.max(hitstop,.06);shake=Math.max(shake,.5)}
// after a piece he steps clear of the other's legs: a distance that opens quickly, not at once
function dueClear(A,T,g){T.P.dsp=[g*A.H.HSC,time+1]}
function dueGap(A,B,d){const q=B.P.dsp;if(A!==FIGHTERS[0]||!q)return 0;if(time>q[1]){B.P.dsp=null;return 0}return Math.min(q[0],d+.2*A.H.HSC*Math.min(1,(q[0]-d)/A.H.HSC+.15))}
// he lets go of him in the middle of the chain: the enemy staggers from the cut he has just had
function dueReel(X){const T=X.T,P=T.P,d=dueD(X,0,0,1);if(P.hp<=0)return;P.state='hurt';P.st=0;P.hurtT=.5;P.react='side';P.reactS=1;P.vel.set(d[0]*9,0,d[2]*9);P.kb=1}
// events and what sprays along the way, between two moments of the clock
function dueFx(X,a,b,dt,on){const d=X.k;for(const e of DUV)if(b>=e[0]&&a<e[0]&&!X.ev.has(e)&&(on||!e[2])){X.ev.add(e);e[1](X);if(X.T.P.due!==X)return}
  for(const[R,k]of[[DUEL.stepA,'A'],[DUEL.stepE,'T']])for(const q of R){const t=q[0]*60;if(a<t&&b>=t&&(k==='T'?t<720:on)){const F=X[k],p=F.P.pos;fxDust(p.x,X.o.y+.05,p.z,q[3]?3:1.9,q[3]?.85:.5);if(q[3])shake=Math.max(shake,.25);sfx.step(!!q[3])}}
  if(!on)return;const r=(x,y,k)=>b>=x&&b<=y&&Math.random()<k*60*dt,R=()=>Math.random()-.5,J=dueBn;
  if(r(57,61,.8))dueSpk(X,dueMix(dueBl(X,1,2.35),J(X.T,'chest',0,0,.3,.6)),.3,.5,.5,6,9);
  if(r(193,199,.8))dueSpk(X,dueMix(dueBl(X,1,1.5),J(X.T,'hand',1)),R(),.8,R(),7,10);
  if(r(242,276,.5))for(const q of[1,-1]){const p=J(X.T,'ft',q);fxDust(p.x,X.o.y+.05,p.z,1.9,.6);sparks2(p.x,X.o.y+.1,p.z,R(),.5,R(),3,7,.6)}
  if(r(488,510,.5)){const p=J(X.A,'ft',-1);fxDust(p.x,X.o.y+.05,p.z,1.7,.55);sparks2(p.x,X.o.y+.1,p.z,R(),.5,R(),4,8,.6)}
  if(r(504,508,.9))dueSpk(X,dueMix(dueBl(X,1,2),J(X.T,'hips',0,0,-.1,.2)),.2,.3,.9,8,11);
  if(r(782,787,.9))dueSpk(X,J(X.T,'hips',0,0,.25,.3),R(),.3,1,8,11)}
// after the body is posed: once he is cut, everything from the waist up goes its own way. Armour plates hang on the root, so they are taken along one by one
function dueAfter(F){const X=F.P.due,H=F.H,w=H.bn.waist;if(F===X.A||!X.fatal)return;if(X.te<DUEL.ts){(X.W0||(X.W0=new THREE.Matrix4())).copy(w.matrixWorld);return}if(!X.W0)X.W0=w.matrixWorld.clone();
  const tr=DUEL.tr,q=Math.min(DUEL.m-1,X.te-DUEL.ts),i=Math.min(DUEL.m-2,q|0),u=q-i,a=i*7,b=a+7,v=j=>tr[a+j]+(tr[b+j]-tr[a+j])*u,d=dueD(X,v(0),v(1),v(2)),s=X.s;
  if(!X.up){const up=o=>{for(let z=o;z;z=z.parent)if(z===w)return true;return false};X.up=H.parts.filter(p=>p.g&&up(p.bone)).map(p=>p.g);for(const k of[1,-1])X.up.push(H.root.userData['arm'+k]);X.up=X.up.filter(o=>o&&!up(o))}
  X.W0.decompose(_duA,_duQ,_duB);_duA.x+=d[0]*s;_duA.y+=d[1]*s;_duA.z+=d[2]*s;_duR.set(v(3),v(4),v(5),v(6)).normalize();_duU.setFromAxisAngle(_UP,X.f0+PI);_duQ.premultiply(_duU.clone().multiply(_duR).multiply(_duU.invert()));
  _duN.compose(_duA,_duQ,_duB);_duM.copy(w.matrixWorld).invert().premultiply(_duN);/* from where it hangs to where it is */
  const k=[];for(const o of X.up){o.updateWorldMatrix(true,false);k.push(o.matrixWorld.clone().premultiply(_duM))}
  _duI.copy(w.parent.matrixWorld).invert();_duN.premultiply(_duI);X.ws=X.ws||w.scale.clone();_duN.decompose(w.position,w.quaternion,w.scale);w.scale.copy(X.ws);w.updateMatrixWorld(true);
  X.up.forEach((o,n)=>{const m=k[n].premultiply(_duI.copy(o.parent.matrixWorld).invert());if(o.matrixAutoUpdate)m.decompose(o.position,o.quaternion,o.scale);else o.matrix.copy(m);o.updateMatrixWorld(true)});
  if(X.te<862&&X.te>DUEL.ts&&Math.random()<.3*(872-X.te)/90)for(const b of[H.bn.hips,w]){const p=b.localToWorld(_duC.set((Math.random()-.5)*.7,b===w?.02:.22,(Math.random()-.5)*.5));sparks2(p.x,p.y,p.z,(Math.random()-.5)*.8,.5,(Math.random()-.5)*.8,2,4,.5)}
  if(X.te>831&&X.te<850&&Math.random()<.4){const p=H.bn.chest.getWorldPosition(_duC);fxDust(p.x,X.o.y+.05,p.z,2.6,.7);sparks2(p.x,X.o.y+.15,p.z,Math.random()-.5,.5,Math.random()-.5,3,8,.7)}}
// the view: it goes a little to the side and lower while the two are at it, and comes back after. 0..1
let dueCam=0;const dueMid=new V3();
// (also while a Force winds up against him: he must be seen, and his flash)
const dueThr=P=>{if(P.due)return P.due;for(const E of FIGHTERS){const X=E.P.due;if(X&&X.A.P===P&&!X.solo&&E.P.hp>0&&X.k!=='daze')return X}return null};
function dueView(dt,P,want){const X=dueThr(P);if(X){if(!X.cs){// the side he is seen from already, unless something stands there
      const a=X.f0+PI,q=Math.sign(angD(a,camYaw))||1,r=k=>rayDist(_duA.copy(P.pos).setY(P.pos.y+4*X.s),_duB.set(Math.sin(a+k*1.2),.07,Math.cos(a+k*1.2)),want*1.2),f=r(q);X.cs=f<want&&r(-q)>f+2?-q:q;balSide=X.cs}
    const t=X.T.P.pos;_duC.set(t.x-P.pos.x,0,t.z-P.pos.z).multiplyScalar(X.T.P.due===X?.2:0);dueMid.lerp(_duC,1-Math.exp(-6*dt))}
  return dueCam=lerp(dueCam,X?1:0,1-Math.exp(-(X?5:2.5)*dt))}
