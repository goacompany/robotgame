// ---------- panels that make room for the joints ----------
// Robot mode: when a knee, hip, shoulder or the trunk bends, the car panels, wheels and drum mounts beside that joint slide on their rails or swing on
// their hinge, so nothing passes through anything else (tables: YIELD, measured with triangle tests in tools/overlap). Offsets are in the space of the
// bone a part rides on. Joint limits keep the bodies of neighbouring limbs apart.
const _yE=new THREE.Euler(),_yM=new THREE.Matrix4(),_yN=new THREE.Matrix4(),_yT=new THREE.Matrix4(),_yV=new V3(),_yQ=new Q4(),_yS=new V3();
const yTab=(t,x)=>{const n=t.length-1;if(x<=t[0][0])return t[0][1];if(x>=t[n][0])return t[n][1];let i=0;while(x>t[i+1][0])i++;const a=t[i],b=t[i+1];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])};
// called once per robot, when its layout is final (21b)
function yieldInit(H){const Y=YIELD[H.MIX?'mixer':H.type==='speed'?'speed':H.type[0]==='g'?'g':''],o=H._yl={Y,L:[],sh:[]};if(!Y)return o;const ARM=H.type==='speed'?{17:[1,-.465,.292],7:[-1,-.465,.292]}:H.MIX?{}:{7:[1,-.4,.32],17:[-1,-.4,.32]};// shoulder wheel -> its arm: side, z of the clamp, length
  const ent=(e,s)=>{const b=H.bn[e[0]],d=e.length===6;return{o:b.isObject3D?b:b[s],s,ax:e[2],m:e[2]&&!b.isObject3D?s:1,t:e[3],d:d?null:e[4],h:d?e[4]:null,ra:d?e[5]:0}};
  for(const i in Y.st)for(const [k,s,sc,ps] of Y.st[i]){const p=H.parts[i];if(!p||(k&&k!==H.type))continue;// a fixed move of the robot place, along the bone's axes
    _yM.compose(p.pR,p.qR,p.sR).premultiply(_yN.makeScale(sc[0],sc[1],sc[2])).premultiply(_yN.makeTranslation(ps[0]*s,ps[1],ps[2])).decompose(p.pR,p.qR,p.sR)}
  for(const i in Y.p){const p=H.parts[i];if(ARM[i]&&p&&H.root.userData['arm'+ARM[i][0]])p.att=[{o:H.root.userData['arm'+ARM[i][0]],z0:ARM[i][1],l:ARM[i][2]}];if(p)o.L.push({p,E:Y.p[i].map(e=>ent(e,e[1])),on:0})}
  for(const e of Y.sh)for(const s of[1,-1])o.sh.push({b:H.bn.sh[s],s,e:ent(e,s)});
  return o}
const yAng=(e,C)=>{let a=C.get(e.o);if(!a){_yE.setFromQuaternion(e.o.quaternion,'XYZ');C.set(e.o,a=[_yE.x,_yE.y,_yE.z])}return yTab(e.t,a[e.ax]*e.m)};
const _yC=new Map();
// the shoulders slide out on their shafts while an arm goes up sideways or across the chest (before the world matrices are updated)
function yieldShoulders(H,w){const o=H._yl;if(!o)return;_yC.clear();if(w>0)for(const q of o.sh){const v=yAng(q.e,_yC)*w,d=q.e.d;q.b.position.x+=q.s*d[0]*v;q.b.position.y+=d[1]*v;q.b.position.z+=d[2]*v}
  if(w>0&&H.type==='speed'&&H.CAN.c>0)for(const s of[1,-1])H.bn.sh[s].position.x+=s*GUN.shx*w*ss(.2,.7,H.CAN.c)}/* arms up in his gun mode: a little more room beside the doors */
// Slabshot bends at the waist (V403). In the moves that use it (H._wide) the two lamp plates before his hips sink, fold forward and go under the cab on their brackets
const BENDL={h:[0,-.02,.46],r:[[.17,0],[.22,.8],[.45,1],[.6,1.1]],y:[[.08,0],[.17,-.08],[.20,-.10],[.23,-.075],[.29,-.055],[.45,-.05],[.54,-.036]],z:[[.3,0],[.45,.05],[.6,.1],[.78,.12]]};
const yBend=H=>{let b=0;for(const n of['waist','chest']){_yE.setFromQuaternion(H.bn[n].quaternion,'XYZ');b+=_yE.x}return b};
function lampBrackets(H){const M=mixMats(),L=H._lbr=[];for(const s of[1,-1]){const m=new THREE.Mesh(new THREE.BoxGeometry(.3,.09,.34),M.frame||M.dark||mGun);m.position.set(s*.3,BENDL.h[1],.3);m.castShadow=true;m.visible=false;H.bn.hips.add(m);L.push(m)}}
function yieldParts(H,w,invR){const o=H._yl;if(!o)return;_yC.clear();let B=0,g=1;
  if(H.MIX){if(!H._lbr)lampBrackets(H);if(H._wide){B=yBend(H)*w;if(B<.08&&!H._wideP)H._wide=H._wOn=false;else{if(!H._wOn){let t=0;for(const n of[1,-1]){_yE.setFromQuaternion(H.bn.th[n].quaternion,'XYZ');t=Math.min(t,_yE.x)}H._wOn=t>-.92}/* not before a raised knee has come down */if(H._wOn)g=1-ss(.1,.17,B);else B=0}}for(const m of H._lbr){m.visible=B>.17;m.position.z=.3+yTab(BENDL.z,B)}}
  for(const q of o.L){const p=q.p;let x=0,y=0,z=0,h=null,r=0;
    if(w>0)for(const e of q.E){const v=yAng(e,_yC)*w;if(e.h){h=e;r+=v}else{x+=e.d[0]*v*e.s;y+=e.d[1]*v;z+=e.d[2]*v}}
    if(H._wide&&H._wOn&&(p===H.parts[1]||p===H.parts[2])){x*=g;_yE.setFromQuaternion(H.bn.chest.quaternion,'XYZ');const tw=p===H.parts[1]?_yE.y:-_yE.y;y=y*g+yTab(BENDL.y,B)-.06*g*(1-g)+ss(.17,.27,B)*(.022*ss(.1,.28,tw)-.042*ss(.1,.28,-tw));/* the cab turns down onto the lamp on one side */z=z*g+yTab(BENDL.z,B);r*=g;if(g<=0){h={h:BENDL.h,s:1,ra:0};r=yTab(BENDL.r,B)}}
    if(B>.15&&(p===H.parts[33]||p===H.parts[34])){_yE.setFromQuaternion(H.bn.th[p===H.parts[33]?1:-1].quaternion,'XYZ');y-=.15*ss(.13,.23,B)*ss(.25,.5,-_yE.x)}/* and the front door leaves of a raised thigh go down with them */
    const on=Math.abs(x)+Math.abs(y)+Math.abs(z)+Math.abs(r)>1e-4;
    if(p.att&&(on||q.on))for(const a of p.att){// what holds the part goes along: a stub moves with it, an arm (z0: its fixed end, l: its length) stretches
      if(a.l){const k=1-z/a.l;a.o.scale.z=k;a.o.position.z=a.z0*(1-k)}else a.o.position.set(x,y,z)}
    q.on=on;if(!on||!p.g.visible)continue;
    _yT.makeTranslation(x,y,z);
    if(h&&r){_yT.multiply(_yN.makeTranslation(h.h[0]*h.s,h.h[1],h.h[2])).multiply(h.ra===0?_yN.makeRotationX(r):h.ra===1?_yN.makeRotationY(r*h.s):_yN.makeRotationZ(r*h.s)).multiply(_yN.makeTranslation(-h.h[0]*h.s,-h.h[1],-h.h[2]))}
    _yM.multiplyMatrices(invR,p.bone.matrixWorld);p.g.matrix.premultiply(_yN.copy(_yM).invert()).premultiply(_yT).premultiply(_yM);p.g.matrixWorldNeedsUpdate=true}}
// pose targets kept inside the joint limits
const BENDJ={waist:[[-.06,.34],[-.06,.06],[-.06,.06]],chest:[[-.08,.44],[-.36,.36],[-.15,.15]]};
function jointLim(H,T,wide){const Y=H._yl&&H._yl.Y;if(!Y)return;if(H._wideP=!!wide)H._wide=true;for(const b in Y.jl){const L=wide&&BENDJ[b]||Y.jl[b];for(const n of T[b]?[[b,1]]:[[b+1,1],[b+'-1',-1]]){const t=T[n[0]];if(!t)continue;
    const c=(v,l,s)=>l?clamp((v||0)*s,l[0],l[1])*s:v||0;T[n[0]]=[c(t[0],L[0],1),c(t[1],L[1],n[1]),c(t[2],L[2],n[1])]}}
  if(wide){const b=T.waist[0]+T.chest[0],y=.36-.28*ss(.3,.75,b),c=T.chest;c[1]=clamp(c[1],-y,y);for(const q of[1,-1]){const t=T['th'+q];if(t)t[0]=Math.max(t[0],-1.05+.35*ss(.1,.28,b))}}}
