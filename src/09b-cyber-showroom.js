// ---------- materials, models and night sky of the city (map 2) ----------
// (once shared with the showroom, map 1, which is gone since V438: its models are in the git history)
const SHZ=0;
let SM_=null,SHT=null;
// procedural detail maps (one 4 m tile): panel seams, rivets, vents, scratches and grime -> albedo variation, normal, roughness
function shTex(){if(SHT)return SHT;const N=1024,mk=()=>{const c=document.createElement('canvas');c.width=c.height=N;return c},H=mk(),hx=H.getContext('2d'),A=mk(),ax=A.getContext('2d'),R=mk(),rx=R.getContext('2d');
  let sd=7;const rnd=()=>{sd=(sd*16807)%2147483647;return(sd-1)/2147483646};
  hx.fillStyle='#808080';hx.fillRect(0,0,N,N);ax.fillStyle='#d8d8d8';ax.fillRect(0,0,N,N);rx.fillStyle='#7a7a7a';rx.fillRect(0,0,N,N);
  // panels: recursive split of the tile into plates, each slightly raised or sunk, with a dark groove round it
  const panels=[];const split=(x,y,w,h,dep)=>{if(dep>3||w<230||h<230||rnd()<.22*dep){panels.push([x,y,w,h]);return}if(w>h){const c=Math.round(w*(.3+rnd()*.4));split(x,y,c,h,dep+1);split(x+c,y,w-c,h,dep+1)}else{const c=Math.round(h*(.3+rnd()*.4));split(x,y,w,c,dep+1);split(x,y+c,w,h-c,dep+1)}};
  split(0,0,N,N,0);
  for(const [x,y,w,h] of panels){const lv=118+rnd()*22,t=rnd();hx.fillStyle=`rgb(${lv},${lv},${lv})`;hx.fillRect(x+4,y+4,w-8,h-8);
    {const v=222+rnd()*26|0;ax.fillStyle=`rgb(${v},${v},${v})`};ax.fillRect(x+4,y+4,w-8,h-8);rx.fillStyle=`rgb(${110+rnd()*60|0},${110+rnd()*60|0},${110+rnd()*60|0})`;rx.fillRect(x+4,y+4,w-8,h-8);
    hx.strokeStyle='#202020';hx.lineWidth=4;hx.strokeRect(x+2,y+2,w-4,h-4);ax.strokeStyle='#4a4a4a';ax.lineWidth=3;ax.strokeRect(x+2,y+2,w-4,h-4);
    // rivets along the plate edges
    if(t<.6)for(const [px,py,len,hor] of[[x+14,y+14,w-28,1],[x+14,y+h-14,w-28,1],[x+14,y+14,h-28,0],[x+w-14,y+14,h-28,0]])for(let k=0;k<=len;k+=26){const cx=hor?px+k:px,cy=hor?py:py+k,g=hx.createRadialGradient(cx-1,cy-1,0,cx,cy,5);g.addColorStop(0,'#e8e8e8');g.addColorStop(1,'#80808000');hx.fillStyle=g;hx.beginPath();hx.arc(cx,cy,5,0,7);hx.fill();ax.fillStyle='#b0b0b0';ax.beginPath();ax.arc(cx,cy,3,0,7);ax.fill()}
    // vent slots on some plates
    if(t>.8&&w>160&&h>100){for(let k=0;k<6;k++){const vy=y+h*.25+k*12;hx.fillStyle='#303030';hx.fillRect(x+w*.2,vy,w*.6,6);ax.fillStyle='#202020';ax.fillRect(x+w*.2,vy,w*.6,6)}}}
  // scratches and grime
  for(let k=0;k<900;k++){const x=rnd()*N,y=rnd()*N,a=rnd()*PI,l=6+rnd()*40;ax.strokeStyle=`rgba(255,255,255,${.05+rnd()*.12})`;ax.lineWidth=.8;ax.beginPath();ax.moveTo(x,y);ax.lineTo(x+Math.cos(a)*l,y+Math.sin(a)*l);ax.stroke();rx.strokeStyle='rgba(40,40,40,.35)';rx.beginPath();rx.moveTo(x,y);rx.lineTo(x+Math.cos(a)*l,y+Math.sin(a)*l);rx.stroke()}
  for(let k=0;k<90;k++){const x=rnd()*N,y=rnd()*N,r=30+rnd()*120,g=ax.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(60,50,40,${.05+rnd()*.08})`);g.addColorStop(1,'rgba(60,50,40,0)');ax.fillStyle=g;ax.fillRect(x-r,y-r,2*r,2*r);
    const g2=rx.createRadialGradient(x,y,0,x,y,r);g2.addColorStop(0,'rgba(230,230,230,.25)');g2.addColorStop(1,'rgba(230,230,230,0)');rx.fillStyle=g2;rx.fillRect(x-r,y-r,2*r,2*r)}
  // height -> normal map
  const hd=hx.getImageData(0,0,N,N).data,nc=mk(),nx=nc.getContext('2d'),nd=nx.createImageData(N,N),hv=(x,y)=>hd[(((y+N)%N)*N+((x+N)%N))*4]/255;
  for(let y=0;y<N;y++)for(let x=0;x<N;x++){const dx=(hv(x+1,y)-hv(x-1,y))*3.2,dy=(hv(x,y+1)-hv(x,y-1))*3.2,l=Math.hypot(dx,dy,1),o=(y*N+x)*4;nd.data[o]=(-dx/l*.5+.5)*255;nd.data[o+1]=(dy/l*.5+.5)*255;nd.data[o+2]=(1/l*.5+.5)*255;nd.data[o+3]=255}
  nx.putImageData(nd,0,0);
  const T=(c,srgb)=>{const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=renderer.capabilities.getMaxAnisotropy?renderer.capabilities.getMaxAnisotropy():8;if(srgb)t.encoding=THREE.sRGBEncoding;return t};
  return SHT={map:T(A,true),normalMap:T(nc,false),roughnessMap:T(R,false)}}
function shMats(){if(SM_)return SM_;const X=shTex(),S=(c,m,r,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:c,metalness:m,roughness:r,envMapIntensity:1,map:X.map,normalMap:X.normalMap,normalScale:new THREE.Vector2(.9,.9),roughnessMap:X.roughnessMap},o)),G=c=>new THREE.MeshBasicMaterial({color:c,toneMapped:false});
  SM_={gun:S(0x3a3f47,.85,.42),steel:S(0x7c848e,.9,.3),dark:S(0x1d2126,.7,.55),brass:S(0x9b7743,.9,.34),red:S(0x8a1d22,.6,.38),panel:S(0x58606b,.8,.38),blue:S(0x2c4f7a,.7,.35),
    glowC:G(0x6ff3ff),glowA:G(0xffb648),glowR:G(0xff4a3a),glowW:G(0xfff2d6),glowG:G(0x7dff9a),
    glass:S(0x8fd2ff,.2,.06,{transparent:true,opacity:.35,depthWrite:false,map:null,normalMap:null,roughnessMap:null}),floor:S(0x060c14,.3,.62,{transparent:true,opacity:.78,depthWrite:true,polygonOffset:true,polygonOffsetFactor:6,polygonOffsetUnits:8,envMapIntensity:.9,map:null,normalMap:null,roughnessMap:null})};return SM_}
// ---------- buildings modelled in Blender (tools/showroom-blender) ----------
// the pack (09aa) holds every building's static meshes per material and its moving parts, with baked ambient occlusion per vertex
let SHD=null,SMB_=null,SHW=null,SHA=null;
function shData(){if(SHD)return SHD;const z=txU8(SH_DATA.d);
  const u=SH_INFL(z,new Uint8Array(SH_DATA.n)),hl=u[0]|u[1]<<8|u[2]<<16|u[3]<<24,H=JSON.parse(new TextDecoder().decode(u.subarray(4,4+hl))),B={};
  for(const b of H.b){b.u=u;b.o=4+hl;B[b.name]=b}return SHD={signs:H.signs,B}}
// colliders of the Blender buildings, worked out beforehand
let SHCD=null;function shPre(bl,gx,gz=SHZ){if(SHCD===null){SHCD=false;if(typeof SH_COLS!=='undefined'){const z=txU8(SH_COLS.d);
    const u=SH_INFL(z,new Uint8Array(SH_COLS.n));SHCD={a:new Int16Array(u.buffer,u.byteOffset,u.length>>1),h:SH_COLS.h}}}
  // boxes of building bl with its origin at (gx,gz) (0,0: the building's own frame)
  const e=SHCD&&SHCD.h[bl];if(!e)return null;const a=SHCD.a,out=[],ox=gx-e[0],oz=gz-(e[3]||0);
  for(let i=e[1];i<e[1]+e[2]*6;i+=6){const x0=a[i]/2+ox,x1=a[i+1]/2+ox,z0=a[i+2]/2+oz,z1=a[i+3]/2+oz;out.push({x0,x1,z0,z1,h:a[i+5]/10,y0:a[i+4]/2,cx:(x0+x1)/2,cz:(z0+z1)/2,auto:1})}return out}
// decoded once
function shGeo(b,m){if(m._g)return m._g;const src=(r)=>b.u.subarray(b.o+r[0],b.o+r[0]+r[1]),vs=new Uint8Array(m.nv*m.st),ib=new Uint32Array(m.ni);
  SH_MOPT.decodeVertexBuffer(vs,m.nv,m.st,src(m.v));SH_MOPT.decodeIndexBuffer(new Uint8Array(ib.buffer),m.ni,4,src(m.i));
  const dv=new DataView(vs.buffer),n=m.nv,P=new Float32Array(n*3),C=new Uint8Array(n*3),q=b.s/32767,uvm=m.st===12,U=new Float32Array(n*2);
  for(let i=0;i<n;i++){const o=i*m.st;P[i*3]=dv.getInt16(o,true)*q;P[i*3+1]=dv.getInt16(o+2,true)*q;P[i*3+2]=dv.getInt16(o+4,true)*q;C[i*3]=C[i*3+1]=C[i*3+2]=vs[o+6];
    if(uvm){U[i*2]=dv.getInt16(o+8,true)/4096;U[i*2+1]=dv.getInt16(o+10,true)/4096}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setIndex(new THREE.BufferAttribute(n<65536?Uint16Array.from(ib):ib,1));g.computeVertexNormals();
  g.setAttribute('color',new THREE.BufferAttribute(C,3,true));
  if(!uvm){const N=g.attributes.normal.array;for(let i=0;i<n;i++){const ax=Math.abs(N[i*3]),ay=Math.abs(N[i*3+1]),az=Math.abs(N[i*3+2]),x=P[i*3]/8,y=P[i*3+1]/8,z=P[i*3+2]/8;
    if(ax>=ay&&ax>=az){U[i*2]=z;U[i*2+1]=y}else if(ay>=az){U[i*2]=x;U[i*2+1]=z}else{U[i*2]=x;U[i*2+1]=y}}}
  g.setAttribute('uv',new THREE.BufferAttribute(U,2));g.computeBoundingSphere();return m._g=g}
// lit windows: 16 x 16 cells (3 m x 4 m each), dark glass albedo + an emissive map of the lit ones
function shWin(){if(SHW)return SHW;const N=1024,mk=()=>{const c=document.createElement('canvas');c.width=c.height=N;return c},A=mk(),E=mk(),a=A.getContext('2d'),e=E.getContext('2d');let sd=11;const r=()=>{sd=(sd*16807)%2147483647;return(sd-1)/2147483646};
  a.fillStyle='#0a0e13';a.fillRect(0,0,N,N);e.fillStyle='#000';e.fillRect(0,0,N,N);const pal=['#ffd59a','#ffd59a','#ffe9c4','#fff4e0','#8fe9ff','#ffb648','#ff8ae0','#b8f7ff'];
  for(let j=0;j<16;j++){const fl=r()<.12?0:r()<.15?2:1;for(let i=0;i<16;i++){const x=i*64,y=j*64,g=a.createLinearGradient(x,y,x+64,y+64);g.addColorStop(0,'#26344a');g.addColorStop(.5,'#121a26');g.addColorStop(1,'#1c2838');a.fillStyle=g;a.fillRect(x+5,y+7,54,48);
      a.fillStyle='rgba(160,200,255,.08)';a.beginPath();a.moveTo(x+10,y+55);a.lineTo(x+30,y+7);a.lineTo(x+40,y+7);a.lineTo(x+20,y+55);a.fill();
      const lit=fl===2||(fl===1&&r()<.4);if(lit){const c=pal[(r()*pal.length)|0],k=.45+r()*.55;e.globalAlpha=k;e.fillStyle=c;e.fillRect(x+5,y+7,54,48);
        if(r()<.35){e.globalAlpha=1;e.fillStyle='#000';for(let b=0;b<6;b++)e.fillRect(x+5,y+9+b*8,54,3)}else if(r()<.25){e.globalAlpha=1;e.fillStyle='#000';e.fillRect(x+12+r()*20,y+26,12,29)}e.globalAlpha=1}
      a.fillStyle='#05070a';a.fillRect(x,y,64,7);a.fillRect(x,y,5,64);a.fillRect(x+30,y+7,3,48)}}
  const T=(c,s)=>{const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;if(s)t.encoding=THREE.sRGBEncoding;return t};return SHW={map:T(A,1),em:T(E,1)}}
// neon sign atlas: drawn from the table that kit.py packed (rects in a 2048 x 2048 sheet)
function shAtlas(){if(SHA)return SHA;const c=document.createElement('canvas');c.width=c.height=2048;const x=c.getContext('2d'),F="'Noto Sans KR',sans-serif";x.fillText=()=>{};// signs show their neon panels without any lettering
  const fit=(t,f,mw,wt=900)=>{x.font=`${wt} ${f}px ${F}`;const w=x.measureText(t).width;if(w>mw){f*=mw/w;x.font=`${wt} ${f}px ${F}`}return f};
  for(const s of shData().signs){const [X,Y,W,H]=s.r,tr=s.bg.length===9&&s.bg.endsWith('00');x.save();x.beginPath();x.rect(X,Y,W,H);x.clip();x.textAlign='center';x.textBaseline='middle';
    if(!tr){if(s.k==='ad'){const g=x.createLinearGradient(X,Y,X,Y+H);g.addColorStop(0,s.bg);g.addColorStop(1,'#05060a');x.fillStyle=g}else x.fillStyle=s.bg;x.fillRect(X,Y,W,H)}
    const lw=Math.max(4,Math.min(W,H)*.045);x.shadowColor=s.a;x.shadowBlur=16;x.strokeStyle=s.a;x.lineWidth=lw;x.strokeRect(X+lw*1.2,Y+lw*1.2,W-lw*2.4,H-lw*2.4);
    x.shadowColor=s.fg;x.fillStyle=s.fg;
    if(s.k==='v'){const n=s.t.length,ch=(H-lw*5)/n,f=Math.min(W*.74,ch*.84);x.font=`900 ${f}px ${F}`;s.t.forEach((t,i)=>{x.fillText(t,X+W/2,Y+lw*2.5+ch*(i+.52))})}
    else if(s.k==='h'){const two=s.t.length>1;fit(s.t[0],H*(two?.44:.6),W*.86);x.fillText(s.t[0],X+W/2,Y+H*(two?.37:.52));if(two){x.fillStyle=s.a;x.shadowColor=s.a;fit(s.t[1],H*.25,W*.8,700);x.fillText(s.t[1],X+W/2,Y+H*.75)}}
    else{// poster: accent rings, title, sub line on a bar
      x.strokeStyle=s.a;x.shadowColor=s.a;for(let k=0;k<3;k++){x.lineWidth=lw*(1.6-k*.4);x.beginPath();x.arc(X+W/2,Y+H*.5,W*(.18+k*.1),0,7);x.stroke()}
      x.fillStyle=s.fg;x.shadowColor=s.fg;fit(s.t[0],W*.3,W*.84);x.fillText(s.t[0],X+W/2,Y+H*.2);
      if(!tr){x.fillStyle=s.a;x.shadowBlur=0;x.fillRect(X+lw*2,Y+H*.78,W-lw*4,H*.12)}x.fillStyle=tr?s.a:s.bg;x.shadowColor=s.a;x.shadowBlur=tr?16:0;fit(s.t[1]||'',H*.075,W*.8,800);x.fillText(s.t[1]||'',X+W/2,Y+H*.84)}
    x.restore()}
  const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=8;return SHA=t}
// fine grain for road surfaces, shared by the road tiles and the map's own road material
let SHRT=null;function shRoadTex(){if(SHRT)return SHRT;const N=512,c=document.createElement('canvas');c.width=c.height=N;const x=c.getContext('2d'),im=x.createImageData(N,N),d=im.data;
  for(let i=0;i<N*N;i++){const v=176+(Math.random()-.5)*56+(Math.random()<.03?-50:0)+(Math.random()<.015?40:0);d[i*4]=d[i*4+1]=d[i*4+2]=v;d[i*4+3]=255}
  x.putImageData(im,0,0);const T=new THREE.CanvasTexture(c);T.wrapS=T.wrapT=THREE.RepeatWrapping;T.encoding=THREE.sRGBEncoding;T.anisotropy=4;return SHRT=T}
function shMatsB(){if(SMB_)return SMB_;const M=shMats(),X=shTex(),B={};
  for(const k in M){const m=M[k];if(m.type==='MeshStandardMaterial'&&!m.transparent){const c=m.clone();c.vertexColors=true;B[k]=c}else B[k]=m}
  const S=(c,me,r,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:c,metalness:me,roughness:r,map:X.map,normalMap:X.normalMap,normalScale:new THREE.Vector2(.9,.9),roughnessMap:X.roughnessMap,vertexColors:true},o)),G=c=>new THREE.MeshBasicMaterial({color:c,toneMapped:false});
  B.conc=S(0x3a3f46,.25,.78);B.chrome=S(0xd5dce6,1,.14);B.glowM=G(0xff4fd8);B.glowP=G(0xa86bff);
  // the road tiles: a dark gunmetal surface with a fine grain (planar uv, 8 m repeat) to sit with the steel floor modules, steel
  // kerbs, white and amber paint
  {const T=shRoadTex(),P=(c,me,r,o={})=>new THREE.MeshStandardMaterial(Object.assign({color:c,metalness:me,roughness:r,vertexColors:true},o));
    B.leaf=P(0x2f5634,0,.85);B.grass=P(0x34502f,0,.95);B.asph=P(0x161a20,.25,.68,{map:T});B.tar=P(0x0d0f12,.3,.6,{map:T});B.curb=P(0x5d6570,.6,.45,{map:T});B.paintW=P(0xdfe4ea,0,.6);B.paintY=P(0xe2a22a,0,.6)}
  const W=shWin();B.win=new THREE.MeshStandardMaterial({color:0xffffff,map:W.map,emissiveMap:W.em,emissive:0xffffff,emissiveIntensity:1.3,metalness:.75,roughness:.2,vertexColors:true});
  const A=shAtlas();B.sign=new THREE.MeshBasicMaterial({map:A,toneMapped:false});B.holo=new THREE.MeshBasicMaterial({map:A,toneMapped:false,transparent:true,opacity:.9,blending:THREE.AdditiveBlending,depthWrite:false});
  return SMB_=B}
// ---- PC-quality building materials for the showroom: interior-mapped glass, cast concrete, large-scale tone variation ----
// tileable value noise (n x n, octaves of grid g), 0..1
function shNoise(n,gs,amp,seed){let sd=seed;const r=()=>{sd=(sd*16807)%2147483647;return(sd-1)/2147483646},o=new Float32Array(n*n);let tot=0;
  gs.forEach((g,gi)=>{const v=new Float32Array(g*g).map(r),a=amp[gi];tot+=a;for(let y=0;y<n;y++){const fy=y/n*g,y0=fy|0,ty=fy-y0,sy=ty*ty*(3-2*ty);for(let x=0;x<n;x++){const fx=x/n*g,x0=fx|0,tx=fx-x0,sx=tx*tx*(3-2*tx),
    i00=v[y0*g+x0],i10=v[y0*g+(x0+1)%g],i01=v[((y0+1)%g)*g+x0],i11=v[((y0+1)%g)*g+(x0+1)%g];o[y*n+x]+=a*((i00*(1-sx)+i10*sx)*(1-sy)+(i01*(1-sx)+i11*sx)*sy)}}});
  for(let i=0;i<o.length;i++)o[i]/=tot;return o}
let SHMAC=null;function shMacro(){if(SHMAC)return SHMAC;const n=256,a=shNoise(n,[4,8,16,32],[1,.6,.35,.2],3),b=shNoise(n,[6,12,24,48],[1,.6,.4,.25],9),c=document.createElement('canvas');c.width=c.height=n;
  const x=c.getContext('2d'),im=x.createImageData(n,n);for(let i=0;i<n*n;i++){im.data[i*4]=a[i]*255;im.data[i*4+1]=b[i]*255;im.data[i*4+2]=128;im.data[i*4+3]=255}x.putImageData(im,0,0);
  const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;return SHMAC=t}
// cast concrete, 8 m tile: formwork panels with seams and tie holes, pores and blotches
let SHCT=null;function shConcTex(){if(!SHCT)for(const g=shConcGen();!g.next().done;);return SHCT}
// the same work in steps
function*shConcGen(){if(SHCT)return;const N=1024,mk=()=>{const c=document.createElement('canvas');c.width=c.height=N;return c},A=mk(),H=mk(),R=mk();
  const nb=shNoise(N,[8,24,64,160],[1,.5,.3,.18],21),nf=shNoise(N,[256],[1],5),ai=A.getContext('2d').createImageData(N,N),hi=H.getContext('2d').createImageData(N,N),ri=R.getContext('2d').createImageData(N,N),aD=ai.data,hD=hi.data,rD=ri.data;yield;
  const PW=N/3,PH=N/6,M=2147483647,XP=new Float64Array(N);for(let x=0;x<N;x++)XP[x]=x%PW;
  // q: a row of chance numbers, q*16807 mod M in whole numbers (start value: that of the pattern as it has always been)
  let q=897843098;for(let y=0;y<N;y++){if(y%128===127)yield;const py=y%PH,ey=Math.min(py,PH-py),v0=py-PH*.25,v1=py-PH*.75,vn=Math.abs(v0)<5?v0:Math.abs(v1)<5?v1:null;for(let x=0;x<N;x++){const i=y*N+x,px=XP[x],e=Math.min(px,PW-px,ey);
    let t=16807*(q&65535),u=16807*(q>>>16);t+=(u&32767)*65536;if(t>M)t-=M;t+=u>>>15;if(t>M)t-=M;q=16807*(t&65535);u=16807*(t>>>16);q+=(u&32767)*65536;if(q>M)q-=M;q+=u>>>15;if(q>M)q-=M;
    const n1=nf[i]-.5,n2=nb[i]-.5;let h=.55+n1*.25,al=.64+n2*.16+n1*.1+((t-1)/2147483646-.5)*.05;
    if(e<2.6){h-=.45*(1-e/2.6);al-=.16*(1-e/2.6)}
    if(vn!==null)for(let k=0;k<2;k++){const g=px-PW*(k?.8:.2);if(g>=5||g<=-5)continue;const d=Math.hypot(g,vn);if(d<5){h-=.4*(1-d/5);al-=.18*(1-d/5)}}
    if((q-1)/2147483646<.006){h-=.22;al-=.07}
    const o=i*4,a=al*255,v=a<0?0:a>255?255:a;
    aD[o]=v*1.02;aD[o+1]=v;aD[o+2]=v*.97;aD[o+3]=255;hD[o]=hD[o+1]=hD[o+2]=h*255;hD[o+3]=255;rD[o]=rD[o+1]=rD[o+2]=(.86+n2*.2)*255;rD[o+3]=255}}yield;
  A.getContext('2d').putImageData(ai,0,0);R.getContext('2d').putImageData(ri,0,0);
  const nc=mk(),nd=nc.getContext('2d').createImageData(N,N),hd=hi.data,nD=nd.data;
  for(let y=0;y<N;y++){const r0=y*N,rn=(y+1)%N*N,rp=(y+N-1)%N*N;for(let x=0;x<N;x++){const dx=(hd[(r0+(x+1)%N)*4]/255-hd[(r0+(x+N-1)%N)*4]/255)*2.4,dy=(hd[(rn+x)*4]/255-hd[(rp+x)*4]/255)*2.4,l=Math.hypot(dx,dy,1),o=(r0+x)*4;nD[o]=(-dx/l*.5+.5)*255;nD[o+1]=(dy/l*.5+.5)*255;nD[o+2]=(1/l*.5+.5)*255;nD[o+3]=255}if(y%256===255)yield}
  nc.getContext('2d').putImageData(nd,0,0);
  const T=(c,s)=>{const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=renderer.capabilities.getMaxAnisotropy?renderer.capabilities.getMaxAnisotropy():8;if(s)t.encoding=THREE.sRGBEncoding;return t};
  if(!SHCT)SHCT={map:T(A,1),normalMap:T(nc),roughnessMap:T(R)}}
// large-scale tone and roughness variation so the 8 m detail tile never reads as a repeat across a 300 m face
function shMacroHook(m){const M=shMacro();m.onBeforeCompile=s=>{s.uniforms.tMac={value:M};s.fragmentShader='uniform sampler2D tMac;\n'+s.fragmentShader
  .replace('#include <color_fragment>','#include <color_fragment>\n{vec4 q=texture2D(tMac,vUv*.071),q2=texture2D(tMac,vUv*.31+.37);diffuseColor.rgb*=mix(.74,1.14,q.r)*mix(.9,1.07,q2.g);}')
  .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor*mix(.8,1.22,texture2D(tMac,vUv*.13+.61).g),.04,1.);')};m.customProgramCacheKey=()=>'shmac';return m}
// interior-mapped curtain wall: per pane a mullion frame and a spandrel; behind the glass a room (two panes wide, one storey high,
// about 7 m deep) traced from the view ray: walls, floor, a ceiling light, a furniture row, blinds; lit or dark per room
const SH_ROOM=`float rcH(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
`;
function shRoomMat(cs){const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.06,metalness:0,vertexColors:true,envMapIntensity:1.6});
  m.defines={USE_UV:'',RC_S:cs.toFixed(1)};m.extensions={derivatives:true};
  m.onBeforeCompile=s=>{s.fragmentShader=SH_ROOM+s.fragmentShader
    .replace('#include <color_fragment>',`#include <color_fragment>
      vec2 rc_c=vUv*RC_S,rc_f=fract(rc_c),rc_w=max(fwidth(rc_c),vec2(1e-4));
      float rc_fx=1.-smoothstep(.045-rc_w.x,.045+rc_w.x,min(rc_f.x,1.-rc_f.x)),rc_ft=1.-smoothstep(.03-rc_w.y,.03+rc_w.y,1.-rc_f.y),
        rc_sp=1.-smoothstep(.15-rc_w.y,.15+rc_w.y,rc_f.y),rc_g=(1.-rc_fx)*(1.-rc_ft)*(1.-rc_sp);
      diffuseColor.rgb*=mix(mix(vec3(.17,.18,.2),vec3(.075,.08,.09),rc_sp*(1.-rc_fx)),vec3(.02,.025,.03),rc_g);`)
    .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(.42,.05,rc_g);')
    .replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nmetalnessFactor=mix(.75,0.,rc_g);')
    .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
      {vec3 N=normal,P=-vViewPosition,q0=dFdx(P),q1=dFdy(P);vec2 s0=dFdx(rc_c),s1=dFdy(rc_c);vec3 q1p=cross(q1,N),q0p=cross(N,q0);float dt=dot(q0,q1p);
       dt=abs(dt)<1e-12?1e-12:dt;vec3 gU=(q1p*s0.x+q0p*s1.x)/dt,gV=(q1p*s0.y+q0p*s1.y)/dt,rd=normalize(P);
       vec3 d=vec3(dot(rd,gU)*.5,dot(rd,gV),min(dot(rd,N),-.02)/7.);d.x=abs(d.x)<1e-5?1e-5:d.x;d.y=abs(d.y)<1e-5?1e-5:d.y;
       vec2 rr=vec2(rc_c.x*.5,rc_c.y),id=floor(rr);vec3 p=vec3(fract(rr),0.);
       float hA=rcH(id),hB=rcH(id+17.3),hC=rcH(id+41.7),hF=rcH(vec2(id.y*.37,id.y+3.1)),hL=rcH(id+vec2(5.1,9.7));
       float tx=(step(0.,d.x)-p.x)/d.x,ty=(step(0.,d.y)-p.y)/d.y,tz=-1./d.z,t=min(tx,min(ty,tz));vec3 h=p+d*t;
       vec3 wall=mix(vec3(.62,.57,.5),vec3(.5,.55,.6),hB),c;
       if(t==tz)c=wall*(.78+.22*h.y);else if(t==tx)c=wall*.8*(.7+.3*h.y);
       else if(d.y<0.)c=mix(vec3(.3,.22,.16),vec3(.28,.29,.31),hC)*(.55+.45*(1.+h.z));
       else{vec2 lp=abs(vec2(h.x-.5,h.z+.5));c=vec3(.7)*((lp.x<.3&&lp.y<.16)?3.2:1.);}
       float fz=-.3-.4*hC,ft=fz/d.z;if(ft<t){vec3 fh=p+d*ft;float x0=.08+.3*hA,x1=x0+.3+.4*hB;if(fh.y<.32+.12*hA&&fh.x>x0&&fh.x<x1)c=vec3(.1,.095,.09)*(1.+2.*fh.y);}
       float lit=step(hL,.06+.34*hF)*(.55+.6*hB);vec3 lc=hA<.5?vec3(1.,.76,.52):hA<.82?vec3(1.,.92,.8):vec3(.76,.87,1.);
       vec3 E=c*(vec3(.075,.085,.1)+lit*lc*1.15);
       float bl=hC<.33?.2+.55*hB:0.;if(rc_f.y>1.-bl)E=(vec3(.06,.062,.065)+lit*lc*.55)*(.82+.18*step(.5,fract(rc_f.y*36.)));
       float far=clamp((max(rc_w.x,rc_w.y)-.12)*3.,0.,1.);E=mix(E,wall*.7*(vec3(.075,.085,.1)+lit*lc*1.1),far);
       float fr=pow(1.-clamp(dot(N,-rd),0.,1.),4.);totalEmissiveRadiance+=E*rc_g*(1.-fr*.85);}`)};
  m.customProgramCacheKey=()=>'shroom'+cs;return m}
let SMP_=null;function shMatsP(){if(SMP_)return SMP_;const B=shMatsB(),C=shConcTex(),P={};
  for(const k in B){const m=B[k];if(m.type==='MeshStandardMaterial'&&!m.transparent&&m.map){const c=m.clone();P[k]=shMacroHook(c)}else P[k]=m}
  for(const k of['conc','curb']){const c=P[k];c.map=C.map;c.normalMap=C.normalMap;c.roughnessMap=C.roughnessMap;c.normalScale=new THREE.Vector2(1.1,1.1);c.metalness=k==='conc'?.05:.3;c.roughness=1;c.color.setHex(k==='conc'?0x8a8a86:0x6a6e74)}
  P.room=shRoomMat(64);P.win=shRoomMat(16);return SMP_=P}
// cyber sky: night-blue gradient with stars and far tower silhouettes with lit windows
let SKY_OLD=null,SKY_CY=null;
function shSky(){if(SKY_CY)return SKY_CY;const W=2048,H=1024,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');
  const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#05080f');g.addColorStop(.32,'#101b2c');g.addColorStop(.47,'#2b3a4e');g.addColorStop(.5,'#44546a');g.addColorStop(.53,'#2a3442');g.addColorStop(1,'#0e141c');x.fillStyle=g;x.fillRect(0,0,W,H);
  for(let k=0;k<700;k++){const a=Math.random();x.fillStyle=`rgba(255,255,255,${.25+a*.7})`;x.fillRect(Math.random()*W,Math.random()*H*.42,a>.92?2:1,a>.92?2:1)}
  for(let L=0;L<3;L++){const base=H/2+2-L*2;for(let px=0;px<W;){const w=14+Math.random()*40,h=(20+Math.random()*(70-L*18))*(Math.random()<.12?2:1);x.fillStyle=['#1d2633','#161d28','#10161e'][L];x.fillRect(px,base-h,w,h);
      if(Math.random()<.5){x.fillRect(px+w/2-1,base-h-14,2,14)}x.fillStyle=L===2?'rgba(255,182,72,.85)':'rgba(111,243,255,.55)';for(let q=0;q<h*w/90;q++)x.fillRect(px+2+Math.random()*(w-4),base-h+3+Math.random()*(h-6),2,1.5);px+=w+Math.random()*6}}
  const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;SKY_CY=t;return t}
const HEMI=scene.children.find(o=>o.isHemisphereLight);
// the showroom lights and environment change every material's shader: compile them all at once now, not one by one mid-game
let WARMING=false;/* set while the loader compiles in the background itself */
function shWarm(){if(WARMING||BOOT.want&&BOOT.drawn[BOOT.want])return;/* (21c has done it all already) */try{renderer.compile(scene,camera)}catch(e){}}
// the night-city environment (sky, fog, lights, bloom) is shared by the showroom and open world 2: on while either of them is
const CYE=new Set();
function cyEnv(k,on){const was=CYE.size>0;if(on)CYE.add(k);else CYE.delete(k);const now=CYE.size>0;if(was===now)return;
  if(now){SKY_OLD={map:skyDome.material.map,fog:scene.fog.color.getHex(),dens:scene.fog.density,bg:scene.background.getHex(),hemi:HEMI?HEMI.intensity:0,sun:sun.intensity,sunc:sun.color.getHex(),exp:renderer.toneMappingExposure,env:scene.environment};
    skyDome.material.map=shSky();skyDome.material.needsUpdate=true;scene.fog.color.set(0x2b3a4e);scene.fog.density=.0011;scene.background.set(0x2b3a4e);if(HEMI)HEMI.intensity=.42;sun.intensity=1.7;sun.color.set(0xd9e4ff);renderer.toneMappingExposure=1.05;scene.environment=shEnv();BLOOM.on=(SET.q??1)>=2}
  else if(SKY_OLD){skyDome.material.map=SKY_OLD.map;skyDome.material.needsUpdate=true;scene.fog.color.set(SKY_OLD.fog);scene.fog.density=SKY_OLD.dens;scene.background.set(SKY_OLD.bg);if(HEMI)HEMI.intensity=SKY_OLD.hemi;sun.intensity=SKY_OLD.sun;sun.color.set(SKY_OLD.sunc);renderer.toneMappingExposure=SKY_OLD.exp;scene.environment=SKY_OLD.env;BLOOM.on=false}}
