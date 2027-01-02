// ---------- the great blow of a Force, (V475, felt in the body and in the picture V476) ----------
// Every Force has the same five (tools/motion-blender/big.py) and takes the one that fits where the other one stands (bigPick): beside or behind him the back of the
// fist, close and in the middle of a stroke the one from the ground up or the kick, before him the two fists from above, on the move the wide swing. It is seen coming: he coils and
// holds (w). Once under way light and heavy blows do not stop him, what floors him does. It lands: whoever it meets is swept off his feet or driven far back over the road (bigLand), the player too, out of his own stroke. It misses: he hangs
// over it until r. The other one is followed up to tk before the blow, not further.
const BIG={see:1.1,go:.16,slow:.42,tk:.13,gap:2.6,wait:[0,1,1],far:6.2,side:.8,free:.3,reel:.62,row:3};
const isBig=P=>P.state==='atkH'&&!!HMV[P.mv]&&!!HMV[P.mv].big;
{const M=(n,o)=>{const c=MCLIP.base[n],A=c.act;HMV[n]={w:.025,d:c.dur,a:A.a,b:A.b,s:1,lunge:0,kind:'heavy',react:'body',pow:20,dmg:210,big:1,hold:1,...o}};
 M('kR',{reach:2.5,hy:3.0,r:2.0,arm:1,react:'side',ans:'push'});M('kS',{reach:3.25,hy:2.6,r:2.2,arm:1,dmg:240,ans:'push'});M('kU',{reach:2.2,hy:3.0,r:1.9,arm:1,ans:'push'});
 M('kB',{reach:3.1,hy:3.2,r:2.1,arm:1,react:'side',ans:'push'});M('kK',{reach:2.5,hy:2.9,r:1.9,ans:'push',dmg:190});
 Object.assign(ACT,{kR:{gap:4.9,max:3.8},kS:{gap:5.6,max:3.4},kU:{gap:4.4,max:3.6},kB:{gap:5.4,max:3.2},kK:{gap:4.5,max:3.2}})}
let bigT=0;// when the next one may come, of all of them together
const bigAble=F=>/^g/.test(F.type)&&F.isAI&&!F.isPlayer&&F.P.mode==='robot'&&F.P.K>.95&&F.P.state==='move'&&!F.P.wasAir&&!F.P.legLost&&!(F.P.armLost>1)&&!(F.P.conc>0)&&!(F.P.climbW>0)&&!!F.H.bn.ft[1]&&!!mclip(F,'kR');
function bigPick(F,O,d,ux,uz,see){const P=F.P,Q=O.P,s=F.H.HSC,q=d/s,a=Math.abs(angD(P.face,Math.atan2(ux,uz)));if(P.armLost)return q<5.4&&a<.6?'kK':null;
  if(a>BIG.side)return q<5.6?'kB':null;if(q>BIG.far)return null;
  const atk=/^atk/.test(Q.state),run=Math.hypot(Q.vel.x,Q.vel.z)>O.S.walk*.8,L=atk?['kU','kK','kS']:run?['kR','kK']:['kS','kR','kU'],l=L.filter(n=>n!==F.ai.kL);return l[Math.random()<.6?0:l.length-1]}
function bigStart(F,n){const P=F.P,a=F.ai,O=opp(F);a.kL=n;a.kN=0;a.kW=BIG.wait[Math.random()*3|0];bigT=time+BIG.see+HMV[n].d+BIG.gap*(.8+Math.random()*.6);P.state='atkH';P.chain=[n];P.step=0;P.mv=n;P.st=0;P.hitDone=P.queued=P.hvHit=false;P.grab=P.rm=null;P.hvQ=P.pwK=0;P.pwH=P.can=false;
  if(n==='kB')P.kbQ=angD(P.face,Math.atan2(O.P.pos.x-P.pos.x,O.P.pos.z-P.pos.z))>=0?1:-1;atkSide(F);SQT.e=F;
  // heard as well: the drives wind up, the soles grind
  try{tone(70,BIG.see,'sawtooth',.11,190);tone(140,BIG.see,'triangle',.07,420);bnoise(.3,.3,500,1)}catch(e){}fxDust(P.pos.x,(P.gy||P.pos.y)+.05,P.pos.z,2.2,.6)}
// asked by his mind (17a) when he is about to strike (now), and while he is free (from afar, or when the other one has slipped past him)
function bigTry(F,O,d,ux,uz,see,now,dt){const a=F.ai,Q=O.P;if(time<bigT||!bigAble(F)||Q.mode!=='robot'||Q.hp<=0||/^(down|getup|held)$/.test(Q.state)||Q.state==='atkW'||Math.abs(Q.pos.y-F.P.pos.y)>1.5)return false;
  const due=(a.kN||0)>=(a.kW??1);if(now&&!due){a.kN=(a.kN||0)+1;return false}const n=bigPick(F,O,d,ux,uz,see);if(!n)return false;
  if(!now&&n!=='kB'||!now&&Math.random()>dt*10)return false;bigStart(F,n);return true}
// caught in a row of blows: after the third (row) he does not wait for its end, he strikes back with one of these out of the hit, whatever still comes
function bigOut(F,O,d,ux,uz){const P=F.P,s=F.H.HSC;if(P.state!=='hurt'||!(P.anN>=BIG.row)||P.st<.14||time<bigT||F.isPlayer||!/^g/.test(F.type)||!ansWhole(F)||P.conc>0||P.emb||P.rid||P.thr||P.kb&&P.skd||d>6*s||SQT.e&&SQT.e!==F&&isBig(SQT.e.P)||O.P.mode!=='robot'||O.P.state==='atkW')return false;
  P.state='move';P.can=false;P.act=P.whS=null;P.kb=P.skd=0;const n=Math.abs(angD(P.face,Math.atan2(ux,uz)))>BIG.side?'kB':['kU','kK','kS'].filter(k=>k!==F.ai.kL)[Math.random()*2|0];if(!mclip(F,n)||P.armLost&&n!=='kK')return false;P.anN=0;bigStart(F,n);return true}
// The fight is quick, so the great blow takes its own time (V477): whatever the kind, he draws back for BIG.see seconds; then, with the fist on its way, the whole scene slows down
// until it has landed, and once more while the one it has hit flies. The others keep still meanwhile (17a) and the view turns to him (20).
const bigNow=T=>{for(const F of FIGHTERS)if(F!==T&&isBig(F.P)&&F.P.act&&F.P.act.T===T&&F.P.hp>0&&F.P.st<HMV[F.P.mv].b+.1&&F.H.root.visible)return F;return null};
function bigTell(F,M){const P=F.P,g=M.a-BIG.go;if(F.isPlayer)return 1;if(P.st<g)return Math.min(1,g/BIG.see);if(!P.bgG||P.bgG!==P.act){P.bgG=P.act;if(P.act?.T?.isPlayer)cbSlow(BIG.go/BIG.slow,BIG.slow)}return 1}
// how he turns while it lasts, and until when he goes after the other one (15e)
const bigTurn=(M,u,mv)=>u>M.a-BIG.tk?0:mv==='kB'?u<.40?0:13:7;
// It has landed (15). The one from above, the one from the ground up and the kick take him off his feet, the two round ones drive him back over the road on his soles (19a2).
const BGL={fly:{kS:[24,5],kU:[19,14],kK:[30,10]},v:27,t:.78,stop:.2};
function bigLand(F,T,M){const P=T.P,f=fwd(F),s=F.H.HSC,n=F.P.mv,L=BGL.fly[n],gy=(P.gy||P.pos.y)+.05;
  if(P.hp>0&&P.mode==='robot'&&P.state==='hurt'){P.act=P.whS=null;
    if(L){P.kb=P.skd=0;P.state='down';P.st=0;P.react='push';P.faceTo=Math.atan2(-f.x,-f.z);P.spinV=0;P.vel.set(f.x*L[0],0,f.z*L[0]);P.vy=L[1]}
    else{P.st=0;P.react=null;P.kb=P.skd=1;P.hurtT=BGL.t;P.vel.set(f.x*BGL.v,0,f.z*BGL.v)}P.bgS=time}
  hitstop=Math.max(hitstop,BGL.stop);shake=Math.max(shake,1.15);const x=P.pos.x-f.x*.7*s,y=P.pos.y+M.hy*s,z=P.pos.z-f.z*.7*s;
  sparks2(x,y,z,f.x,.3,f.z,30,15,1);try{chips(T,x,y,z,f,6)}catch(e){}fxDust(P.pos.x,gy,P.pos.z,5.5,1);fxDust(P.pos.x+f.x*2*s,gy,P.pos.z+f.z*2*s,4,.8);fxStones(P.pos.x,P.gy||P.pos.y,P.pos.z,8,8,.12);
  try{tone(54,.85,'sine',.5,24);noise(.55,.95,380);clank(112,0,.3);clank(171,.03,.2);bnoise(.5,.3,1500,1,.05);sfx.slam();sfx.crash()}catch(e){}
  if(T.isPlayer){cbSlow(.42,.45);BGC.t=0;BGC.x=f.x;BGC.z=f.z;BGC.y=n==='kS'?-1:n==='kU'?1:-.25;BGC.s=n==='kB'||n==='kR'?-(F.P.ms||1):Math.random()<.5?-1:1;
    try{$('hp0').animate([{translate:'0 0'},{translate:'-9px 5px'},{translate:'7px -4px'},{translate:'-4px 2px'},{translate:'0 0'}],{duration:380})}catch(e){}if(SET.shake)try{navigator.vibrate&&navigator.vibrate([90,30,50])}catch(e){}}}
// The picture takes the blow as well: the view is knocked the way he is knocked and swings out, its edges go dark for a moment. While the blow is being wound up for the player
// the edges close in a little and the view trembles, more and more until it comes. Nothing of it is a zoom. (20, after the view has been set)
const BGC={t:9,x:0,y:0,z:0,s:1,o:0,out:1.25,roll:.075,edge:.6,hit:1,end:.65};
function bigCam(dt){BGC.t+=dt;let o=0;const u=BGC.t,h=FIGHTERS[0];if(!started||G.state!=='fight'){BGC.t=9}
  else{for(const F of FIGHTERS){if(F===h||!isBig(F.P)||F.P.act?.T!==h||F.P.hitDone||!F.H.root.visible)continue;const M=HMV[F.P.mv];if(F.P.st>M.a)continue;const k=ss(.05,M.a*.8,F.P.st);o=Math.max(o,k*BGC.edge);if(SET.shake){camera.position.x+=(Math.random()-.5)*.13*k;camera.position.y+=(Math.random()-.5)*.13*k}}
    if(u<1){o=Math.max(o,BGC.hit*(1-ss(.1,BGC.end+.1,u)));if(SET.shake){const e=Math.min(1,u/.035)*Math.exp(-5.2*u)*Math.cos(Math.max(0,u-.035)*17),q=BGC.out*e;camera.position.x+=BGC.x*q;camera.position.z+=BGC.z*q;camera.position.y=Math.max(.6,camera.position.y+BGC.y*.8*q);camera.rotateZ(BGC.s*BGC.roll*e);camera.rotateX(-BGC.y*.05*e)}}}
  o=Math.round(o*40)/40;if(o!==BGC.o){BGC.o=o;$('bgv').style.opacity=o}}
