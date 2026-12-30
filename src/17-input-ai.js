// ---------- input ----------
const KB={},PR={a:0,b:0,j:0,t:0,s:0},HOLD={a:false,b:false};
const KMAP={KeyW:'u',ArrowUp:'u',KeyS:'d',ArrowDown:'d',KeyA:'l',ArrowLeft:'l',KeyD:'r',ArrowRight:'r',ShiftLeft:'boost',ShiftRight:'boost',KeyJ:'a',KeyK:'b'};
const KPRESS={KeyJ:'a',KeyK:'b',Space:'j',KeyE:'t',KeyL:'s'};
addEventListener('keydown',e=>{initAudio();if(KMAP[e.code])KB[KMAP[e.code]]=true;if(KPRESS[e.code]&&!e.repeat)PR[KPRESS[e.code]]=1;if(e.code==='Space')e.preventDefault()});
addEventListener('keyup',e=>{if(KMAP[e.code])KB[KMAP[e.code]]=false});
const joyEl=$('joy'),knob=$('knob');const joy={id:null,ox:0,oy:0,x:0,y:0};let drag={id:null,x:0,y:0};
let camYaw=0,camPitch=.3,dragT=0;
const knobAt=(x,y)=>{knob.style.setProperty('--kx',x+'px');knob.style.setProperty('--ky',y+'px')};
const cv=renderer.domElement;
cv.addEventListener('pointerdown',e=>{initAudio();
  if(e.pointerType!=='mouse'&&e.clientX<innerWidth*.45&&joy.id===null&&!document.body.classList.contains('car')){joy.id=e.pointerId;joy.ox=e.clientX;joy.oy=e.clientY;joy.x=joy.y=0;joyEl.style.display='block';joyEl.style.left=e.clientX+'px';joyEl.style.top=e.clientY+'px';knobAt(0,0);document.body.classList.add('joying')}
  else if(drag.id===null){drag.id=e.pointerId;drag.x=e.clientX;drag.y=e.clientY}
  try{cv.setPointerCapture(e.pointerId)}catch(_){}});
cv.addEventListener('pointermove',e=>{
  if(e.pointerId===joy.id){let dx=e.clientX-joy.ox,dy=e.clientY-joy.oy;{const d=Math.hypot(dx,dy),R=55;if(d>R){dx*=R/d;dy*=R/d}joy.x=dx/R;joy.y=dy/R;knobAt(dx,dy)}}
  else if(e.pointerId===drag.id){camYaw-=(e.clientX-drag.x)*.0065*SET.sens*.016;camPitch=clamp(camPitch+(e.clientY-drag.y)*.0045*SET.sens*.016,OW2.on&&!OW2W.on?-1.45:-.05,OW2.on&&!OW2W.on?1.45:1.05);drag.x=e.clientX;drag.y=e.clientY;dragT=1.6;$('hint').style.opacity=0}});
const up=e=>{if(e.pointerId===joy.id){joy.id=null;joy.x=joy.y=0;joyEl.style.display='none';document.body.classList.remove('joying')}if(e.pointerId===drag.id)drag.id=null};
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
document.querySelectorAll('#pad .b[data-k]').forEach(b=>{const k=b.dataset.k;
  b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();initAudio();PR[k]=1;if(k==='a'){HOLD.a=true;BST=!BST;bstT=time}if(k==='b')HOLD.b=true;b.classList.add('on');try{b.setPointerCapture(e.pointerId)}catch(_){}});
  const off=()=>{if(k==='a')HOLD.a=false;if(k==='b')HOLD.b=false;b.classList.remove('on')};b.addEventListener('pointerup',off);b.addEventListener('pointercancel',off)});
// at the wheel (V446), like a racing game: the left thumb has the two halves of the wheel, the right thumb the brake and gas pedals and the nitro above them.
// A thumb may slide from one half of the wheel to the other, from pedal to pedal, and up from the gas onto the nitro (the gas stays down).
const STEER=new Map(),PEDAL=new Map();let BST=false,bstT=0;/* the nitro burns on after a tap, so that the thumb can go back to the gas; a second tap, the brake or lifting off the gas puts it out */
{const rc=id=>$(id).getBoundingClientRect(),lit=()=>{const v=[...STEER.values()],w=[...PEDAL.values()];$('bL').classList.toggle('on',v.includes(-1));$('bR').classList.toggle('on',v.includes(1));$('bG').classList.toggle('on',w.includes(1)||w.includes(2));$('bK').classList.toggle('on',w.includes(-1))};
  const side=e=>STEER.set(e.pointerId,e.clientX<(rc('bL').right+rc('bR').left)/2?-1:1);
  const foot=e=>{const g=rc('bG'),k=rc('bK'),was=PEDAL.get(e.pointerId);if(e.clientY<g.top-6&&was>0){if(was===1&&e.clientY<rc('bA').bottom){PEDAL.set(e.pointerId,2);BST=true;bstT=time}return}PEDAL.set(e.pointerId,e.clientX<(k.right+g.left)/2?-1:1)};
  for(const[ids,M,at]of[[['bL','bR'],STEER,side],[['bG','bK'],PEDAL,foot]])for(const id of ids){const b=$(id),off=e=>{if(M.delete(e.pointerId))lit()};
    b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();initAudio();try{b.setPointerCapture(e.pointerId)}catch(_){}at(e);lit()});
    b.addEventListener('pointermove',e=>{if(M.has(e.pointerId)){at(e);lit()}});for(const n of['pointerup','pointercancel','lostpointercapture'])b.addEventListener(n,off)}}
function carGas(car){let g=0;for(const v of PEDAL.values())g=v<0||g<0?-1:1;if(KB.d)g=-1;else if(KB.u&&!g)g=1;/* the brake wins */
  if(g>0||HOLD.a)bstT=time;if(!car||g<0||time-bstT>.7)BST=false;const c=$('bA').classList;if(c.contains('lit')!==(car&&BST))c.toggle('lit',car&&BST);return BST?1:g}
function readPlayer(F){const i=F.inp;if(OW2.on&&!OW2W.on){i.x=i.z=i.mag=0;i.a=i.b=i.j=i.t=i.s=0;i.ah=i.bh=i.boost=false;i.gas=i.steer=0;return}let jx=joy.x,jy=joy.y;if(KB.l)jx-=1;if(KB.r)jx+=1;if(KB.u)jy-=1;if(KB.d)jy+=1;const m=Math.hypot(jx,jy);if(m>1){jx/=m;jy/=m}
  const fx=-Math.sin(camYawV),fz=-Math.cos(camYawV),rx=-fz,rz=fx;i.x=rx*jx-fx*jy;i.z=rz*jx-fz*jy;i.mag=Math.min(1,m);
  const car=F.P.mode==='car',sg=carGas(car);let ss=0;for(const v of STEER.values())ss+=v;
  i.a=PR.a;i.b=PR.b;i.j=PR.j;i.t=PR.t;i.s=PR.s;i.ah=HOLD.a||!!KB.a;i.bh=HOLD.b||!!KB.b;i.boost=(car?BST:HOLD.a)||!!KB.a||!!KB.boost;
  i.carCtl=true;i.gas=car?sg:clamp((KB.u?1:0)-(KB.d?1:0)-(joy.id!==null?joy.y:0),-1,1);i.steer=clamp((KB.r?1:0)-(KB.l?1:0)+ss,-1,1)}
