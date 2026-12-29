// out/tow.* (export_game.py) -> src/08b3d-tow-mesh.js, same buffers as tools/mech-blender/pack.mjs
import fs from 'fs';import path from 'path';import zlib from 'zlib';import {fileURLToPath} from 'url';
const D=path.dirname(fileURLToPath(import.meta.url)),{MeshoptEncoder:E}=await import(path.join(D,'../showroom-blender/node_modules/meshoptimizer/index.js'));await E.ready;
const {H,C}=JSON.parse(fs.readFileSync(D+'/out/tow.json')),bin=fs.readFileSync(D+'/out/tow.bin'),bufs=[],T={};let off=0;const push=u=>{bufs.push(Buffer.from(u));const o=off;off+=u.byteLength;return[o,u.byteLength]};
for(const h of H){const cut=(a,n)=>new Uint8Array(bin.buffer.slice(bin.byteOffset+a,bin.byteOffset+a+n)),vb=cut(h.v,h.nv*12),I=new Uint32Array(cut(h.i,h.ni*4).buffer),[remap,nu]=E.reorderMesh(I,true,true),nv=new Uint8Array(nu*12);
  for(let i=0;i<remap.length;i++)if(remap[i]!==0xffffffff)nv.set(vb.subarray(i*12,i*12+12),remap[i]*12);
  T[h.n]=[h.s,nu,h.ni,push(E.encodeVertexBuffer(nv,nu,12)),push(E.encodeIndexBuffer(new Uint8Array(I.buffer),h.ni,4))]}
const all=Buffer.concat(bufs),z=zlib.deflateRawSync(all,{level:9}),c=`// ---------- the tow truck's panels (tools/tow-blender: export_game.py, pack_tow.mjs; do not edit) ----------
// 'part|material': [scale, vertices, indices, [vertex data], [index data]], right halves only; TOW_C: each part's zero point in the closed truck
const TOW_C=${JSON.stringify(C)};
const TOW_T=${JSON.stringify(T)},TOW_D={n:${all.length},d:"${z.toString('base64')}"};
`;fs.writeFileSync(D+'/../../src/08b3d-tow-mesh.js',c);console.log('src/08b3d-tow-mesh.js',c.length>>10,'KB');
