import fs from 'fs'; import zlib from 'zlib'
globalThis.self = globalThis; 
const T = await import('./three.mjs')
await T.MeshoptDecoder.ready
const R='/Users/thibaut/Code/loop/one/'
const D=JSON.parse(fs.readFileSync(R+'robot.json')); let raw=fs.readFileSync(R+'robot.bin'); if(raw[0]===0x1f&&raw[1]===0x8b) raw=zlib.gunzipSync(raw)
const buf=new Uint8Array(raw)
const q=D.q, vb=new Uint8Array(D.nv*12), ib=new Uint8Array(D.ni*q.i)
T.MeshoptDecoder.decodeVertexBuffer(vb,D.nv,12,buf.subarray(0,D.ev)); T.MeshoptDecoder.decodeIndexBuffer(ib,D.ni,q.i,buf.subarray(D.ev,D.ev+D.ei))
const uv=new Uint16Array(vb.buffer), ix=q.i===2?new Uint16Array(ib.buffer):new Uint32Array(ib.buffer)
const V=new Float32Array(D.nv*3), N=new Float32Array(D.nv*3); let a=0,i0=0; const F=new Uint32Array(D.ni)
const i8=new Int8Array(vb.buffer)
for(const g of D.geo){const k=g.s/q.p; for(let i=a;i<a+g.nv;i++){for(let c=0;c<3;c++){V[i*3+c]=g.o[c]+uv[i*6+c]*k; N[i*3+c]=i8[i*12+8+c]/q.n}} for(let i=i0;i<i0+g.ni;i++)F[i]=ix[i]; g.v0=a;g.i0=i0;a+=g.nv;i0+=g.ni}
fs.writeFileSync('v.f32',Buffer.from(V.buffer));fs.writeFileSync('n.f32',Buffer.from(N.buffer));fs.writeFileSync('i.u32',Buffer.from(F.buffer));fs.writeFileSync('d.json',JSON.stringify(D))
console.log(a,i0)
