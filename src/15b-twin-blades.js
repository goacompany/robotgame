// ---------- two blades, two cuts ----------
// Both arms carry a blade. A blow is felt once, but each blade is followed on its own way through the enemy: where and when it is nearest it throws its own
// stream of sparks along its own path. What dies of it is cut along both of those lines, into three pieces.
const TWIN={t:.17,far:2.3},_twA=new V3(),_twB=new V3(),_twC=new V3(),_twM=new V3();
// the blade of side q as it is posed now: from the back of the fist to the point
function twinEdge(F,q,o){const M=F.H.bn.el[q].matrixWorld;o.a.set(q*BAY.px,-1,0).applyMatrix4(M);o.b.set(q*BAY.px,BAY.tip,0).applyMatrix4(M);return o}
const twNew=()=>{const e=()=>({a:new V3(),b:new V3()});return{1:e(),'-1':e(),ok:false}};
// a blow has landed on T (sparkHit, damage): both blades still have to pass
function twinAdd(F,T,dir,amt){const P=F.P,q=()=>({m:1e9,done:false,c:new V3(),v:new V3()}),E={T,dir:{x:dir.x,z:dir.z},amt,t:0,n:0,go:null,at:T.P.pos,1:q(),'-1':q()};(F.twQ||(F.twQ=[])).push(E);
  // a thrust: both points go in at once, side by side
  if(P.mv==='heart'){const s=F.H.HSC,ts=T.H.HSC,rx=dir.z,rz=-dir.x;for(const k of[1,-1]){const p=E[k];p.c.set(T.P.pos.x+rx*k*.5*ts,P.pos.y+(3+.22*k)*s,T.P.pos.z+rz*k*.5*ts);p.v.set(-dir.x+rx*k*.55,.2,-dir.z+rz*k*.55);twinFire(F,E,k)}}return E}
function twinFire(F,E,k){const p=E[k],tp=E.at,ts=E.T.H.HSC,d=E.dir;p.done=true;E.n++;E.t1=E.t;
  if(p.m>1e8&&p.v.lengthSq()<1e-6){p.c.set(tp.x,tp.y+(k>0?3.4:2.4)*ts,tp.z);p.v.set(d.z*k,0,-d.x*k)}
  // on the near side of the body, as far out to the side as this blade is
  let lx=p.c.x-tp.x,lz=p.c.z-tp.z;const f=lx*d.x+lz*d.z;lx-=d.x*f;lz-=d.z*f;const l=Math.hypot(lx,lz),m=l>.7*ts?.7*ts/l:1,y=clamp((p.c.y-tp.y)/ts,.6,4.5),v=_twM.copy(p.v).normalize();
  meleeSparks(tp.x+lx*m-d.x*.75*ts,tp.y+y*ts,tp.z+lz*m-d.z*.75*ts,v.x-d.x*.35,v.y*.8+.1,v.z-d.z*.35,E.amt*1.1,true);
  if(E.n===2)try{clank(640,0,.05)}catch(e){}}
function twinTick(F,dt){const Q=F.twQ;if(!Q||!Q.length){if(F.twP)F.twP.ok=false;return}
  const N=F.twN||(F.twN=twNew()),O=F.twP||(F.twP=twNew());for(const k of[1,-1])twinEdge(F,k,N[k]);
  if(O.ok)for(const E of Q){const tp=E.at,ts=E.T.H.HSC,y0=tp.y+.6*ts,y1=tp.y+4.4*ts;E.t+=dt;
    for(const k of[1,-1]){const p=E[k];if(p.done)continue;let b=1e9;
      for(let i=1;i<=4;i++)for(let j=0;j<=4;j++){const u=i/4,w=j/4;_twA.lerpVectors(O[k].a,N[k].a,u);_twB.lerpVectors(O[k].b,N[k].b,u);_twC.lerpVectors(_twA,_twB,w);const e=Math.hypot(_twC.x-tp.x,_twC.z-tp.z,_twC.y-clamp(_twC.y,y0,y1));if(e<b)b=e;
        if(e<p.m-1e-4){p.m=e;p.c.copy(_twC);_twA.lerpVectors(O[k].a,O[k].b,w);_twB.lerpVectors(N[k].a,N[k].b,w);_twA.subVectors(_twB,_twA);if(_twA.lengthSq()>1e-6)p.v.copy(_twA)}}
      if(p.m<TWIN.far*ts&&b>p.m+.04||E.t>TWIN.t||E.n&&E.t>E.t1+.09)twinFire(F,E,k)}}
  for(let i=Q.length-1;i>=0;i--){const E=Q[i];if(E.n<2)continue;Q.splice(i,1);if(E.go)E.go()}
  F.twP=N;F.twN=O;N.ok=true}
// the two planes of the cuts (n, d: the side n points to) and the three pieces between them: [half spaces], the way it is pushed, -1 | 0 | 1
function twinPlanes(T,f,horiz,sd){const p=T.P.pos,s=T.H.HSC,V=(x,y,z,px,py,pz)=>{const n=new V3(x,y,z).normalize();return{n,d:n.x*px+n.y*py+n.z*pz}},neg=h=>({n:h.n.clone().negate(),d:-h.d});
  if(horiz){// one blade through the chest, the other through the waist, each a little steeper than the last (sd: the side they come from)
    const P=(y,k)=>V(f.z*sd*k,1,-f.x*sd*k,p.x,p.y+y*s,p.z),U=P(3.55,.1),L=P(2.2,.2);
    return[{h:[U],k:1,n:U.n},{h:[neg(U),L],k:0,n:U.n},{h:[neg(L)],k:-1,n:L.n}]}
  // both blades from above, one down through each shoulder, closing in towards the feet: two sides with an arm and a leg each, and the wedge between them
  const x=f.z,z=-f.x,R=V(x,-.2,z,p.x+x*.72*s,p.y+4.2*s,p.z+z*.72*s),B=V(-x,-.2,-z,p.x-x*.72*s,p.y+4.2*s,p.z-z*.72*s);
  return[{h:[R],k:1,n:new V3(x,0,z)},{h:[neg(R),neg(B)],k:0,n:new V3(x,0,z)},{h:[B],k:-1,n:new V3(x,0,z)}]}
const cutRide=d=>{for(const c of d.cut)c.plane.copy(c.local).applyMatrix4(d.grp.matrixWorld)};
