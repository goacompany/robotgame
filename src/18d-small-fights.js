// ---------- fights of one against one to three (V375) ----------
// The figures of a robot (STATS) never follow the number of enemies (V434). hpx, how much an enemy's limbs and panels stand (what is counted in
// absolute blows goes by it), is one fixed number. An enemy caught in a chain of blows sometimes shakes it off and strikes back (balHit, P.psT:
// until then nothing staggers him and blows do half). With two or three, one or two stand at the hero's sides until it is their turn (squadTurn, a.fl).
const BAL={n:3,cnt:[0,[.5,4.5],[.35,6],[.3,7]],comb:[0,5,3.8,3]};
function balSet(A,E){BAL.n=clamp(E.length,1,3);for(const k in ALL)ALL[k].bal=null;for(const F of E)F.bal={hpx:2}}
// n of the robots against A: at most one who shoots, at most one other hero; alone never a shooter, who would only run away
// (whoever was picked in the menu comes first, FOEP; the rules hold for those drawn at random)
let FOEP=[];
function balPick(A,n){const W=FOEP.filter(k=>ALL[k]&&ALL[k]!==A).slice(0,n),L=Object.keys(ALL).filter(k=>ALL[k]!==A&&!W.includes(k));for(let i=L.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[L[i],L[j]]=[L[j],L[i]]}
  const o=W;let s=(n>1?1:0)-W.filter(k=>STATS[k].fight==='ranged').length,h=1-W.filter(k=>k==='speed'||k==='mixer').length;for(const k of L){if(o.length>=n)break;if(STATS[k].fight==='ranged'){if(s-->0)o.push(k)}else if(k==='speed'||k==='mixer'){if(h-->0)o.push(k)}else o.push(k)}return o}
// a set piece (hold, transform attack, falling pylon) keeps its weight against a strong enemy
const balBig=T=>Math.sqrt(T.S.hpx||1);
// how weak he has to be for the sword to finish him in one stroke, and to lose his next limb
const balExec=T=>G.squadBattle&&T.isPlayer?0:T.S.hp*.5/Math.max(1,T.S.hpx||1),balLimb=T=>{const n=(T.P.armLost||0)+(T.P.legLost||0),q=T.P.hp/T.S.hp;return T.isPlayer?!G.squadBattle||!n&&q<.35:!T.S.hpx||q<.6-.3*n};// the player's robot loses one at most, late
function balHit(A,T,kind){const P=T.P;P.stN=0;if(isBig(P)||!G.squadBattle||!A.isPlayer||T.isPlayer||P.held||P.due||P.psT>time||!(kind==='light'||kind==='heavy'||kind==='down')||P.mode!=='robot'||P.K<.95||P.conc>0||P.emb||P.rid||P.armLost>1||P.hp<=0||dueSolo(A.P)&&!P.armLost&&!P.legLost/* he guards instead (18c3) */)return;
  P.cnN=time-(P.cnT||-9)<4.5?(P.cnN||0)+1:1;P.cnT=time;const[c,g]=BAL.cnt[BAL.n];if(kind==='down'||P.cnN<(ACT[A.P.mv]||dueSolo(A.P)?T.H.MIX?2:4:2)/* three heavy blows are one chain, that one he has to take (V459) */||time-(P.cnL||-99)<g||T.ai.ranged||Math.random()>c*(T.H.MIX?ACT[A.P.mv]?.8:.45:1))return;
  P.kb=0;if(P.state==='hurt'){P.state='move';P.st=0}balUp(T,T.H.MIX?1:1.7)}
function balUp(T,t){const P=T.P;P.cnL=time;P.cnN=0;P.psT=time+t;SQT.e=T;aiUp(T);if(T.ai){T.ai.kN=9;bigT=Math.min(bigT,time)}/* his answer is a great one */
  const s=T.H.HSC,g0=(P.gy||0)+.05;fxDust(P.pos.x,g0,P.pos.z,3.2,.7);sparks2(P.pos.x,P.pos.y+3*s,P.pos.z,0,.7,0,16,9,.8);try{clank(150,0,.2);clank(230,.05,.14)}catch(e){}}
// trodden on twice he throws the foot off and gets up: nobody is kept on the ground to the end
function balStomp(A,T){const P=T.P;if(P.hp<=0||!G.squadBattle||!A.isPlayer||P.armLost>1&&P.legLost>1||(P.stN=(P.stN||0)+1)<2)return;
  P.stN=0;P.state='getup';P.st=0;P.inv=1.1;balUp(T,2.6)}
// ---- the view: close to the enemy the camera goes to one side, so that he is not hidden behind the hero, and looks between the two ----
let balSide=1;const balM=new V3(),_blM=new V3();
function balCam(ty,q){const e=angD(ty,camYaw);if(Math.abs(e)>.1)balSide=Math.sign(e);return balSide*.68*clamp(1.6-q/8,0,1)}
function balMid(dt,P,O,d,s){const on=O.hp>0&&d<14*s&&P.mode==='robot'&&!G.snapCam;_blM.set(0,0,0);if(on)_blM.set(O.pos.x-P.pos.x,0,O.pos.z-P.pos.z).multiplyScalar(.3*clamp(2-d/(7*s),0,1));if(G.snapCam)balM.copy(_blM);else balM.lerp(_blM,1-Math.exp(-3*dt));camT.add(balM)}
// ---- strength bars: the target's large, everyone's small below it ----
let balEl=null;
function balHud(E,T){const n=E.length;if(!balEl){balEl=document.createElement('div');balEl.id='foes';$('hp1').appendChild(balEl)}
  if(balEl.childElementCount!==(n>1?n:0)){balEl.innerHTML=n>1?E.map(()=>'<i><b></b></i>').join(''):''}
  if(n>1)E.forEach((F,i)=>{const c=balEl.children[i],w=Math.round(Math.max(0,F.P.hp)/F.S.hp*100);if(c._w!==w){c._w=w;c.firstChild.style.width=w+'%'}const k=F.P.hp<=0?'out':F===T?'on':'';if(c.className!==k)c.className=k})}
