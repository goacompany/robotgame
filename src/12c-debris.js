// ---------- stones and torn plates that a blast throws about (models: tools/fx-blender/debris.py) ----------
function fxdGeo(k,yUp){const D=FXD[k],v=new Int16Array(txU8(D.v).buffer),n=D.n,P=new Float32Array(n*3),N=new Float32Array(n*3),C=new Float32Array(n*3);
  for(let i=0;i<n;i++){const o=i*7,a=[v[o]/16000,v[o+1]/16000,v[o+2]/16000],b=[v[o+3]/127,v[o+4]/127,v[o+5]/127];P.set(yUp?[a[0],a[2],-a[1]]:a,i*3);N.set(yUp?[b[0],b[2],-b[1]]:b,i*3);C.fill(v[o+6]/255*1.6,i*3,i*3+3)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('color',new THREE.BufferAttribute(C,3));g.setIndex(new THREE.BufferAttribute(new Uint16Array(txU8(D.i).buffer),1));g.computeBoundingSphere();return g}
const STN={N:80,L:[],i:0,im:null},_stM=new THREE.Matrix4(),_stQ=new Q4(),_stS=new V3();
function stnInit(){if(STN.im)return;const m=new THREE.MeshStandardMaterial({color:0x6a655e,roughness:1,metalness:0,vertexColors:true});STN.im=new THREE.InstancedMesh(fxdGeo('lump'),m,STN.N);STN.im.count=0;STN.im.frustumCulled=false;scene.add(STN.im);
  for(let k=0;k<STN.N;k++)STN.L.push({t:0,p:new V3(),v:new V3(),ax:new V3(),a:0,w:0,s:0,k:1,gy:0})}
// n stones of size s (m) out of the ground at speed sp
function fxStones(x,y,z,n,sp,s=.1){if(!STN.im)return;const gy=groundAt(x,z,y+1);n=fxQ(n);for(let k=0;k<n;k++){const q=STN.L[STN.i],a=fxR(0,6.283),h=sp*fxR(.25,1);STN.i=(STN.i+1)%STN.N;q.t=fxR(1.6,2.6);q.p.set(x+Math.cos(a)*.4,y+.1,z+Math.sin(a)*.4);q.v.set(Math.cos(a)*h,sp*fxR(.3,1),Math.sin(a)*h);q.ax.set(fxR(-1,1),fxR(-1,1),fxR(-1,1)).normalize();q.a=fxR(0,6);q.w=fxR(4,14);q.s=s*(.4+1.3*Math.random()*Math.random());q.k=fxR(.65,1);q.gy=gy}}
function stnTick(dt){if(!STN.im)return;let n=0;for(const q of STN.L){if(q.t<=0)continue;q.t-=dt;q.v.y-=26*dt;q.p.addScaledVector(q.v,dt);q.a+=q.w*dt;const g=q.gy+q.s*.5;if(q.p.y<g){q.p.y=g;if(q.v.y<-3){q.v.y*=-.32;q.w*=.6}else{q.v.y=0;q.w=0}q.v.x*=.55;q.v.z*=.55}
    const s=q.s*Math.min(1,q.t*3);_stM.compose(q.p,_stQ.setFromAxisAngle(q.ax,q.a),_stS.set(s,s*q.k,s*1.1));STN.im.setMatrixAt(n++,_stM)}STN.im.count=n;STN.im.visible=n>0;if(n)STN.im.instanceMatrix.needsUpdate=true}
// the road broken by both fists of Slabshot (V403): slabs tipped up, lie there a while and sink away. Only on level ground, not on a train
const BRK={N:4,L:[],i:0,im:null},_brP=new V3(),_brU=new V3(0,1,0);
function brkInit(){if(BRK.im)return;const m=new THREE.MeshStandardMaterial({color:0x2b2c2e,roughness:.95,metalness:0,vertexColors:true,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});BRK.im=new THREE.InstancedMesh(fxdGeo('road',1),m,BRK.N);BRK.im.count=0;BRK.im.frustumCulled=false;BRK.im.receiveShadow=true;scene.add(BRK.im);
  for(let k=0;k<BRK.N;k++)BRK.L.push({t:0,p:new V3(),a:0,s:1})}
function roadBreak(x,y,z,R,t=14){if(!BRK.im||CB.tr)return false;if(t>1)for(let k=0;k<8;k++){const a=k*PI/4;if(Math.abs(groundAt(x+Math.cos(a)*R*1.05,z+Math.sin(a)*R*1.05,y+1)-y)>.03)return false}
  const q=BRK.L[BRK.i];BRK.i=(BRK.i+1)%BRK.N;q.t=t;q.p.set(x,y,z);q.a=fxR(0,6.283);q.s=R;return true}
function brkTick(dt){if(!BRK.im)return;let n=0;for(const q of BRK.L){if(q.t<=0)continue;q.t-=dt;const k=clamp(q.t/2.5,0,1);_stM.compose(_brP.set(q.p.x,q.p.y-(1-k)*.3*q.s,q.p.z),_stQ.setFromAxisAngle(_brU,q.a),_stS.set(q.s,q.s,q.s));BRK.im.setMatrixAt(n++,_stM)}BRK.im.count=n;BRK.im.visible=n>0;if(n)BRK.im.instanceMatrix.needsUpdate=true}
