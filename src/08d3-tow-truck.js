// ---------- the tow truck: a character whose robot is still to be made (tools/tow-blender/later); for now its car stands on the robot page ----------
let TOW_U=null;const TOW_G={};
function towGeo(k,mir){const key=k+(mir?'-':'');if(TOW_G[key])return TOW_G[key];const t=TOW_T[k];if(!TOW_U){const z=txU8(TOW_D.d);TOW_U=SH_INFL(z,new Uint8Array(TOW_D.n));TOW_D.d=''}
  const [sc,nv,ni,v,ix]=t,vs=new Uint8Array(nv*12),I=new Uint32Array(ni),cut=r=>TOW_U.subarray(r[0],r[0]+r[1]);SH_MOPT.decodeVertexBuffer(vs,nv,12,cut(v));SH_MOPT.decodeIndexBuffer(new Uint8Array(I.buffer),ni,4,cut(ix));
  const S=new Int16Array(vs.buffer),P=new Float32Array(nv*3),N=new Float32Array(nv*3),U=new Float32Array(nv*2),q=sc/32767,m=mir?-1:1;
  for(let i=0;i<nv;i++){const a=i*6,b=i*12,o=i*3;P[o]=S[a]*q*m;P[o+1]=S[a+1]*q;P[o+2]=S[a+2]*q;const e=vs[b+8];let x=(vs[b+6]*16+(e&15))/2047.5-1,y=(vs[b+7]*16+(e>>4))/2047.5-1;const z=1-Math.abs(x)-Math.abs(y);if(z<0){const t=(1-Math.abs(y))*(x<0?-1:1);y=(1-Math.abs(x))*(y<0?-1:1);x=t}
    const l=Math.hypot(x,y,z)||1;N[o]=x/l*m;N[o+1]=y/l;N[o+2]=z/l;const ax=Math.abs(x),ay=Math.abs(y),az=Math.abs(z),j=i*2;if(ax>=ay&&ax>=az){U[j]=P[o+2]*2;U[j+1]=P[o+1]*2}else if(ay>=az){U[j]=P[o]*2;U[j+1]=P[o+2]*2}else{U[j]=P[o]*2;U[j+1]=P[o+1]*2}}
  if(mir)for(let i=0;i<ni;i+=3){const c=I[i+1];I[i+1]=I[i+2];I[i+2]=c}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('uv',new THREE.BufferAttribute(U,2));g.setIndex(new THREE.BufferAttribute(nv<65536?new Uint16Array(I):I,1));g.computeBoundingSphere();return TOW_G[key]=g}
const towMats=(()=>{let R=null;return VR=>{if(R)return R;const M=gcarMats(VR),ds=THREE.DoubleSide,teal=M.paint.clone();teal.color=new THREE.Color(0x00697a);teal.metalness=.35;teal.roughness=.3;/* closed bodies: only their outer side is drawn, else splinters of the cuts show as dark dots */teal.side=THREE.FrontSide;M.paint.side=THREE.FrontSide;
  return R={white:M.paint,teal:metalSkin(teal,'c'),black:M.black,rubber:ccMat({color:0x0b0b0c,metalness:0,roughness:.86,envMapIntensity:.35,side:ds}),chrome:M.chrome,silver:M.alloy,dark:M.gun,frame:M.rec,glass:M.glass,lens:M.lens,led:M.drl,amber:M.amber,red:M.tail,
    yellow:ccMat({color:0xe0a005,metalness:.1,roughness:.38,clearcoat:.6,clearcoatRoughness:.2,side:ds}),orange:ccMat({color:0xa82c00,metalness:0,roughness:.5,side:ds}),wood:ccMat({color:0x4e2c14,metalness:0,roughness:.8,envMapIntensity:.5,side:ds}),inner:M.cab,seat:M.seat,cable:M.gun}}})();
// the whole closed truck, built when it is first looked at
let TOW_V=null;function towShow(){if(TOW_V)return TOW_V;const g=TOW_V=new THREE.Group(),MT=towMats({no:'06',car:'견인차',col:0xe4e7ea,dk:0x00697a});
  for(const k in TOW_T){const [n,mt]=k.split('|'),wh=/^w[FRI]$/.test(n),c=TOW_C[n];for(const s of wh||n.endsWith('R')&&n!=='floorR'?[1,-1]:[1]){const m=new THREE.Mesh(towGeo(k,s<0),MT[mt]);m.position.set(c[0]*s,c[1],c[2]-.39);/* turned about its middle */m.castShadow=!m.material.transparent;m.receiveShadow=true;if(m.material.transparent)m.renderOrder=2;g.add(m)}}
  g.visible=false;scene.add(g);return g}
