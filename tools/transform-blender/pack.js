// node pack.js list.json steps.bin : the packing tfUnpack (src/19a2c-transform-unpack.js) reads, as {j, jn, h, d}; called by mkjs.py. A list entry of a track is
// [offset, samples] or [offset, samples, offset of the track it is the difference to]. The result is unpacked again and compared before it is given out
const fs=require('fs'),zl=require('zlib'),src=fs.readFileSync(__dirname+'/../../src/19a2c-transform-unpack.js','utf8');
const SH_INFL=(z,o)=>{o.set(zl.inflateRawSync(z));return o};const{tfUnpack,tfWalk}=new Function('SH_INFL',src+';return{tfUnpack,tfWalk}')(SH_INFL);
const O=JSON.parse(fs.readFileSync(process.argv[2])),b=fs.readFileSync(process.argv[3]),d=new Int16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),keep=JSON.stringify(O);
// the range coder
const out=[];let low=0,rg=2**32-1,cache=0,cs=1;const shift=()=>{if(low<0xFF000000||low>=2**32){const c=low>=2**32?1:0;for(let t=cache;cs--;t=255)out.push(t+c&255);cs=0;cache=low>>>24&255;low=low%2**32}cs++;low=(low%16777216)*256};const norm=()=>{while(rg<16777216){rg=rg*256;shift()}};
const RT=new Uint16Array(256).map((_,n)=>65536/Math.min(n+1.5,17)),RS=new Uint16Array(256).map((_,n)=>65536/Math.min(n+1.5,110)),cx=n=>[new Uint16Array(n).fill(32768),new Uint16Array(n).fill(32768),new Uint8Array(n)];
const bit=(C,i,v)=>{const a=C[0],B=C[1],p=Math.min(4080,Math.max(16,a[i]+B[i]>>>5)),m=(rg>>>12)*p,n=C[2][i];if(v){rg=m;a[i]+=(65535-a[i])*RT[n]>>>16;B[i]+=(65535-B[i])*RS[n]>>>16}else{low+=m;rg-=m;a[i]-=a[i]*RT[n]>>>16;B[i]-=B[i]*RS[n]>>>16}if(n<255)C[2][i]=n+1;norm();return v};
const raw=(v,n)=>{while(n--){rg=Math.floor(rg/2);if(!(v>>n&1))low+=rg;norm()}};// 1: below the middle
const Cz=cx(84),Cm=cx(12),Cn=cx(4),Cu=cx(1408),Cs=cx(40),Cb=cx(68),bl=x=>32-Math.clz32(x),L=[],at=new Map(),BY=new Map();
tfWalk(O,(p,k,W,t,c,path,end)=>{const x=p[k],id=x.join();if(at.has(id)){p[k]=-1-at.get(id);BY.set(t+c+path,L[at.get(id)]);return}
  const n=x[1],T={at:x[0],n,W};if(x[2]!==undefined&&BY.get(t+'A'+path).at!==x[2])throw Error('not the track of the first way: '+t+c+path);at.set(id,L.length);L.push(T);BY.set(t+c+path,T);p[k]=x[2]!==undefined?[n]:n;
  let g=/^g[2-5]$/.test(t)?BY.get('g1'+c+path):null;if(g&&g.W!==W)g=null;const sh=g&&end?g.n-n:0,cls=W===3?0:W===4?1:2,B=x[2]===undefined?0:1,G=g?new Int32Array(n):null;let pr=null,pz=0;
  for(let q=0;q<W;q++){const row=d.subarray(T.at+q*n,T.at+q*n+n),zr=row.every(v=>v===0)?1:0;bit(Cz,((cls*7+q)*2+B)*2+pz,zr);pz=zr;if(zr){pr=null;continue}
    if(g)for(let i=0;i<n;i++){const j=i+sh;G[i]=j>=0&&j<g.n?d[g.at+q*g.n+j]:0}
    const pd=(m,i)=>m===0?0:m===1?i>1?row[i-1]:0:m===2?G[i]:i>1?G[i]+Math.trunc((row[i-1]-G[i-1])*.75):G[i];let md=0,bc=1e9;for(let m=0;m<(g?4:2);m++){let c=0;for(let i=0;i<n;i++)c+=Math.log2(1+Math.abs(row[i]-pd(m,i)));if(c<bc){bc=c;md=m}}
    bit(Cm,(cls*2+B)*2+(g?1:0),md&1);if(g)bit(Cn,B*2+(md&1),md>>1);const R=new Int32Array(n);let r1=0,r2=0,r3=0;
    for(let i=0;i<n;i++){const f=i===0,c0=f?84+(q>=W-4?1:0):Math.min(11,bl(Math.abs(r1)*2+Math.abs(r2)+Math.abs(r3)))*7+(pr?Math.min(5,bl(Math.abs(pr[i])+(i+1<n?Math.abs(pr[i+1]):0))>>1):6),v=row[i]-pd(md,i),a=Math.abs(v),u=bl(a);
      if(u>16)throw Error('step too large');for(let e=0;e<16;e++)if(!bit(Cu,c0*16+e,u>e?1:0))break;
      if(u){bit(Cs,f?36+(q>=W-4?1:0):((Math.sign(r1)+1)*3+Math.sign(r2)+1)*4+(pr?Math.sign(pr[i])+1:3),v>0?1:0);if(u>1)bit(Cb,u*4+1,a>>u-2&1);if(u>2)bit(Cb,u*4+(a>>u-2),a>>u-3&1);if(u>3)raw(a&(1<<u-3)-1,u-3)}
      R[i]=v;r3=i>0?r2:0;r2=r1;r1=v}
    pr=R}});
for(let i=0;i<5;i++)shift();
const js=Buffer.from(JSON.stringify(O)),hn=L.reduce((a,T)=>a+T.n*T.W,0);
const jz=zl.deflateRawSync(js,{level:9});const z=Buffer.concat([jz,Buffer.from(out)]);
{const t=performance.now(),[P,r]=tfUnpack(new Uint8Array(z),jz.length,js.length,hn),ms=performance.now()-t;const Q=JSON.parse(keep);let bad=0,m=0;const A=[];tfWalk(Q,(p,k,W)=>A.push([p[k],W]));let i=0;tfWalk(P,(p,k,W)=>{const[x]=A[i++],y=p[k];if(x[1]!==y[1]||(x[2]===undefined)!==(y[2]===undefined))bad++;for(let e=0;e<x[1]*W;e++,m++)if(d[x[0]+e]!==r[y[0]+e])bad++;if(x[2]!==undefined)for(let e=0;e<x[1]*W;e++)if(d[x[2]+e]!==r[y[2]+e])bad++});
  if(bad||i!==A.length)throw Error('comes back wrong: '+bad);console.error('packed',z.length,'list',jz.length,'numbers',m,'same, unpacked in',Math.round(ms),'ms')}
process.stdout.write(JSON.stringify({j:jz.length,k:js.length,n:hn,d:z.toString('base64')}));
