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
  else if(e.pointerId===drag.id){camYaw-=(e.clientX-drag.x)*.0065*SET.sens*.016;camPitch=clamp(camPitch+(e.clientY-drag.y)*.0045*SET.sens*.016,(OW2.on&&!OW2W.on)||M1S.on?-1.45:-.05,(OW2.on&&!OW2W.on)||M1S.on?1.45:1.05);drag.x=e.clientX;drag.y=e.clientY;dragT=1.6;$('hint').style.opacity=0}});
const up=e=>{if(e.pointerId===joy.id){joy.id=null;joy.x=joy.y=0;joyEl.style.display='none';document.body.classList.remove('joying')}if(e.pointerId===drag.id)drag.id=null};
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
document.querySelectorAll('#pad .b').forEach(b=>{const k=b.dataset.k;
  b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();initAudio();PR[k]=1;if(k==='a')HOLD.a=true;if(k==='b')HOLD.b=true;b.classList.add('on');try{b.setPointerCapture(e.pointerId)}catch(_){}});
  const off=()=>{if(k==='a')HOLD.a=false;if(k==='b')HOLD.b=false;b.classList.remove('on')};b.addEventListener('pointerup',off);b.addEventListener('pointercancel',off)});
// car mode touch controls: pedals on the left (gas / brake-reverse, booster above), steering arrows on the right
const CAR={gas:0,brake:0,l:0,r:0,boost:0};
document.querySelectorAll('.cb').forEach(b=>{const k=b.dataset.c;
  b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();initAudio();
    if(k==='boost'){CAR.boost=CAR.boost?0:1;b.classList.toggle('lock',!!CAR.boost);return}/* booster is a toggle: tap on, tap off */
    CAR[k]=1;b.classList.add('on');try{b.setPointerCapture(e.pointerId)}catch(_){}});
  const off=()=>{if(k==='boost')return;CAR[k]=0;b.classList.remove('on')};b.addEventListener('pointerup',off);b.addEventListener('pointercancel',off);b.addEventListener('lostpointercapture',off)});
function readPlayer(F){const i=F.inp;if((OW2.on&&!OW2W.on)||(M1S.on&&F===FIGHTERS[0])){i.x=i.z=i.mag=0;i.a=i.b=i.j=i.t=i.s=0;i.ah=i.bh=i.boost=false;i.gas=i.steer=0;return}let jx=joy.x,jy=joy.y;if(KB.l)jx-=1;if(KB.r)jx+=1;if(KB.u)jy-=1;if(KB.d)jy+=1;const m=Math.hypot(jx,jy);if(m>1){jx/=m;jy/=m}
  const fx=-Math.sin(camYawV),fz=-Math.cos(camYawV),rx=-fz,rz=fx;i.x=rx*jx-fx*jy;i.z=rz*jx-fz*jy;i.mag=Math.min(1,m);
  i.a=PR.a;i.b=PR.b;i.j=PR.j;i.t=PR.t;i.s=PR.s;i.ah=HOLD.a||!!KB.a;i.bh=HOLD.b||!!KB.b;i.boost=HOLD.a||!!KB.a||!!KB.boost||(joy.id!==null&&-joy.y>.93&&F.P.mode==='car');
  i.carCtl=true;i.gas=(KB.u||CAR.gas?1:0)-(KB.d||CAR.brake?1:0)+(joy.id!==null?-joy.y:0);i.gas=clamp(i.gas,-1,1);i.steer=clamp((KB.r||CAR.r?1:0)-(KB.l||CAR.l?1:0)+(joy.id!==null?joy.x:0),-1,1)}
