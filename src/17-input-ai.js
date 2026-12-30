// ---------- input ----------
const KB={},PR={a:0,b:0,j:0,t:0,s:0},HOLD={a:false,b:false};
const KMAP={KeyW:'u',ArrowUp:'u',KeyS:'d',ArrowDown:'d',KeyA:'l',ArrowLeft:'l',KeyD:'r',ArrowRight:'r',ShiftLeft:'boost',ShiftRight:'boost',KeyJ:'a',KeyK:'b'};
const KPRESS={KeyJ:'a',KeyK:'b',Space:'j',KeyE:'t',KeyL:'s'};
addEventListener('keydown',e=>{initAudio();if(KMAP[e.code])KB[KMAP[e.code]]=true;if(KPRESS[e.code]&&!e.repeat)PR[KPRESS[e.code]]=1;if(e.code==='Space')e.preventDefault()});
addEventListener('keyup',e=>{if(KMAP[e.code])KB[KMAP[e.code]]=false});
const joyEl=$('joy'),knob=$('knob');const joy={id:null,ox:0,oy:0,x:0,y:0};let drag={id:null,x:0,y:0};
let camYaw=0,camPitch=.3,dragT=0;
const cv=renderer.domElement;
cv.addEventListener('pointerdown',e=>{initAudio();
  if(e.pointerType!=='mouse'&&e.clientX<innerWidth*.45&&joy.id===null){joy.id=e.pointerId;joy.ox=e.clientX;joy.oy=e.clientY;joy.x=joy.y=0;joyEl.style.display='block';joyEl.style.left=e.clientX+'px';joyEl.style.top=e.clientY+'px';knob.style.transform='';document.body.classList.add('joying')}
  else if(drag.id===null){drag.id=e.pointerId;drag.x=e.clientX;drag.y=e.clientY}
  try{cv.setPointerCapture(e.pointerId)}catch(_){}});
cv.addEventListener('pointermove',e=>{
  if(e.pointerId===joy.id){let dx=e.clientX-joy.ox,dy=e.clientY-joy.oy;const d=Math.hypot(dx,dy),R=55;if(d>R){dx*=R/d;dy*=R/d}joy.x=dx/R;joy.y=dy/R;knob.style.transform=`translate(${dx}px,${dy}px)`}
  else if(e.pointerId===drag.id){camYaw-=(e.clientX-drag.x)*.0065*SET.sens*.016;camPitch=clamp(camPitch+(e.clientY-drag.y)*.0045*SET.sens*.016,OW2.on&&!OW2W.on?-1.45:-.05,OW2.on&&!OW2W.on?1.45:1.05);drag.x=e.clientX;drag.y=e.clientY;dragT=1.6;$('hint').style.opacity=0}});
const up=e=>{if(e.pointerId===joy.id){joy.id=null;joy.x=joy.y=0;joyEl.style.display='none';document.body.classList.remove('joying')}if(e.pointerId===drag.id)drag.id=null};
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
document.querySelectorAll('#pad .b').forEach(b=>{const k=b.dataset.k;
  b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();initAudio();PR[k]=1;if(k==='a')HOLD.a=true;if(k==='b')HOLD.b=true;b.classList.add('on');try{b.setPointerCapture(e.pointerId)}catch(_){}});
  const off=()=>{if(k==='a')HOLD.a=false;if(k==='b')HOLD.b=false;b.classList.remove('on')};b.addEventListener('pointerup',off);b.addEventListener('pointercancel',off)});
// a car under the thumb (V444): it drives to where the stick is pushed on the screen, like the robot walks; the big button is the booster, the small one brakes and reverses.
// On the keyboard it stays gas, brake and left / right.
let carBack=null;// the way he was turned round to: held in the world while the stick stays down, so that he drives on there when the view has come round
function carStick(i){const on=joy.id!==null,m=Math.hypot(joy.x,joy.y);i.dirCtl=on||HOLD.a||HOLD.b;i.brake=HOLD.b||!!KB.b;i.steer2=on?joy.x:0;i.fw=1;i.want=null;
  if(!on||m<.18){carBack=null;if(HOLD.a)i.mag=1;else if(m<.18)i.mag=0;return}
  let a=Math.atan2(joy.x,-joy.y);const A=Math.abs(a),D=.15;/* a thumb a little off straight still means straight on */i.fw=Math.cos(a);a=Math.sign(a)*Math.max(0,A-D)*PI/(PI-D);
  let w=camYawV+PI-a;if(A>2.3||carBack!==null&&A>1.95){if(carBack===null)carBack=w;w=carBack;i.fw=1}else carBack=null;
  i.want=w;i.mag=HOLD.a?1:clamp((m-.1)*1.5,0,1)}
function readPlayer(F){const i=F.inp;if(OW2.on&&!OW2W.on){i.x=i.z=i.mag=0;i.a=i.b=i.j=i.t=i.s=0;i.ah=i.bh=i.boost=false;i.gas=i.steer=0;i.dirCtl=false;return}let jx=joy.x,jy=joy.y;if(KB.l)jx-=1;if(KB.r)jx+=1;if(KB.u)jy-=1;if(KB.d)jy+=1;const m=Math.hypot(jx,jy);if(m>1){jx/=m;jy/=m}
  const fx=-Math.sin(camYawV),fz=-Math.cos(camYawV),rx=-fz,rz=fx;i.x=rx*jx-fx*jy;i.z=rz*jx-fz*jy;i.mag=Math.min(1,m);
  i.a=PR.a;i.b=PR.b;i.j=PR.j;i.t=PR.t;i.s=PR.s;i.ah=HOLD.a||!!KB.a;i.bh=HOLD.b||!!KB.b;i.boost=HOLD.a||!!KB.a||!!KB.boost;
  if(F.P.mode==='car')carStick(i);else{i.dirCtl=i.brake=false;carBack=null}
  i.carCtl=!i.dirCtl;i.gas=(KB.u?1:0)-(KB.d?1:0);i.steer=(KB.r?1:0)-(KB.l?1:0)}
