// Fetching files. U(): the address of a file in the version of the game this page belongs to, which saves the server one redirect per file.
const v=new URLSearchParams(location.search).get('v');
export const U=u=>v&&!/^(blob:|data:|https?:)/.test(u)&&!/[?&]v=/.test(u)?u+(u.includes('?')?'&':'?')+'v='+v:u;
// pull(): a file as an ArrayBuffer. .binz and .glbz are gzipped, see source/pack.py. on(bytes): called as it arrives
export async function pull(u,on){const q=await fetch(U(u));if(!q.ok)throw Error(u+' '+q.status);if(!/z$/.test(u)&&!on)return q.arrayBuffer();let n=0;
 if(!window.DecompressionStream||!window.TransformStream)return plain(q,u,on);let s=q.body;if(on)s=s.pipeThrough(new TransformStream({transform(b,c){on(n+=b.length);c.enqueue(b)}}));if(/z$/.test(u))s=s.pipeThrough(new DecompressionStream('gzip'));return new Response(s).arrayBuffer()}
// the same for browsers that can't unpack by themselves. old.js brings the unpacker along
async function plain(q,u,on){let b;if(q.body?.getReader){const r=q.body.getReader(),L=[];let n=0;for(;;){const{done,value}=await r.read();if(done)break;L.push(value);n+=value.length;on?.(n)}b=new Uint8Array(n);n=0;for(const x of L){b.set(x,n);n+=x.length}}else{b=new Uint8Array(await q.arrayBuffer());on?.(b.length)}if(/z$/.test(u)&&b[0]===31&&b[1]===139)b=window.GUNZIP(b);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}
// background work steps aside every few milliseconds, so the game keeps moving while the next room is being built
let t0=0;export const breathe=()=>{if(performance.now()-t0<6)return null;return new Promise(r=>setTimeout(()=>{t0=performance.now();r()},4))};
