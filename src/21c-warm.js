for(const k in ALL)yieldInit(ALL[k].H);// the layouts are final: moving panels (19a)
// ---------- there is no loading screen (V422): the menu stands from the first picture on, and behind it everything is made ready ----------
// The work is cut into jobs: 'fight' (all shaders of the robots and effects, the arena), 'free2' and 'free' (the two big maps), 'join'. Each is made, its
// shaders compiled and everything in it drawn once where nobody sees it, so a mode begins at once. fight and free2 run side by side: while the driver
// compiles for the one, the other is computed. A mode chosen too early begins with the entrance (VS in the page's head), which plays till all is there.
// Shaders are handed to the driver all at once and picked up when it has finished them (KHR_parallel_shader_compile; without it one at a time).
// No wait here is without an end: what does not answer is left out after a while
renderer.debug.checkShaderErrors=false;
const WGL=renderer.getContext(),PCX=WGL.getExtension('KHR_parallel_shader_compile'),nextFrame=()=>new Promise(r=>{let d=0;const f=()=>{if(!d){d=1;r()}};requestAnimationFrame(f);setTimeout(f,120)});
const BOOT={up:false,fr:0,hold:0,want:null,need:null,done:{},drawn:{},busy:0,run:{},base:null};/* hold 1: the loop rests, 2: it runs without drawing; busy: jobs at work */
// the menu hides the 3D view completely (except beside the robot list), so nothing is drawn behind it
function bootView(){return started||BOOT.done.fight&&$('start').classList.contains('prev')}
const bootMs=()=>BOOT.want?30:bootView()?6:20;
// one breath of a job. It rests while somebody plays, and steps back for what has been asked for; drawing a map also waits till the robot list is closed
async function bootTurn(k,draw){if(!draw)await(bootView()?nextFrame():ldBreath());
  const rest=()=>started&&!BOOT.want&&k!=='fx'||(k==='rest'||k==='fx')&&BOOT.want&&!BOOT.need.includes(k)||BOOT.need&&!BOOT.need.includes(k)&&BOOT.need.some(j=>!BOOT.drawn[j])||draw&&k!=='fight'&&!BOOT.want&&$('start').classList.contains('prev');/* a job at rest does not count as busy: the governor (22) looks after the frame rate then */
  if(rest()){BOOT.busy--;try{while(rest())await new Promise(r=>setTimeout(r,120))}finally{BOOT.busy++}}}
// done inside the next frame, just before its picture (22): what a job draws is covered by the menu or drawn over at once
const BOOTQ=[];function bootFrame(){const f=BOOTQ.shift();if(f)f()}
const inFrame=f=>new Promise((ok,no)=>{let d=0;const g=()=>{if(d)return;d=1;try{ok(f())}catch(e){no(e)}};BOOTQ.push(g);setTimeout(()=>{if(!d){const i=BOOTQ.indexOf(g);if(i>=0)BOOTQ.splice(i,1);g()}},400)});
// compile the materials of the scene (or of a list of objects) in the state the caller has just set up. three asks each new program for its uniform list at once,
// which waits for the link: here that question gets an empty answer, and shEnd fills the list in later. The compile and link calls
// themselves are kept back and handed over a few programs at a time. Should something be drawn with a program that is still under way,
// three asks it for its list again (getUniforms), and that one is finished on the spot
let CSPK=null;function cutSpeck(two){const R=renderer,on=R.localClippingEnabled,rt=R.getRenderTarget(),ac=R.autoClear,sh=R.shadowMap.enabled;if(!CSPK){const p=new THREE.Plane(new V3(0,1,0),0),m=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({clippingPlanes:[p,p]}));m.frustumCulled=false;const s=new THREE.Scene();s.add(m);CSPK=[s,new THREE.Camera(),new THREE.WebGLRenderTarget(1,1)]}
  CSPK[0].visible=two;R.localClippingEnabled=true;R.shadowMap.enabled=false;R.setRenderTarget(CSPK[2]);R.render(CSPK[0],CSPK[1]);R.setRenderTarget(rt);R.localClippingEnabled=on;R.shadowMap.enabled=sh;R.autoClear=ac}
let SHKEEP=false;const PEND=new Set(),SENT=new WeakSet(),SQ=new Map();/* programs whose lists are still empty; those the driver has; the calls kept back, by program */
function shSend(g){const e=SQ.get(g);if(e){SQ.delete(g);for(const f of e)f();SENT.add(g)}}
function shEnd(p){if(!PEND.has(p))return;PEND.delete(p);p.getUniforms=p._gu;if(!p.program)return;shSend(p.program);const U=p.getUniforms(),C=U.constructor,f=new C(WGL,p.program);U.seq=f.seq;U.map=f.map;
  // the materials that were set up with the empty list get the true one
  for(const m of p._ms){const Q=renderer.properties.get(m);if(Q.currentProgram===p)Q.uniformsList=C.seqWithValue(U.seq,Q.uniforms)}p._ms=null}
function shStart(list){const R=renderer,each=list?f=>{for(const o of list)f(o)}:f=>scene.traverse(f);
  // robots cut in two are drawn with cutting planes, and three counts those of the last thing it has drawn: such materials come second, after a speck with two planes
  const cut=o=>!!(o.material&&o.material.clippingPlanes&&o.material.clippingPlanes.length),part=c=>{const s=Object.create(scene);s.traverse=f=>each(o=>{if(cut(o)===c)f(o)});return s};let any=false;each(o=>{any=any||cut(o)});if(any)cutSpeck(true);cutSpeck(false);
  const P0=new Set(R.info.programs),g0=WGL.getProgramParameter,Q=[],K=['compileShader','linkProgram','deleteShader'];let q=[];
  WGL.getProgramParameter=(p,a)=>a===WGL.ACTIVE_UNIFORMS?0:g0.call(WGL,p,a);
  for(const k of K){const f=WGL[k];WGL[k]=function(o){if(k==='compileShader'&&q.linked){Q.push(q);q=[]}if(k==='linkProgram')q.linked=o;q.push(()=>f.call(WGL,o))}}
  SHKEEP=true;/* a program still under way that comes up again here keeps its empty list; the new material is noted below */
  try{R.compile(part(false),camera);if(any){SHKEEP=false;cutSpeck(true);SHKEEP=true;R.compile(part(true),camera)}}finally{SHKEEP=false;delete WGL.getProgramParameter;for(const k of K)delete WGL[k];if(q.length)Q.push(q)}
  for(const e of Q)if(e.linked)SQ.set(e.linked,e);else for(const f of e)f();
  for(const p of R.info.programs){if(!p.kept){p.kept=1;p.usedTimes+=1e6}if(!P0.has(p)){PEND.add(p);p._ms=new Set();p._gu=p.getUniforms;p.getUniforms=()=>{if(SHKEEP)return p._gu();shEnd(p);return p.getUniforms()}}}
  // also the programs another job is still waiting for: this one may use them too
  if(PEND.size)each(o=>{if(o.material)for(const m of[].concat(o.material)){const p=R.properties.get(m).currentProgram;if(p&&p._ms)p._ms.add(m)}});
  return[...PEND]}
async function shReady(N,k){const done=p=>SENT.has(p.program)&&(!PCX||WGL.getProgramParameter(p.program,PCX.COMPLETION_STATUS_KHR)),q=N.slice(),Q=N.slice();let last=performance.now();
  while(q.length){if(WGL.isContextLost())break;const play=started&&!BOOT.want;
    for(let n=PCX?(BOOT.want?16:play?2:bootView()?3:8):1;n>0&&Q.length;){const g=Q.shift().program;if(!SQ.has(g))continue;shSend(g);n--;last=performance.now();if(k==='fight'&&!Q.length)BOOT.sent=true;if(!Q.length||!n)WGL.flush()/* off to the driver, not only with the next picture */}
    // oldest first: the first one that is not ready ends the round. A driver that says nothing for eight seconds is asked straight out
    const t=performance.now(),late=t-last>8000;for(;q.length&&performance.now()-t<(BOOT.want?20:play?1:5);){const p=q[0];if(PEND.has(p)){if(!late&&!done(p))break;shEnd(p);last=performance.now()}q.shift();if(!PCX)break}
    if(q.length){if(PCX)await nextFrame();/* else there is nothing to wait for */await bootTurn(k)}}}
// the first draw of a mesh uploads its buffers and textures and builds the driver's pipeline: done here a few meshes at a time, in every direction, not
// only in view, so neither the first frame nor the first look round stalls. on / off: the state it is drawn in, set and taken back within one frame.
// The graphics unit works later than the page: never more than two portions lie before it (fences), and a portion it is long at makes the next ones smaller
const WARMED={};
async function drawWarm(k,on,off,only,all){const R=o=>o.isMesh||o.isLine||o.isPoints||o.isSprite,W=WARMED[k]||(WARMED[k]=new WeakSet()),FS=[];let L=null,i=0,n=8,cap=8;
  while(!L||i<L.length){await bootTurn(k,true);if(k==='fx'&&started&&!BOOT.want)break;while(FS.length>1){const [f,t]=FS[0],g=performance.now()-t;if(WGL.clientWaitSync(f,0,0)===WGL.TIMEOUT_EXPIRED&&g<8000){await nextFrame();continue}WGL.deleteSync(f);FS.shift();cap=clamp(g<60?cap*2:g>150?cap>>1:cap,4,4096)}
    const i0=i;await inFrame(()=>{const t0=performance.now(),ms=bootMs();RB.hold++;try{if(on)on();
      // all of what is on show, also what is hidden in it just now: buildings further down the road, swords still sheathed, idle effects, empty instance lists
      if(!L){L=[];const add=o=>{if(R(o)&&!W.has(o)){W.add(o);L.push(o)}};if(only)only.forEach(o=>o.traverse(add));else{for(const c of scene.children)if(c.visible||R(c))c.traverse(add);if(all)for(const f in ALL)ALL[f].H.root.traverse(add)}if(!L.length)return}
      const V=[];scene.traverseVisible(o=>{if(R(o)&&o.parent!==RB.G)V.push(o)});/* the robots' groups are switched by rbTick alone */for(const o of V)o.visible=false;
      try{do{const t=performance.now(),A=L.slice(i,i+n),U=[];i+=n;
        for(const o of A){U.push([o,o.visible,o.frustumCulled,o.count]);o.frustumCulled=false;if(o.isInstancedMesh&&!o.count)o.count=1;for(let q=o;q&&q!==scene;q=q.parent)if(!q.visible){if(q!==o)U.push([q,false,q.frustumCulled,q.count]);q.visible=true}}
        try{renderFrame()}finally{for(let j=U.length-1;j>=0;j--){const [o,v,f,c]=U[j];o.visible=v;o.frustumCulled=f;if(o.isInstancedMesh)o.count=c}}
        const d=performance.now()-t;n=clamp(d<4?n*2:d>12?n>>1:n,2,Math.min(120,cap))}while(i<L.length&&i-i0<cap&&performance.now()-t0<ms)}finally{for(const o of V)o.visible=true}}finally{if(off)off();RB.hold--}});if(WGL.fenceSync){FS.push([WGL.fenceSync(WGL.SYNC_GPU_COMMANDS_COMPLETE,0),performance.now()]);WGL.flush()}}
  for(const [f] of FS)WGL.deleteSync(f)}
// a map's own lights and sky for a moment, without touching the page or the size of the picture (WARMING)
const BMAP={free:[SHOW,v=>shSet(v)],free2:[OW2,v=>ow2Set(v)]};let _bmV=true,_bmS=false;
function bootMap(k,on){const F=FIGHTERS[0];if(on){_bmS=STU.on;studioSet(false);/* the robot list's own backdrop is put aside meanwhile */_bmV=F?F.H.root.visible:true;WARMING=true;BMAP[k][1](true);if(k==='free2')BLOOM.on=false}else{BMAP[k][1](false);WARMING=false;if(F)F.H.root.visible=_bmV;studioSet(_bmS)}}
// the robot list opens with the picture of the robot (VSL in the page's head); the 3D view, which looks the same, takes over with its fourth frame (loop, 22):
// till then it is out of sight, as the hidden draws leave their traces in it and the camera is still finding its place
const boot3d=on=>{BOOT.fr=0;document.body.classList.toggle('r3d',on)};
async function bootJob(k){
  if(k==='fight'){if(BOOT.want)rbAskAll(FIGHTERS);await shReady(shStart(),k);let v;const A=ARENA_G,city=BOOT.want==='free2',me=()=>BOOT.want?FIGHTERS:Object.values(ALL),A1=()=>{v=A.visible;A.visible=!city},A0=()=>{A.visible=v};
    // who is wanted now comes first; the others follow when there is time (job 'rest'), as does the arena if the fight is in the city
    await drawWarm(k,A1,A0,[...me().map(F=>F.H.root),...(city?[]:[A])]);BOOT.done.fight=true;for(const F of me()){TFCX.boot(F.type);await bootTurn(k);dmgInit(F);await bootTurn(k)}return}
  // what only a blow, a cut or a death brings up. It may come while the fight's opening plays: in portions of a few ms then, and the first draws happen
  // before the picture itself
  if(k==='fx'){const tmp=new THREE.Group(),go=async g=>{for(;;await(started?nextFrame():bootTurn(k)))for(const t=performance.now(),e=started&&!BOOT.want?2.5:bootMs();performance.now()-t<e;)if(g.next().done)return};
    await go(fxVariants(tmp));const O=[],n0=scene.children.length;fwWarm(()=>shStart(scene.children.slice(n0)));
    await go((function*(){const L=tmp.children;for(let i=0;i<L.length;i+=4){shStart(L.slice(i,i+4));yield}})());await shReady([...PEND],k);
    // one mesh for every program and way of drawing is enough of them
    const seen=new Set();for(const o of tmp.children){const m=o.material,p=renderer.properties.get(m).currentProgram,q=[p?p.id:m.uuid,m.side,m.transparent,m.blending,m.depthWrite,m.depthTest,m.polygonOffset,m.alphaTest>0].join();if(!seen.has(q)){seen.add(q);O.push(o)}o.visible=false}
    if(!started||BOOT.want){for(const o of O)o.visible=true;await drawWarm(k,()=>scene.add(tmp),()=>scene.remove(tmp),O);if(!started||BOOT.want)return}
    // a small picture of two of them at a time just before the real one, which wipes it away
    for(const o of O)o.visible=false;for(let i=0;i<O.length;i+=2)await inFrame(()=>{const V=[];RB.hold++;try{scene.traverseVisible(o=>{if((o.isMesh||o.isLine||o.isPoints||o.isSprite)&&o.parent!==RB.G)V.push(o)});for(const o of V)o.visible=false;scene.add(tmp);for(const o of O.slice(i,i+2))o.visible=true;renderer.render(scene,camera)}
      finally{for(const o of O.slice(i,i+2))o.visible=false;scene.remove(tmp);for(const o of V)o.visible=true;renderer.shadowMap.needsUpdate=true;RB.hold--}});return}
  if(k==='rest'){for(const f in ALL){const F=ALL[f];TFCX.boot(f);await bootTurn(k);dmgInit(F);await bootTurn(k)}let v;const A=ARENA_G;await drawWarm('fight',()=>{v=A.visible;A.visible=true},()=>{A.visible=v},Object.values(ALL).map(F=>F.H.root));return}
  // the points the robots' groups share (20d): what is left is done when a robot first appears
  if(k==='join'){if(!RBW.bad&&!(navigator.deviceMemory<4))for(const B of RB.F.values()){await rbAsk(B);await bootTurn(k)}for(const g=RBW.bad?rbPrep():shedPrep();;await bootTurn(k))for(const t=performance.now(),e=bootMs();performance.now()-t<e;)if(g.next().done)return}
  // the driver compiles while the map is still being worked out: what is there already is handed over from time to time (what changes later is found below)
  const MS=new Set(),early=()=>{const g=BMAP[k][0].grp,L=[];if(!g||!PCX)return;g.traverse(o=>{const m=o.material;if(!m||Array.isArray(m)||MS.has(m)||o.isInstancedMesh&&!o.instanceColor)return;MS.add(m);L.push(o)});if(L.length)shStart(L);if(BOOT.sent)for(let n=8;n>0&&SQ.size;n--)shSend(SQ.keys().next().value);WGL.flush()};
  while(!genRun(BMAP[k][0],bootMs())){if(k==='free2')early();await bootTurn(k)}if(k==='free2'){await bootTurn(k);ow2WalkInit();/* what stands where */await bootTurn(k);cbBuild()}/* the battle's own pieces (21d) */
  await bootTurn(k);let c;bootMap(k,true);try{c=shStart()}finally{bootMap(k,false)}
  await shReady(c,k);await drawWarm(k,()=>bootMap(k,true),()=>bootMap(k,false),null,!BOOT.want)}
function bootRun(k){return BOOT.run[k]||(BOOT.run[k]=(async()=>{await BOOT.base;BOOT.busy++;try{await bootJob(k)}catch(e){console.warn('warm',k,e)}BOOT.done[k]=BOOT.drawn[k]=true;BOOT.busy--})())}
// a mode was chosen (its fighters are picked already): at once if all it needs is there, else the entrance plays meanwhile. The mode then starts unseen for
// two frames, what it has put up itself is drawn once, and the picture opens
async function bootNeed(k,place){if(BOOT.want)return false;BOOT.want=k;BOOT.need=[...new Set(['fight',k,...(PCX&&k!=='free'?[]:['fx'])])];const ok=BOOT.need.every(j=>BOOT.drawn[j]);
  if(ok&&!VS.t)VS.cut();else VS.show(pick,place?null:FIGHTERS.slice(1).map(F=>F.type),place);BOOT.hold=1;rbAskAll(FIGHTERS);
  await Promise.all(BOOT.need.map(bootRun));while(!VS.el('ld').classList.contains('cut')&&performance.now()-VS.t<1500)await nextFrame();/* once begun it is seen to its end */
  for(const F of FIGHTERS)TFCX.boot(F.type);/* (nothing left to do, as a rule) */
  boot3d(true);BOOT.hold=2;(async()=>{try{for(let i=0;i<3;i++)await nextFrame();BOOT.hold=1;for(const t=performance.now();!rbRush(24)&&performance.now()-t<5000;)await ldBreath();await drawWarm(k)}catch(e){console.warn('warm',e)}BOOT.hold=0;GT.skip=performance.now()+2500;GT.acc=GT.n=0;BOOT.want=BOOT.need=null;await nextFrame();await nextFrame();VS.hide();bootRun('fx')})();return true}
async function bootBase(){const safe=f=>{try{return f()}catch(e){console.warn('boot',e)}};safe(fxWarmup);await ldStep();if(FX.ready)await Promise.race([FX.ready,new Promise(r=>setTimeout(r,5000))]);
  for(const k in ALL){await ldStep();safe(()=>scorchPrep(ALL[k].H))}/* the wear shaders are part of the robots' materials from the first frame */
  await ldStep();safe(rbInit)}
// the game's own code is there: what was pressed before it is pressed again for it, in order
function menuReady(){VS.on=false;for(const [e,v] of VS.q.splice(0))try{if(v!==undefined){e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}else e.click()}catch(x){console.warn('menu',x)}}
async function bootWarm(){BOOT.base=bootBase();menuReady();await BOOT.base;loop();BOOT.up=true;dispatchEvent(new Event('resize'));
  const f=bootRun('fight');if(navigator.deviceMemory&&navigator.deviceMemory<4){await f;await bootRun('fx');await bootRun('rest');await bootRun('join');return}
  for(let i=0;i<3;i++)await ldBreath();const m=bootRun('free2');await f;await m;await bootRun('fx');await bootRun('rest');await bootRun('join');await bootRun('free')}
