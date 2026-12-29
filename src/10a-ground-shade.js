// ---------- shadows that stay on the wheels ----------
// 1. the sun's shadow map covers 96 m round the player; a fighter further off lost his shadow or kept a cut-off piece of it lying beside him.
//    Its middle now moves up to 18 m towards the nearest far opponent, on whole texels (edges do not crawl), and the rim fades out (01).
// 2. the dark patch where a car stands on the road: skylight does not get under a car, and the renderer has no occlusion of its own.
const GS={o:new V3(),w:new V3(),r:new V3(),u:new V3(),d:new V3(-40,70,28),n:null,M:new Map(),T:{},E:.3};
GS.r.set(0,1,0).cross(GS.d).normalize();GS.n=GS.d.clone().normalize();GS.u.copy(GS.n).cross(GS.r).normalize();
function sunFollow(F,dt){const p=F.P.pos;let b=80,t=null;for(const E of FIGHTERS){if(E===F||E.wreck||!E.H.root.visible)continue;const d=Math.hypot(E.P.pos.x-p.x,E.P.pos.z-p.z);if(d>34&&d<b){b=d;t=E}}
  GS.w.set(0,0,0);if(t)GS.w.set(t.P.pos.x-p.x,0,t.P.pos.z-p.z).multiplyScalar(Math.min(18,b-34)/b);GS.o.lerp(GS.w,1-Math.exp(-3*Math.min(.1,dt||0)));
  const c=sun.target.position.copy(p).add(GS.o),q=96/sun.shadow.mapSize.x,a=c.dot(GS.r),e=c.dot(GS.u);c.addScaledVector(GS.r,Math.round(a/q)*q-a).addScaledVector(GS.u,Math.round(e/q)*q-e);sun.position.copy(c).add(GS.d)}
// footprint in the car's own metres: half width, front and rear end, wheels [x, z, half width, half length]
const GS_CAR={hw:.93,f:2.25,r:-2.22,wh:[[.8,1.45,.17,.3],[.8,-1.45,.17,.3]]},GS_MIX={hw:1.05,f:2.97,r:-3.18,wh:[[.905,1.95,.19,.34],[.905,-1.45,.19,.34],[.905,-2.5,.19,.34]]};
function gsMesh(F){const C=F.H.MIX?GS_MIX:GS_CAR,k=F.H.MIX?'m':'c',E=GS.E,X=C.hw+E,Z0=C.r-E,Z1=C.f+E;
  if(!GS.T[k]){const w=64,h=160,c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),I=x.createImageData(w,h),sm=(a,b,v)=>{v=clamp((v-a)/(b-a),0,1);return v*v*(3-2*v)};
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){const px=Math.abs(((i+.5)/w*2-1)*X),pz=Z1+(Z0-Z1)*(j+.5)/h,cz=(C.f+C.r)/2,hz=(C.f-C.r)/2,ax=px-C.hw+.25,az=Math.abs(pz-cz)-hz+.25,sd=Math.hypot(Math.max(ax,0),Math.max(az,0))+Math.min(Math.max(ax,az),0)-.25;
      let a=.74*sm(E,-.42,sd);for(const q of C.wh){const e=Math.hypot(Math.max(0,px-q[0]-q[2]),Math.max(0,q[0]-q[2]-px),Math.max(0,Math.abs(pz-q[1])-q[3]));a=Math.max(a,.9*sm(.3,0,e)*sm(E,E*.3,sd))}
      I.data[(j*w+i)*4+3]=a*255}
    x.putImageData(I,0,0);const t=new THREE.CanvasTexture(c);t.generateMipmaps=true;GS.T[k]=t}
  const g=new THREE.PlaneGeometry(X*2,Z1-Z0);g.rotateX(-PI/2);g.rotateY(PI);g.translate(0,0,(Z0+Z1)/2);
  const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({map:GS.T[k],color:0,transparent:true,depthWrite:false}));offMat(m.material,-2,-8);m.renderOrder=-1;m.castShadow=m.receiveShadow=false;m.visible=false;scene.add(m);return m}
function gsTick(){for(const [F,m] of GS.M)if(!FIGHTERS.includes(F)){scene.remove(m);m.geometry.dispose();m.material.dispose();GS.M.delete(F)}
  for(const F of FIGHTERS){const P=F.P,R=F.H.root,h=P.pos.y-(P.gy??P.pos.y);let a=R.visible&&!F.wreck?1-clamp(P.K*2.5,0,1):0;a*=1-clamp((h-.05)/1.6,0,1);if(F.fli)a*=1-clamp((F.fly||0)/1.2,0,1);let m=GS.M.get(F);if(!(a>.01)){if(m)m.visible=false;continue}
    if(!m)GS.M.set(F,m=gsMesh(F));m.visible=true;m.material.opacity=a;m.position.copy(R.position);m.position.y-=Math.max(0,h)-.03;if(F.fli){m.position.set(P.pos.x,P.gy+.03,P.pos.z);m.rotation.set(0,P.face,0)}else m.quaternion.copy(R.quaternion);m.scale.copy(R.scale)}}
