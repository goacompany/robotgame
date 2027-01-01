// ---------- fire on Gladion's blades (V471) ----------
// While his great blow lasts both blades burn. Behind a blade hangs the gas it leaves where it went: a sheet from the guard to the tip, half a second long, a second after the last cut, whose streaks were solved
// in 3D (FXW_IMG, tools/fx-blender/wake.py: four ages of the same fire). In a cut it is a bow with pointed ends, a thin white-hot line where the tip ran, torn open from behind and gone; while the
// blade stands still flames go up from the steel. All of one robot is one mesh in one call: per blade the glowing steel (kind 0), the flames on it (3), the sheet (1) and a bow round the way of the
// tip that turns to the eye (2), so a cut seen edge-on is still there. Nothing is made during a fight.
const BF={N:120,R:6,M:10,L:.52,LS:.24,LE:1.05,S:[],u:{tW:{value:null},uT:{value:0},uG:{value:0},uFg:null}};
const bfX=x=>x*(.28+.72*x);// more of them where it is young
function bfTex(){const t=new THREE.Texture();t.wrapS=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.anisotropy=4;if(!HAS_DOM)return t;const u=txU8(FXW_IMG);let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));
  const im=new Image();im.onload=()=>{t.image=im;t.needsUpdate=true;try{renderer.initTexture(t)}catch(e){}/* on the card before the first fight */};im.src='data:image/webp;base64,'+btoa(s);return t}
function bfInit(){if(BF.S.length)return;BF.u.tW.value=bfTex();BF.u.uFg=FX.u.uFg;const m=new THREE.ShaderMaterial({uniforms:BF.u,transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,side:THREE.DoubleSide,
    vertexShader:`#include <common>
#include <logdepthbuf_pars_vertex>
attribute vec4 aK;attribute float aW;varying vec2 vQ;varying vec4 vK;varying float vD,vW;void main(){vQ=uv;vK=aK;vW=aW;vec4 v=viewMatrix*vec4(position,1.);vD=-v.z;gl_Position=projectionMatrix*v;
#include <logdepthbuf_vertex>
}`,
    // vQ: x age 0..1 (strip: guard to tip), y across; vK: kind, how much it burns, how much of a cut it is, seed; vW: way the blade has gone
    fragmentShader:`#include <logdepthbuf_pars_fragment>
uniform sampler2D tW;uniform float uT,uG;varying vec2 vQ;varying vec4 vK;varying float vD,vW;
${FX_FOG}
// y: 0 guard, 1 tip; g: 0..3 age
float fire(float u,float y,float g){y=clamp(y,0.,1.);g=clamp(g,0.,2.999);float i=floor(g),v=.80-.712*y;vec2 a=dFdx(vec2(u,v*.25)),b=dFdy(vec2(u,v*.25));float p=texture2DGradEXT(tW,vec2(u,1.-(v+i)*.25),a,b).r,q=texture2DGradEXT(tW,vec2(u,1.-(v+i+1.)*.25),a,b).r;p=mix(p,q,g-i);return p*p;}
// from dark red over orange to nearly white
vec3 hue(float f){f=min(f,1.15);return vec3(.42+.58*smoothstep(0.,.20,f),clamp(pow(f,1.02)*1.05,0.,1.),clamp(pow(f,2.7)*.84,0.,1.));}
void main(){
#include <logdepthbuf_fragment>
float x=vQ.x,y=vQ.y,e=vK.y,c=vK.z,f,cov;
if(vK.x<.5){float d=y*y;f=(exp(-d*7.)*(.36+.55*c)+exp(-d*40.)*.30)*smoothstep(0.,.06,x)*(1.-smoothstep(.84,1.,x))*(.85+.3*fire(vK.w+x*.3-uT*2.1,.6,.5));cov=f*1.1;}
// flames that stand on the steel: the same fire, its streaks upright, running up
else if(vK.x>2.5){float n=fire(y*.085-uT*.62+vK.w,.16+.66*x,.8+1.8*y),k=(.45+.55*smoothstep(0.,.35,x))*(1.-.65*smoothstep(.55,1.,x));f=max(0.,n*1.25-y*y/k*1.1)*smoothstep(0.,.05,x)*(1.-smoothstep(.93,1.,x))*(1.-smoothstep(.75,1.,y))*.95;cov=f*1.1;}
else if(vK.x<1.5){float a=min(1.,x*mix(1.9,1.,c)),n=fire(vW*.058+vK.w,y,a*3.2),lo=mix(.30,.10,c)+.72*pow(a,.75);
  // torn from behind: what burns least goes out first
  f=max(0.,n-.55*a*a)*(1.25-.95*a)*smoothstep(lo-.16,lo+.30,y)*(1.-smoothstep(.93,1.,y));f*=mix(.70,1.55,c)*(1.-smoothstep(.70,1.,a))*smoothstep(0.,.03,x);
  f+=c*exp(-pow((y-.868)/.018,2.))*smoothstep(0.,.05,x)*pow(max(0.,1.-a*1.35),1.5)*1.05;cov=f*1.15;}
else{float a=x,d=abs(y),w=pow(max(0.,1.-a),.55)*smoothstep(0.,.10,x),n=fire(vW*.050+vK.w+.37,.56+.34*y/max(w,.2),a*2.6);f=max(0.,n-.35*a)*(1.-smoothstep(w*.45,w,d))*(1.35-1.*a)*1.05*c;cov=f*1.1;}
f*=e;cov*=e;if(f<.004)discard;vec3 h=hue(f);float al=clamp(max(cov,f*1.7),0.,1.);
if(uG>.5){gl_FragColor=vec4(h*h*f*.6,al);return;}
h=mix(uFg.rgb,h,mix(fogK(vD),1.,min(.8,f*2.)));gl_FragColor=vec4(h*al,al*(1.-.45*min(1.,f)));}`,extensions:{derivatives:true,shaderTextureLOD:true}});
  for(let k=0;k<2;k++){const V=2*(BF.M*4+BF.N*(BF.R+2)),g=new THREE.BufferGeometry(),ix=[],U=new Float32Array(V*2),K=new Float32Array(V*4);let v=0;
    for(let b=0;b<2;b++){const sd=.37*b+.53*k,strip=(n,kind,uv,r=2)=>{for(let i=0;i<n;i++)for(let j=0;j<r;j++){U.set(uv(i/(n-1),j),(v+i*r+j)*2);K.set([kind,0,0,sd],(v+i*r+j)*4);if(i<n-1&&j<r-1){const a=v+i*r+j;ix.push(a,a+1,a+r,a+1,a+r+1,a+r)}}v+=n*r};
      strip(BF.M,0,(x,j)=>[x,j?1:-1]);strip(BF.M,3,(x,j)=>[x,j]);strip(BF.N,1,(x,j)=>[bfX(x),j/(BF.R-1)],BF.R/* rows: a blade that also runs along itself skews the sheet */);strip(BF.N,2,(x,j)=>[bfX(x),j?1:-1])}
    g.setIndex(ix);for(const[n,a,w]of[['position',new Float32Array(V*3),3],['uv',U,2],['aK',K,4],['aW',new Float32Array(V),1]]){const q=new THREE.BufferAttribute(a,w);if(n!=='uv')q.setUsage(THREE.DynamicDrawUsage);g.setAttribute(n,q)}
    const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.renderOrder=4;o.layers.enable(1);o.visible=false;o.onBeforeRender=(r,s,c)=>{BF.u.uG.value=c.layers.mask===2?1:0;m.uniformsNeedUpdate=true};scene.add(o);BF.S.push({o,F:null,E:0,h:[[],[]],em:[0,0]})}}
const _bfA=new V3(),_bfB=new V3(),_bfC=new V3(),_bfD=new V3(),_bfE=new V3(),_bfT=new V3();
const bfPt=(F,q,k,o)=>F.H.bn.el[q].localToWorld(o.set(.25*q,-k,0));
// how much the blades burn (they do from the first moment on) and how much of a cut it is just now
function bfHeat(F){const P=F.P;if(P.state!=='atkW'||P.mode!=='robot')return[0,0];const a=P.whA||0,W=WHL;let c=0;for(const[u,v,k]of W.cut)c=Math.max(c,k*ss(u-1.5,u,a)*(1-ss(v,v+1.5,a)));return[ss(-1,3,a)*(1-ss(W.off,W.off+7,a)),c]}
function bfTick(dt){if(!BF.S.length)return;
  for(const F of FIGHTERS)if(F.type==='speed'&&F.P.state==='atkW'&&!BF.S.some(S=>S.F===F)){const S=BF.S.find(S=>!S.F)||(F===FIGHTERS[0]?BF.S[0]:null);if(S){S.F=F;S.E=0;S.h=[[],[]];S.em=[0,0]}}
  BF.u.uT.value=(time*1)%50;const c=camera.position;
  for(const S of BF.S){const F=S.F;if(!F)continue;const H=F.H,s=H.HSC,[w,c1]=bfHeat(F),cut=Math.min(1,c1),ex=S.x=Math.max(c1-1,0,(S.x||0)-dt*5);/* the last one reaches farther */S.E=w>S.E?w:Math.max(w,S.E-dt*3);if(S.E<=.01&&w<=0||!H.root.visible||F.P.K<.5){S.F=null;S.o.visible=false;continue}
    S.o.visible=true;const A=S.o.geometry.attributes,X=A.position,K=A.aK,R=A.aW,sp0=F.P.whA>=WHL.sp[0]&&F.P.whA<=WHL.sp[1];S.L=S.L===undefined?BF.L:lerp(S.L,sp0?BF.LS:F.P.whA>104?BF.LE:BF.L,1-Math.exp(-10*dt));const LT=S.L;let v=0;
    for(let b=0;b<2;b++){const q=b?-1:1,h=S.h[b],g=bfPt(F,q,.74,_bfA),t=bfPt(F,q,3.2,_bfB),l=h[0],tv=_bfT.set(0,0,0);if(l&&dt>1e-5)tv.copy(t).sub(l.z).divideScalar(Math.max(dt,.004));const sp=tv.length()/s;
      // ---- the steel, and the flames on it: they go up and hang back behind the blade ----
      _bfT.multiplyScalar(-.022);if(_bfT.length()>1.1*s)_bfT.setLength(1.1*s);_bfT.y+=1.05*s*(1-.55*Math.min(1,sp/40));
      for(let i=0;i<BF.M;i++){const x=i/(BF.M-1),f=v+BF.M*2;_bfC.lerpVectors(g,t,x);_bfD.copy(t).sub(g).cross(_bfE.subVectors(c,_bfC)).normalize().multiplyScalar(.19*s);_bfE.normalize();_bfC.addScaledVector(_bfE,.14*s);
        X.setXYZ(v,_bfC.x-_bfD.x,_bfC.y-_bfD.y,_bfC.z-_bfD.z);X.setXYZ(v+1,_bfC.x+_bfD.x,_bfC.y+_bfD.y,_bfC.z+_bfD.z);X.setXYZ(f,_bfC.x-_bfT.x*.08,_bfC.y-_bfT.y*.08,_bfC.z-_bfT.z*.08);X.setXYZ(f+1,_bfC.x+_bfT.x,_bfC.y+_bfT.y,_bfC.z+_bfT.z);
        for(const j of[v,v+1,f,f+1]){K.setY(j,S.E);K.setZ(j,cut)}v+=2}v+=BF.M*2;
      // ---- where it has been: the gas stays there and goes up ----
      if(dt>1e-5){const up=2.3*s*dt,z=t.clone();const q9=F.P.whA>104?Math.exp(-8*dt):1;for(const p of h){p.g+=dt;if(p.o)p.e*=q9;/* the fire of the cuts before goes out when the last one comes */const k=.35+Math.min(1,p.g*6);p.a.y+=up*k;p.b.y+=up*k;p.t.y+=up*k}const d=l?Math.hypot(t.distanceTo(l.z),up)/s:0,cw=cut*ss(16,34,sp);h.unshift({a:bfPt(F,q,.9,new V3()),b:bfPt(F,q,4.35+.8*ex,new V3()),t:bfPt(F,q,3.45+.5*ex,new V3()),z,g:0,w:(l?l.w:0)+d,e:S.E*ss(6,18,sp),c:cw,o:F.P.whA<104});while(h.length>2&&h[h.length-2].g>LT)h.pop()}
      const n=h.length,at=(w,k,f,o)=>{const H0=h[Math.max(0,k-1)],H1=h[k],H2=h[k+1],H3=h[Math.min(n-1,k+2)],q=H2.g-H1.g,a=q/Math.max(1e-5,H2.g-H0.g),b=q/Math.max(1e-5,H3.g-H1.g),p0=H0[f],p1=H1[f],p2=H2[f],p3=H3[f],w2=w*w,w3=w2*w,c1=3*w2-2*w3,c2=(w3-2*w2+w)*a,c3=(w3-w2)*b;/* the frames are not equally long (a blow holds the time) */for(const z of['x','y','z'])o[z]=p1[z]*(1-c1)+p2[z]*c1+(p2[z]-p0[z])*c2+(p3[z]-p1[z])*c3;return o};
      let k=0;const v1=v,v2=v+BF.N*BF.R;for(let i=0;i<BF.N;i++){const x=bfX(i/(BF.N-1)),G=x*LT;let e=0,cw=0,pw=0;if(n>2){while(k<n-2&&h[k+1].g<G)k++;const p=h[k],r=h[k+1],u=clamp((G-p.g)/Math.max(1e-5,r.g-p.g),0,1);at(u,k,'a',_bfA);at(u,k,'b',_bfB);at(u,k,'t',_bfC);e=G>h[n-1].g+1e-3?0:p.e*(1-u)+r.e*u;cw=p.c*(1-u)+r.c*u;pw=p.w*(1-u)+r.w*u;_bfD.subVectors(p.t,r.t)}else{_bfA.copy(g);_bfB.copy(g);_bfC.copy(g);_bfD.set(1,0,0)}
        const j=v1+i*BF.R,m=v2+i*2;/* seen along itself a sheet would be a hard line: there it gets thin */_bfE.subVectors(_bfB,_bfA);_bfT.crossVectors(_bfE,_bfD).normalize();const fl=ss(.03,.22,Math.abs(_bfT.dot(_bfE.subVectors(c,_bfC).normalize())));
        for(let z=0;z<BF.R;z++){const y=z/(BF.R-1);X.setXYZ(j+z,_bfA.x+(_bfB.x-_bfA.x)*y,_bfA.y+(_bfB.y-_bfA.y)*y,_bfA.z+(_bfB.z-_bfA.z)*y);K.setY(j+z,e*fl);K.setZ(j+z,cw);R.setX(j+z,pw)}
        _bfD.normalize().cross(_bfE);const sn=_bfD.length(),bw=ss(.12,.6,sn);_bfD.multiplyScalar(.72*s*(.3+.7*bw)/Math.max(sn,1e-4));X.setXYZ(m,_bfC.x-_bfD.x,_bfC.y-_bfD.y,_bfC.z-_bfD.z);X.setXYZ(m+1,_bfC.x+_bfD.x,_bfC.y+_bfD.y,_bfC.z+_bfD.z);
        for(let z=0;z<2;z++){K.setY(m+z,e*bw*(1-.6*Math.min(1,ex)));K.setZ(m+z,cw);R.setX(m+z,pw)}}v=v2+BF.N*2;
      // ---- a few glowing flakes that the tip throws off and that go on along its way ----
      if(dt>1e-5&&l&&S.E>.4){const p=h[0],o=h[1];S.em[b]+=(cut*20*Math.min(1,sp/40)+4)*dt*(GOV.lv>=2?.6:1);while(S.em[b]>1){S.em[b]--;_bfA.lerpVectors(o.t,p.t,Math.random());fxSpark(_bfA.x,_bfA.y+fxR(-.2,.2)*s,_bfA.z,tv.x*0+(p.z.x-o.z.x)/dt*fxR(.06,.25)+fxR(-1.5,1.5),(p.z.y-o.z.y)/dt*fxR(.05,.2)+fxR(.5,3),(p.z.z-o.z.z)/dt*fxR(.06,.25)+fxR(-1.5,1.5),fxR(.35,.9),fxR(.014,.028),{g:fxR(.5,4),d:1.6})}}}
    X.needsUpdate=K.needsUpdate=R.needsUpdate=true;
    if(S.E>.3&&dt>0){const p=S.h[0][0],r=S.h[1][0];if(p&&r){_bfA.lerpVectors(p.t,r.t,.5);fxLight(_bfA.x,Math.max(_bfA.y,F.P.pos.y+1.5*s),_bfA.z,(1.9+3.2*cut+.25*Math.sin(time*31)+.2*Math.sin(time*53))*S.E,.16,40,0xff8a3a)}}}}
// ---- where a burning blade goes through metal: a short hard flash and its light; a narrow jet of metal where the edge really is (15b finds it), a few drops that fall ----
function bfCut(x,y,z,s,big){fxFlash(x,y,z,(big?1.2:.62)*s,.9,big?.12:.08);fxLight(x,y+.4,z,big?6:3.4,big?.28:.16,big?60:40,0xff9a50)}
function bfSpray(E,p,v){if(E.hot)return;E.hot=1;const big=E.amt>150,s=E.T.H.HSC,V=E.T.P.hp>0?E.T.P.vel:_bfE.set(0,0,0),bx=V.x*.8,bz=V.z*.8,gy=groundAt(p.x,p.z,p.y+1);
  for(let k=0;k<(big?3:1);k++){const D=[v.x-E.dir.x*.25+fxR(-.14,.14),v.y*.6+.10+.14*k,v.z-E.dir.z*.25+fxR(-.14,.14)],l=Math.hypot(...D)||1,m=(big?2.1:1.15)*s*(1-.15*k);for(let i=0;i<3;i++)D[i]/=l;fxAdd('cut',p.x+D[0]*m*.95,p.y+D[1]*m*.95,p.z+D[2]*m*.95,m,.22+.05*k,{v:[bx,0,bz],drag:1.5,dir:D,e:1.05,f:[2,15],wait:.03*k})}
  fxSparks(p.x,p.y,p.z,v.x-E.dir.x*.3,v.y*.6+.15,v.z-E.dir.z*.3,big?40:9,21,.3,.026,bx,bz);for(let k=fxQ(big?10:2);k>0;k--)fxSpark(p.x,p.y,p.z,bx*.6+v.x*fxR(1,8)+fxR(-4,4),fxR(2,8),bz*.6+v.z*fxR(1,8)+fxR(-4,4),fxR(.8,1.6),fxR(.03,.055),{gy,g:22,d:.3})}
// whoever was cut open last goes on glowing for a moment (BFB: robot, till when)
const BFB=new Map();
function bfBurn(T,t){BFB.set(T,time+t)}
function bfBurnTick(dt){whFall(dt);for(const[T,t]of BFB){if(time>t||!T.H.root.visible||T.P.mode!=='robot'||T.split){BFB.delete(T);continue}if(Math.random()>dt*26*Math.min(1,(t-time)*1.5+.1))continue;const B=T.H.bn,o=[B.chest,B.hips,B.waist,B.sh[1],B.sh[-1]][Math.random()*5|0],s=T.H.HSC,p=o.localToWorld(_bfA.set(fxR(-.35,.35),fxR(-.3,.3),fxR(-.3,.35)));fxEmbers(p.x,p.y+.2*s,p.z,.3,2,4);if(Math.random()<.3)fxWhite(p.x,p.y+.3*s,p.z,s*fxR(.4,.7),fxR(.7,1.1),{v:[T.P.vel.x*.5,1.4,T.P.vel.z*.5],a:.22})}}
