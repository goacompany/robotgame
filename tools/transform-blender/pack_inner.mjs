// out/inner.* -> src/19a2b-transform-inner.js (meshoptimizer-compressed buffers, deflated, base64); called by pack_inner.py
import fs from 'fs';import path from 'path';import zlib from 'zlib';import {fileURLToPath} from 'url';
const D=path.dirname(fileURLToPath(import.meta.url)),{MeshoptEncoder:E}=await import(path.join(D,'../showroom-blender/node_modules/meshoptimizer/index.js'));await E.ready;
const O=D+'/out/',H=JSON.parse(fs.readFileSync(O+'inner.json')),bin=fs.readFileSync(O+'inner.bin'),bufs=[],T={};let off=0;const push=u=>{bufs.push(Buffer.from(u));const o=off;off+=u.byteLength;return[o,u.byteLength]};
for(const h of H){const vb=new Uint8Array(bin.buffer.slice(bin.byteOffset+h.v,bin.byteOffset+h.v+h.nv*12)),I=new Uint32Array(bin.buffer.slice(bin.byteOffset+h.i,bin.byteOffset+h.i+h.ni*4)),out=new Uint32Array(h.ni),nv=new Uint8Array(h.nv*12);let base=0,at=0;
  for(const p of[I.slice(0,h.nf),I.slice(h.nf)]){const [remap,nu]=E.reorderMesh(p,true,true);for(let i=0;i<remap.length;i++){const r=remap[i];if(r!==0xffffffff)nv.set(vb.subarray(i*12,i*12+12),(base+r)*12)}for(let i=0;i<p.length;i++)out[at++]=p[i]+base;base+=nu}
  T[h.n]=[h.s,base,h.ni,h.nf,push(E.encodeVertexBuffer(nv.slice(0,base*12),base,12)),push(E.encodeIndexBuffer(new Uint8Array(out.buffer),h.ni,4))]}
const all=Buffer.concat(bufs),z=zlib.deflateRawSync(all,{level:9}),c=`// what is behind Chugo's panels while he changes shape, and how they are cut (tools/transform-blender: cuts.py, build_inner.py, pack_inner.py). Same format as 08b3-mech-mesh.js. Do not edit by hand
const TFIN_T=${JSON.stringify(T)},TFIN_D={n:${all.length},d:"${z.toString('base64')}"},TFCUT=${fs.readFileSync(O+'cuts.json','utf8')};
`;fs.writeFileSync(D+'/../../src/19a2b-transform-inner.js',c);console.log('19a2b-transform-inner.js',c.length>>10,'KB');
