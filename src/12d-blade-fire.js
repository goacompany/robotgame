// ---------- fire on Gladion's blades (V470) ----------
// While his great blow lasts both blades burn: flames that run along the blade from the guard to the tip, and behind every cut a bow of fire that stays where the blade went,
// is eaten up by the noise and rises. All of one robot is one mesh, drawn in one call: per blade a strip along it (kind 0), the sheet it has swept (1) and flames standing over the way of its tip (2);
// one more strip is the wall of fire that runs out from the last blow (2 as well).
// The colours are those of the other fire (12b: FX_RAMP). Nothing is made during a fight.
const BF={N:34,M:12,L:.27,W:57,S:[],u:{tN:{value:null},uT:{value:0},uG:{value:0},uFg:null}};
// a noise that repeats: R broad, G fine
function bfNoise(){const n=128,d=new Uint8Array(n*n*4);for(let c=0;c<2;c++){const A=new Float32Array(n*n);let a=1,m=1e9,M=-1e9;for(let g=c?12:4;g<=(c?96:64);g*=2,a*=.55){const G=Math.round(g),H=new Float32Array(G*G).map(Math.random);for(let y=0;y<n;y++){const v=y*G/n,j=v|0,q=v-j,w=q*q*(3-2*q),j1=(j+1)%G;for(let x=0;x<n;x++){const u=x*G/n,i=u|0,p=u-i,k=p*p*(3-2*p),i1=(i+1)%G,t=H[j*G+i]*(1-k)+H[j*G+i1]*k,b=H[j1*G+i]*(1-k)+H[j1*G+i1]*k;A[y*n+x]+=a*(t*(1-w)+b*w)}}}
    for(const v of A){if(v<m)m=v;if(v>M)M=v}for(let i=0;i<n*n;i++)d[i*4+c]=255*(A[i]-m)/(M-m)}for(let i=0;i<n*n;i++)d[i*4+3]=255;
  const t=new THREE.DataTexture(d,n,n,THREE.RGBAFormat);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t}
function bfInit(){if(BF.S.length)return;BF.u.tN.value=bfNoise();BF.u.uFg=FX.u.uFg;const m=new THREE.ShaderMaterial({uniforms:BF.u,transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,side:THREE.DoubleSide,
    vertexShader:`#include <common>
#include <logdepthbuf_pars_vertex>
attribute vec4 aK;attribute float aW;varying vec2 vQ;varying vec4 vK;varying float vD,vW;void main(){vQ=uv;vK=aK;vW=aW;vec4 v=viewMatrix*vec4(position,1.);vD=-v.z;gl_Position=projectionMatrix*v;
#include <logdepthbuf_vertex>
}`,fragmentShader:`#include <logdepthbuf_pars_fragment>
uniform sampler2D tN;uniform float uT,uG;varying vec2 vQ;varying vec4 vK;varying float vD,vW;
${FX_FOG}${FX_RAMP.slice(FX_RAMP.indexOf('vec3 aces'))}vec3 ramp(float f){f*=smoothstep(-.02,.10,f);return vec3(f*5.,pow(f,1.95)*2.5,pow(f,3.1)*1.35);}
void main(){
#include <logdepthbuf_fragment>
float x=vQ.x,y=vQ.y,e=vK.y,f,cov=0.;
if(vK.x<.5){float n=texture2D(tN,vec2(x*.9-uT*1.9+vK.z,y*.22+vK.z*3.)).r,m=texture2D(tN,vec2(x*2.3-uT*3.1,y*.5+vK.z)).g,p=(.34+.66*smoothstep(0.,.45,x))*(1.-.8*smoothstep(.70,1.,x));
  float d=abs(y)/p+(n-.5)*1.7*(.35+.75*x)+(m-.5)*.5;f=1.-smoothstep(.05,1.,d);f=f*(.28+.5*m)+exp(-y*y*130.)*(1.-smoothstep(.76,.86,x))*.75;f*=smoothstep(0.,.05,x)*(1.-smoothstep(.9,1.,x))*(1.-smoothstep(.8,1.,abs(y)));cov=f*1.5;}
else if(vK.x<1.5){float n=texture2D(tN,vec2(vW*.16+vK.z,y*.55-uT*.25)).r,m=texture2D(tN,vec2(vW*.42-uT*.3,y*1.5+vK.z)).g,g=smoothstep(.0,.34,y)*(1.-smoothstep(.74,1.,y+(m-.5)*.34));
  f=g*(clamp(1.22-x*1.0-(1.-n)*(.75+x*1.2)-(1.-m)*(.25+.35*x),0.,1.)*mix(.30,.62,y)*(.45+.9*m)+smoothstep(.13,0.,x)*smoothstep(.2,.8,y)*(1.-smoothstep(.80,.93,y))*.55);f*=1.-smoothstep(.72,1.,x);cov=f*1.5;}
else{float n=texture2D(tN,vec2(vW*.2+vK.z,y*.4-uT*1.1)).r,m=texture2D(tN,vec2(vW*.6,y*.9-uT*1.9)).g,t=(.18+1.05*n)*(1.-.55*x);f=clamp((t-y)/max(t,.05),0.,1.);f=pow(f,1.3)*(.10+.55*m*m+.15*m)*smoothstep(0.,.1,y)*(1.-x*x);cov=f*1.4;}
f*=e;cov*=e;if(f<.006)discard;vec3 h=ramp(f);float al=clamp(max(cov,min(1.,f*3.2)),0.,1.);
if(uG>.5){gl_FragColor=vec4(h*.07,al);return;}
vec3 c=pow(aces(h/max(al,.02)),vec3(.4545));c=mix(uFg.rgb,c,mix(fogK(vD),1.,min(.8,f*2.)));gl_FragColor=vec4(c*al,al*(1.-.35*min(1.,f*1.5)));}`});
  for(let k=0;k<2;k++){const V=2*(BF.M*2+BF.N*5)+BF.W*2,g=new THREE.BufferGeometry(),ix=[],U=new Float32Array(V*2),K=new Float32Array(V*4);let v=0;
    for(let b=0;b<2;b++){const sd=.37*b+.53*k,strip=(n,r,kind,uv)=>{for(let i=0;i<n;i++)for(let j=0;j<r;j++){U.set(uv(i/(n-1),j),(v+i*r+j)*2);K.set([kind,0,sd,0],(v+i*r+j)*4);if(i<n-1&&j<r-1){const a=v+i*r+j;ix.push(a,a+1,a+r,a+1,a+r+1,a+r)}}v+=n*r};
      strip(BF.M,2,0,(x,j)=>[x,j?1:-1]);strip(BF.N,3,1,(x,j)=>[x,j/2]);strip(BF.N,2,2,(x,j)=>[x,j]);if(b)strip(BF.W,2,2,(x,j)=>[0,j])}
    g.setIndex(ix);for(const[n,a,w]of[['position',new Float32Array(V*3),3],['uv',U,2],['aK',K,4],['aW',new Float32Array(V),1]]){const q=new THREE.BufferAttribute(a,w);if(n!=='uv')q.setUsage(THREE.DynamicDrawUsage);g.setAttribute(n,q)}
    const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.renderOrder=4;o.layers.enable(1);o.visible=false;o.onBeforeRender=(r,s,c)=>{BF.u.uG.value=c.layers.mask===2?1:0;m.uniformsNeedUpdate=true};scene.add(o);BF.S.push({o,F:null,E:0,h:[[],[]],em:[0,0],wv:null})}}
const _bfA=new V3(),_bfB=new V3(),_bfC=new V3(),_bfD=new V3(),_bfE=new V3(),_bfT=new V3();
const bfPt=(F,q,k,o)=>F.H.bn.el[q].localToWorld(o.set(.25*q,-k,0));
// how much the blades burn, and how far up from the guard (0..1)
function bfHeat(F){const P=F.P;if(P.state!=='atkW'||P.mode!=='robot')return[0,1];const a=P.whA||0,W=WHL;return[ss(W.lit,W.lit+2,a)*(1-ss(W.off,W.off+5,a)),ss(W.lit,W.lit+5,a)*1.15]}
function bfTick(dt){if(!BF.S.length)return;
  for(const F of FIGHTERS)if(F.type==='speed'&&F.P.state==='atkW'&&!BF.S.some(S=>S.F===F)){const S=BF.S.find(S=>!S.F)||(F===FIGHTERS[0]?BF.S[0]:null);if(S){S.F=F;S.E=0;S.h=[[],[]];S.em=[0,0];S.wv=null}}
  BF.u.uT.value=(time*1)%50;const c=camera.position;
  for(const S of BF.S){const F=S.F;if(!F)continue;const H=F.H,s=H.HSC,[w,up]=bfHeat(F);S.E=w>S.E?w:Math.max(w,S.E-dt*5);if(S.E<=.01&&w<=0&&!S.wv||!H.root.visible||F.P.K<.5){S.F=null;S.o.visible=false;continue}
    S.o.visible=true;const A=S.o.geometry.attributes,X=A.position,K=A.aK,R=A.aW;let v=0;
    for(let b=0;b<2;b++){const q=b?-1:1,h=S.h[b];
      // ---- the blade itself ----
      const g=bfPt(F,q,.72,_bfA),t=bfPt(F,q,3.15,_bfB),l=h[0],tv=_bfT.set(0,0,0);if(l&&dt>1e-5)tv.copy(t).sub(l.z).divideScalar(Math.max(dt,.004));const sp=tv.length()/s;
      for(let i=0;i<BF.M;i++){const x=i/(BF.M-1);_bfC.lerpVectors(g,t,x);/* the flames hang back behind the blade and rise */_bfC.addScaledVector(tv,-.011*x*x).setY(_bfC.y+.16*s*x);
        _bfD.copy(t).sub(g).cross(_bfE.subVectors(c,_bfC)).normalize().multiplyScalar((.60+.14*Math.min(1,sp/40))*s);_bfE.normalize();_bfC.addScaledVector(_bfE,.16*s);
        const e=S.E*(1-ss(up-.15,up,x))*1.0;X.setXYZ(v,_bfC.x-_bfD.x,_bfC.y-_bfD.y,_bfC.z-_bfD.z);X.setXYZ(v+1,_bfC.x+_bfD.x,_bfC.y+_bfD.y,_bfC.z+_bfD.z);K.setY(v,e);K.setY(v+1,e);v+=2}
      // ---- where it has been ----
      if(dt>1e-5){const B=bfPt(F,q,2.62,new V3()),d=l?B.distanceTo(l.t):0;for(const p of h)p.g+=dt;h.unshift({a:bfPt(F,q,.85,new V3()),b:bfPt(F,q,3.35,new V3()),t:B,z:t.clone(),g:0,w:(l?l.w:0)+d/s,e:S.E*ss(13,34,l?d/s/dt:0)*(up>=1?1:0)});while(h.length>2&&h[h.length-2].g>BF.L)h.pop()}
      const n=h.length,at=(G,k,f,o)=>{const p0=h[Math.max(0,k-1)][f],p1=h[k][f],p2=h[k+1][f],p3=h[Math.min(n-1,k+2)][f],w=G;for(const z of['x','y','z'])o[z]=.5*(2*p1[z]+(p2[z]-p0[z])*w+(2*p0[z]-5*p1[z]+4*p2[z]-p3[z])*w*w+(3*p1[z]-p0[z]-3*p2[z]+p3[z])*w*w*w);return o};
      let k=0;const v1=v,v2=v+BF.N*3;for(let i=0;i<BF.N;i++){const x=i/(BF.N-1),G=x*BF.L;let e=0,pw=0;if(n>2){while(k<n-2&&h[k+1].g<G)k++;const p=h[k],r=h[k+1],u=clamp((G-p.g)/Math.max(1e-5,r.g-p.g),0,1);at(u,k,'a',_bfA);at(u,k,'b',_bfB);e=G>h[n-1].g+1e-3?0:p.e*(1-u)+r.e*u;pw=p.w*(1-u)+r.w*u}else{_bfA.copy(g);_bfB.copy(g)}
        const y=x*x*.8*s;_bfC.lerpVectors(_bfA,_bfB,.55+.03*x);const j=v1+i*3,m=v2+i*2;/* the old end opens outwards and goes up */_bfD.copy(_bfB).sub(_bfA);_bfB.addScaledVector(_bfD,.34*x);
        X.setXYZ(j,_bfA.x,_bfA.y+y*.6,_bfA.z);X.setXYZ(j+1,_bfC.x,_bfC.y+y*.8,_bfC.z);X.setXYZ(j+2,_bfB.x,_bfB.y+y,_bfB.z);const ht=(1.0+2.1*x)*s;_bfC.lerpVectors(_bfA,_bfB,.80);X.setXYZ(m,_bfC.x,_bfC.y-.22*s,_bfC.z);X.setXYZ(m+1,_bfC.x,_bfC.y+ht,_bfC.z);
        for(let z=0;z<3;z++){K.setY(j+z,e);R.setX(j+z,pw)}for(let z=0;z<2;z++){K.setY(m+z,e*.9);R.setX(m+z,pw)}}v=v2+BF.N*2;
      // ---- flames that come off it, flakes that go on glowing ----
      if(dt>1e-5&&l&&up>=1&&S.E>.4){const p=h[0],o=h[1],d=p.t.distanceTo(o.t)/s;S.em[b]+=d/(sp>25?1.0:.5)*(GOV.lv>=4?.5:GOV.lv>=2?.75:1)+dt*9;while(S.em[b]>1){S.em[b]--;const r=Math.random(),y=.35+.65*Math.random();_bfA.lerpVectors(o.a,p.a,r);_bfB.lerpVectors(o.b,p.b,r);_bfA.lerp(_bfB,y);const k=Math.min(1,sp/40);
          if(Math.random()<.34)fxAdd('boom',_bfA.x,_bfA.y,_bfA.z,s*fxR(.5,.9)*(1+.6*k),fxR(.22,.36),{v:[tv.x*.12,tv.y*.09+fxR(.5,2.2),tv.z*.12],e:1.05,a:.8,f:[3,14]});
          if(Math.random()<.8)fxSpark(_bfA.x,_bfA.y,_bfA.z,tv.x*fxR(.08,.4)+fxR(-2,2),tv.y*fxR(.05,.3)+fxR(.5,4),tv.z*fxR(.08,.4)+fxR(-2,2),fxR(.4,1.3),fxR(.02,.045),{g:fxR(2,9),d:1.4})}}}
    {const w=S.wv,T=.62;if(w)w.t+=dt;const on=w&&w.t<T,u=on?w.t/T:0,r0=on?w.s*(1.2+7.2*(1-(1-u)**2.4)):0,h0=on?w.s*(1.4+3.2*Math.sin(PI*Math.min(1,.18+u*.82))):0,e=on?1.25*(1-ss(.45,1,u)):0;if(w&&!on)S.wv=null;
      for(let i=0;i<BF.W;i++,v+=2){const a=i/(BF.W-1)*2*PI,g=on?Math.sin(a*3+w.q)*.5+Math.sin(a*5-w.q*2)*.3+Math.sin(a*8+w.q*3)*.2:0,r=r0*(1+.09*g),ht=h0*(1+.42*(on?Math.sin(a*4+w.q)*.5:0)+.3*g),x=on?w.x+Math.sin(a)*r:0,z=on?w.z+Math.cos(a)*r:0,y=on?w.y-.1:0;X.setXYZ(v,x,y,z);X.setXYZ(v+1,x+(on?Math.sin(a)*ht*.24:0),y+ht,z+(on?Math.cos(a)*ht*.24:0));const cx=camera.position.x-x,cz=camera.position.z-z,q=on?e*(.12+.88*ss(.05,.5,Math.abs(cx*Math.sin(a)+cz*Math.cos(a))/(Math.hypot(cx,cz)+.01))):0;/* seen along itself it would pile up into a hard line */K.setY(v,q);K.setY(v+1,q);R.setX(v,i/(BF.W-1)*25);R.setX(v+1,i/(BF.W-1)*25)}}
    X.needsUpdate=K.needsUpdate=R.needsUpdate=true;
    if(S.E>.3&&dt>0){const p=S.h[0][0],r=S.h[1][0];if(p&&r){_bfA.lerpVectors(p.t,r.t,.5);fxLight(_bfA.x,Math.max(_bfA.y,F.P.pos.y+1.5*s),_bfA.z,(1.5+.5*Math.sin(time*31)+.35*Math.sin(time*53))*S.E,.16,34,0xff7a24)}}}}
// ---- what it does to the place ----
// blade on blade: it lights
function bfLight(F,p,s){fxFlash(p.x,p.y,p.z,1.1*s,1,.14);fxSparks(p.x,p.y,p.z,0,.6,0,70,15,.9,.036);fxAdd('boom',p.x,p.y,p.z,1.15*s,.4,{e:1.3,v:[0,1.5,0],f:[2,18]});for(const q of[1,-1])for(let k=0;k<fxQ(4);k++){const c=Math.cos(F.P.face)*q,n=-Math.sin(F.P.face)*q,d=(k+1)*.55*s;fxAdd('boom',p.x+c*d,p.y-.1*k*s,p.z+n*d,s*(.72-.06*k),.34,{wait:.03*k,e:1.25,f:[2,18],v:[c*9,1.5,n*9]})}fxLight(p.x,p.y+.5,p.z,4.2,.35,50,0xff8030)}
// both blades into the road: the fire goes up before him and runs out to all sides, flames stand on the road a moment and go out
function bfBlast(F,x,y,z,s){const gy=groundAt(x,z,y+1),S=BF.S.find(S=>S.F===F);if(S)S.wv={x,y:gy,z,s,t:0,q:fxR(0,6)};fxFlash(x,gy+1.4*s,z,3.4*s,1,.2);fxLight(x,gy+2.6*s,z,9,.8,90,0xff7c28);
  // a column, and round its foot a heap of fire that runs out
  const a0=fxR(0,6.283);for(const[h,S,w,v,o]of[[1.6,4.6,0,3,0],[2.9,3.7,.02,7,1.3],[3.7,3.4,.04,9,-1.4],[5.1,3.0,.06,12,.9],[6.0,2.3,.08,15,-.6]])fxAdd('boom',x+Math.cos(a0+h)*o*s,gy+h*s,z+Math.sin(a0+h)*o*s,S*s,fxR(.75,1),{e:1.35,gy,v:[0,v,0],wait:w,f:[3,30]});
  for(const[n,r,w,S,v]of[[7,1.9,.02,2.3,14],[11,4.0,.08,2.0,15]])for(let k=0,N=fxQ(n);k<N;k++){const a=(k+fxR(-.3,.3))/N*6.283,c=Math.cos(a),q=Math.sin(a);fxAdd('boom',x+c*r*s,gy+.8*s,z+q*r*s,S*s*fxR(.85,1.2),fxR(.55,.8),{wait:w+fxR(0,.03),e:1.3,gy,v:[c*v,fxR(1,4),q*v],drag:3,f:[3,27]})}
  for(let k=0,N=fxQ(24);k<N;k++){const a=k*2.4,r=(1.4+5.6*Math.sqrt(k/N))*s,g=x+Math.cos(a)*r,h=z+Math.sin(a)*r;fxAdd('boom',g,groundAt(g,h,gy+1)+.55*s,h,s*fxR(.9,1.5)*(1.15-.06*r/s),fxR(.45,.7),{wait:.06+r/s*.03+fxR(0,.05),e:1.15,gy,f:[3,21],v:[Math.cos(a)*1.5,.6,Math.sin(a)*1.5]})}
  fxSparks(x,gy+.5,z,0,.9,0,170,28,1.1,.05);fxEmbers(x,gy+1.2*s,z,3.4*s,90,9);fxStones(x,gy,z,26,18,.2);fxStones(x,gy,z,12,11,.3);fxWave(x,gy+.1,z,7*s,.8);
  for(let k=0;k<fxQ(5);k++)fxSmoke(x+fxR(-1.6,1.6)*s,gy+fxR(.8,3)*s,z+fxR(-1.6,1.6)*s,s*fxR(1.1,1.7),fxR(.9,1.4),{wait:.35+.07*k,a:.3,c:[.2,.19,.18],up:3,gy})}
// whoever was in it burns for a moment (BFB: robot, till when)
const BFB=new Map();
function bfBurn(T,t){BFB.set(T,time+t)}
function bfBurnTick(dt){for(const[T,t]of BFB){if(time>t||!T.H.root.visible||T.P.mode!=='robot'||T.split){BFB.delete(T);continue}if(Math.random()>dt*22*Math.min(1,(t-time)*2+.25))continue;const B=T.H.bn,o=[B.chest,B.hips,B.waist,B.sh[1],B.sh[-1],B.th[1],B.th[-1]][Math.random()*7|0],s=T.H.HSC,p=o.localToWorld(_bfA.set(fxR(-.35,.35),fxR(-.3,.3),fxR(-.3,.35)));fxAdd('boom',p.x,p.y+.2*s,p.z,s*fxR(.5,.8),fxR(.28,.42),{e:1.05,f:[3,18],v:[T.P.vel.x*.92,T.P.vel.y*.9+fxR(1,2.5),T.P.vel.z*.92]});if(Math.random()<.5)fxEmbers(p.x,p.y,p.z,.3,1,3)}}
