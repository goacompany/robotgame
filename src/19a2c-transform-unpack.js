// the tracks of the transformations come out of their packing here (tools/transform-blender/pack.js puts them in; every number comes back as it was).
// First the list of tracks (deflated), then the steps from sample to sample behind a range coder that learns how large the next one tends to be: from the
// steps before it, from the same moment in the channel before it, and for g2..g5 from the same track of g1, which moves nearly the same way
function tfUnpack(z,jz,jn,hn){const O=JSON.parse(new TextDecoder().decode(SH_INFL(z.subarray(0,jz),new Uint8Array(jn)))),r=new Int16Array(hn);
  let at=jz,rg=-1>>>0,cd=0,w=0;for(let i=0;i<5;i++)cd=(cd<<8|z[at++])>>>0;
  const RT=new Uint16Array(256).map((_,n)=>65536/Math.min(n+1.5,17)),RS=new Uint16Array(256).map((_,n)=>65536/Math.min(n+1.5,110)),a=new Uint16Array(1616).fill(32768),b=new Uint16Array(1616).fill(32768),N=new Uint8Array(1616);
  const norm=()=>{while(rg<16777216){cd=(cd<<8|z[at++])>>>0;rg=rg*256>>>0}};
  const bit=i=>{let p=a[i]+b[i]>>>5;p=p<16?16:p>4080?4080:p;const m=(rg>>>12)*p,n=N[i];let v;if(cd<m){rg=m;v=1;a[i]+=(65535-a[i])*RT[n]>>>16;b[i]+=(65535-b[i])*RS[n]>>>16}else{cd=cd-m>>>0;rg=rg-m>>>0;v=0;a[i]-=a[i]*RT[n]>>>16;b[i]-=b[i]*RS[n]>>>16}if(n<255)N[i]=n+1;if(rg<16777216)norm();return v};
  const raw=n=>{let v=0;while(n--){rg>>>=1;v<<=1;if(cd<rg)v|=1;else cd=cd-rg>>>0;if(rg<16777216)norm()}return v};
  const bl=x=>32-Math.clz32(x),L=[],BY=new Map();
  const track=(p,k,W,t,c,path,end)=>{const x=p[k];if(x<0){const T=L[-1-x];BY.set(t+c+path,T);p[k]=T.r===undefined?[T.at,T.n]:[T.at,T.n,T.r];return}
    const n=x.length?x[0]:x,T={at:w,n,W,r:x.length?BY.get(t+'A'+path).at:undefined};L.push(T);BY.set(t+c+path,T);w+=n*W;p[k]=T.r===undefined?[T.at,n]:[T.at,n,T.r];
    let g=/^g[2-5]$/.test(t)?BY.get('g1'+c+path):null;if(g&&g.W!==W)g=null;const sh=g&&end?g.n-n:0,cls=W===3?0:W===4?1:2,B=T.r===undefined?0:1,G=g?new Int32Array(n):null;let pr=null,pz=0;
    for(let q=0;q<W;q++){const o=T.at+q*n,zr=bit(1408+((cls*7+q)*2+B)*2+pz);pz=zr;if(zr){pr=null;continue}
      if(g)for(let i=0;i<n;i++){const j=i+sh;G[i]=j>=0&&j<g.n?r[g.at+q*g.n+j]:0}
      const lo=bit(1492+(cls*2+B)*2+(g?1:0)),md=lo+(g?2*bit(1504+B*2+lo):0),R=new Int32Array(n);let r1=0,r2=0,r3=0;
      for(let i=0;i<n;i++){const f=i===0;let c0=84+(q>=W-4?1:0);if(!f){const e=bl(Math.abs(r1)*2+Math.abs(r2)+Math.abs(r3));c0=(e>11?11:e)*7;if(pr){const e=bl(Math.abs(pr[i])+(i+1<n?Math.abs(pr[i+1]):0))>>1;c0+=e>5?5:e}else c0+=6}c0*=16;
        let u=0;while(u<16&&bit(c0+u))u++;let v=0;
        if(u){const s=bit(1508+(f?36+(q>=W-4?1:0):((Math.sign(r1)+1)*3+Math.sign(r2)+1)*4+(pr?Math.sign(pr[i])+1:3)));v=1;if(u>1)v=2+bit(1548+u*4+1);if(u>2)v=v*2+bit(1548+u*4+v);if(u>3)v=v<<u-3|raw(u-3);if(!s)v=-v}
        R[i]=v;r3=i>0?r2:0;r2=r1;r1=v;r[o+i]=v+(md===0?0:md===1?i>1?r[o+i-1]:0:md===2?G[i]:i>1?G[i]+Math.trunc((r[o+i-1]-G[i-1])*.75):G[i])}
      pr=R}};
  tfWalk(O,track);return[O,r]}
function tfWalk(O,f){for(const t in O)for(const c in O[t]){const D=O[t][c];for(const k in D.bones)f(D.bones,k,/^(hips|neck|sh.|truck|cab|rear)$/.test(k)?7:4,t,c,'*'+k,false);
  for(const k in D.parts)for(const q of['A','B','cA','cB'])if(D.parts[k][q]!==undefined)f(D.parts[k],q,q[1]?3:7,t,c,k+'|'+q,q.endsWith('B'));if(D.c)for(const k in D.c)f(D.c,k,3,t,c,'c'+k,false);if(D.f)f(D,'f',7,t,c,'f',false)}}
