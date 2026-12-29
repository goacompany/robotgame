// ---------- the tow truck g6: its panels (08b3d, tools/tow-blender) and where each of them sits on the robot ----------
// It shares the mass-production skeleton (motions, guns, hit places); body frame and armour are its own (tools/mech-blender/build_tow_bot.py, t_* / at_*).
const TOW_X=['bar','post','boomA','boomB','winch','lockR','lockL','outrR','outrL','plateR','plateL'];// parts a car does not have; they follow the 25 of GCAR_PN
const TOW_PN=GCAR_PN.concat(TOW_X);
let TOW_U=null;const TOW_G={};
function towGeo(k,mir){const key=k+(mir?'-':'');if(TOW_G[key])return TOW_G[key];const t=TOW_T[k];if(!TOW_U){const z=txU8(TOW_D.d);TOW_U=SH_INFL(z,new Uint8Array(TOW_D.n));TOW_D.d=''}
  const [sc,nv,ni,v,ix]=t,vs=new Uint8Array(nv*12),I=new Uint32Array(ni),cut=r=>TOW_U.subarray(r[0],r[0]+r[1]);SH_MOPT.decodeVertexBuffer(vs,nv,12,cut(v));SH_MOPT.decodeIndexBuffer(new Uint8Array(I.buffer),ni,4,cut(ix));
  const S=new Int16Array(vs.buffer),P=new Float32Array(nv*3),N=new Float32Array(nv*3),U=new Float32Array(nv*2),q=sc/32767,m=mir?-1:1;
  for(let i=0;i<nv;i++){const a=i*6,b=i*12,o=i*3;P[o]=S[a]*q*m;P[o+1]=S[a+1]*q;P[o+2]=S[a+2]*q;const e=vs[b+8];let x=(vs[b+6]*16+(e&15))/2047.5-1,y=(vs[b+7]*16+(e>>4))/2047.5-1;const z=1-Math.abs(x)-Math.abs(y);if(z<0){const t=(1-Math.abs(y))*(x<0?-1:1);y=(1-Math.abs(x))*(y<0?-1:1);x=t}
    const l=Math.hypot(x,y,z)||1;N[o]=x/l*m;N[o+1]=y/l;N[o+2]=z/l;const ax=Math.abs(x),ay=Math.abs(y),az=Math.abs(z),j=i*2;if(ax>=ay&&ax>=az){U[j]=P[o+2]*2;U[j+1]=P[o+1]*2}else if(ay>=az){U[j]=P[o]*2;U[j+1]=P[o+2]*2}else{U[j]=P[o]*2;U[j+1]=P[o+1]*2}}
  if(mir)for(let i=0;i<ni;i+=3){const c=I[i+1];I[i+1]=I[i+2];I[i+2]=c}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('uv',new THREE.BufferAttribute(U,2));g.setIndex(new THREE.BufferAttribute(nv<65536?new Uint16Array(I):I,1));g.computeBoundingSphere();return TOW_G[key]=g}
const towMats=(()=>{let R=null;return VR=>{if(R)return R;const M=gcarMats(VR),ds=THREE.DoubleSide,teal=M.paint.clone();teal.color=new THREE.Color(0x00697a);teal.metalness=.35;teal.roughness=.3;teal.side=ds;
  return R={white:M.paint,teal:metalSkin(teal,'c'),black:M.black,rubber:ccMat({color:0x0b0b0c,metalness:0,roughness:.86,envMapIntensity:.35,side:ds}),chrome:M.chrome,silver:M.alloy,dark:M.gun,frame:M.rec,glass:M.glass,lens:M.lens,led:M.drl,amber:M.amber,red:M.tail,
    yellow:ccMat({color:0xe0a005,metalness:.1,roughness:.38,clearcoat:.6,clearcoatRoughness:.2,side:ds}),inner:M.cab,seat:M.seat,cable:M.gun}}})();
// the pieces of its armour and frame go into the store the mechanics use (08b3)
function towBotGeo(){if(MECH_T.w_th)return;const z=txU8(TOWBOT_D.d),keep=MECH_U;TOWBOT_D.d='';MECH_U=SH_INFL(z,new Uint8Array(TOWBOT_D.n));for(const k in TOWBOT_T){MECH_T[k]=TOWBOT_T[k];mechGeo(k,false);if(!/_(hips|head)$/.test(k))mechGeo(k,true)}MECH_U=keep}
// the parts themselves: the 25 of a car get their own zero points, the rest are added behind them (called where the box-built parts have just been made)
function towMakeParts(root,parts,bn,part){const c=(p,n)=>{const L=n.endsWith('L')&&!TOW_C[n],v=TOW_C[n]||TOW_C[n.slice(0,-1)+'R'];return v&&[L?-v[0]:v[0],v[1],v[2]]};
  TOW_X.forEach(n=>part(new THREE.Group(),[0,0,0],bn.chest,[0,0,0],[0,0,0],[1,1,1],[.4,.6],'XYZ',true));
  TOW_PN.forEach((n,i)=>{const v=c(parts[i],n.startsWith('window')?n.replace('window','door'):n==='wheelFR'?'wF':n==='wheelRR'?'wR':n)||(n==='wheelFL'?[-TOW_C.wF[0],TOW_C.wF[1],TOW_C.wF[2]]:n==='wheelRL'?[-TOW_C.wR[0],TOW_C.wR[1],TOW_C.wR[2]]:null);if(v)parts[i].carM.makeTranslation(...v)})}
function towCar(root,parts,wheels,VR){const MT=towMats(VR),wg=new Set(wheels.map(w=>w.w.g)),only=root.userData.carOnly||(root.userData.carOnly=[]);
  for(const p of parts){if(wg.has(p.g))continue;const inr=p.g.userData.inr;for(const c of[...p.g.children])if(c!==inr)p.g.remove(c);if(inr)for(const c of[...inr.children])inr.remove(c)}
  const inside=p=>{let h=p.g.userData.gcIn;if(!h){h=p.g.userData.gcIn=new THREE.Group();p.g.add(h);only.push(h)}return h};
  for(const k in TOW_T){const [n,mt]=k.split('|');if(n[0]==='w'&&n.length===2)continue;const two=n.endsWith('R')&&n!=='floorR';
    for(const s of two?[1,-1]:[1]){const f=s>0?n:n.slice(0,-1)+'L',mir=n==='mirR'||n==='windowR',i=TOW_PN.indexOf(n==='mirR'?(s>0?'doorR':'doorL'):f),p=parts[i];if(!p)continue;
      const car=mir||/^(floor|window)/.test(n),o=TOW_C[n],e=p.carM.elements,m=mk(towGeo(k,s<0),MT[mt],car?inside(p):p.g,(mir?o[0]*s-e[12]:0),(mir?o[1]-e[13]:0),(mir?o[2]-e[14]:0));m.userData.hard=1;if(m.material.transparent){m.castShadow=false;m.renderOrder=2;m.userData.keep=1}}}
  for(const W of wheels){const sp=W.w.sp,st=W.w.st;for(const c of[...sp.children])sp.remove(c);for(const c of[...st.children])if(c!==sp)st.remove(c);const p=parts.find(p=>p.g===W.w.g),e=p.carM.elements,s=e[12]<0?-1:1;
    const add=(q,h,x)=>{for(const k in TOW_T)if(k.startsWith(q+'|'))mk(towGeo(k,s<0),MT[k.split('|')[1]],h,x,0,0).userData.hard=1};add(W.front?'wF':'wR',sp,0);
    if(!W.front){const g=new THREE.Group();sp.add(g);only.push(g);add('wI',g,s*(TOW_C.wI[0]-TOW_C.wR[0]))}}}/* the inner one of the twin wheels belongs to the truck only */
// where the panels sit on the robot: bone, place, turn (degrees, X then Y then Z), size, order of the turn. Left = mirrored. In units of the frame; the panels keep their own size (the frame is rs times larger)
const TOW_L={nose:['chest',[0,.455,.235],[0,0,0],[.94,1,.86]],hoodR:['chest',[.56,.80,.02],[0,0,0],[.62,1,.46]],cabin:['chest',[0,.37,-.52],[0,0,0],[.70,.98,.42]],rearWin:['chest',[0,.34,-.50],[40,0,0],[.5,.5,.2]],
  fenderR:['th',[.44,-.42,0],[-90,0,0],[.8,1,1]],quarterR:['kn',[.37,-.60,-.12],[90,0,0],[.8,1,1]],plateR:['el',[.33,-.42,0],[90,0,0],[.8,1,1]],trunkR:['kn',[0,-.62,.34],[0,0,90],[1,.92,.7]],
  wheelFR:['chest',[1.0,.5,-.72],[0,40,0]],wheelRR:['kn',[.06,-.62,-.62],[90,90,0],null,'YXZ'],
  bar:['chest',[0,.98,-.52],[0,0,0]],post:['chest',[0,.46,-.76],[0,0,0]],boomA:['chest',[0,.40,-.95],[-75,0,0]],boomB:['chest',[0,1.0,-.95],[-75,0,0]],winch:['chest',[0,-.18,-.92],[0,0,0],[.8,.8,.8]],
  lockR:['chest',[.44,.10,-.86],[90,0,0]],outrR:['chest',[.22,.1,-1.05],[0,0,0]],
  floorF:['chest',[0,.5,0],[0,0,0],[.3,.3,.2]],floorM:['hips',[0,0,0],[0,0,0],[.3,.2,.1]],floorRR:['kn',[0,-.6,-.02],[90,0,0],[.3,.4,.3]],tailR:['hips',[.16,.02,-.04],[0,0,0],[.3,.3,.3]]};
function towLayout(root,parts,bn){const D=PI/180,set=(n,s)=>{const L=TOW_L[n],p=parts[TOW_PN.indexOf(s>0?n:n.slice(0,-1)+'L')],b=bn[L[0]];p.bone=b.isObject3D?b:b[s];p.pR.set(L[1][0]*s,L[1][1],L[1][2]);p.qR.setFromEuler(new THREE.Euler(L[2][0]*D,L[2][1]*D*s,L[2][2]*D*s,L[4]||'XYZ'));p.sR.set(...(L[3]||[1,1,1]));
    p.w0=.35;p.w1=.65;p.bump=new V3(s*.2,.25,-.3);for(const k of['park','parkM','pk','host','hM','follow','ride','parkOff'])delete p[k];return p};
  for(const n in TOW_L)for(const s of n.endsWith('R')?[1,-1]:[1])set(n,s);
  // doors: upright behind the shoulders on a hinge at the upper corner of the back
  for(const s of[1,-1]){const f=s>0?'R':'L',dp=parts[TOW_PN.indexOf('door'+f)],wp=parts[TOW_PN.indexOf('window'+f)];dp.bone=wp.bone=bn.chest;const YW=1.4,e=new V3(Math.sin(YW)*s,0,-Math.cos(YW)),S=new V3(1,.9,.85);
    const Q=new Q4().setFromAxisAngle(new V3(0,0,-1),s*.2).multiply(new Q4().setFromAxisAngle(e,-s*.04)).multiply(new Q4().setFromEuler(new THREE.Euler(0,-s*YW,0))).multiply(new Q4().setFromEuler(new THREE.Euler(PI/2,0,0)));
    const H=new V3(s*.80,1.03,-.57),cor=new V3(0,.40,.72).multiply(S).multiplyScalar(1/GRUNT.g6.rs).applyQuaternion(Q);dp.pR.copy(H).sub(cor);dp.qR.copy(Q);dp.sR.copy(S);wp.pR.copy(dp.pR);wp.qR.copy(Q);wp.sR.copy(S);wp.ride=dp;for(const p of[dp,wp]){p.w0=.4;p.w1=.6;for(const k of['park','parkM','pk','host','parkOff'])delete p[k]}}}
