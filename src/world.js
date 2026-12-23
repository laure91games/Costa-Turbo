// Circuito, relieve (precalculado con erosión), rocas escaneadas y olas
import * as THREE from 'three';
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,t)=>a+(b-a)*t;
export const sstep=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
export function rng(s){return()=>(s=(s*16807)%2147483647)/2147483647}
const CP=[[[-90,300],[90,312],[250,262],[338,120],[290,-20],[165,-78],[78,-180],[120,-312],[10,-410],[-140,-352],[-192,-215],[-130,-92],[-205,30],[-345,78],[-372,208],[-240,284]],
 [[-470,-70],[-415,45],[-398,165],[-432,276],[-580,318],[-712,262],[-752,110],[-712,-40],[-688,-180],[-738,-320],[-680,-440],[-560,-462],[-462,-385],[-430,-275],[-478,-170]],
 [[318,60],[322,180],[348,288],[430,346],[560,352],[682,300],[722,170],[708,30],[722,-100],[668,-218],[575,-252],[528,-175],[532,-85],[468,-32],[390,-28],[330,0]],
 [[-60,-480],[60,-440],[200,-395],[335,-372],[430,-292],[560,-272],[692,-312],[728,-430],[672,-562],[540,-592],[400,-602],[270,-680],[130,-712],[0,-690],[-82,-590]],
 [[-130,-92],[-200,22],[-262,46],[-345,58],[-418,40],[-474,-34],[-478,-140],[-440,-250],[-455,-390],[-400,-530],[-290,-562],[-192,-500],[-190,-400],[-272,-292],[-262,-228],[-172,-172]],
 [[-240,284],[-90,300],[90,312],[230,290],[330,286],[430,346],[565,352],[690,292],[722,120],[692,-60],[600,-205],[432,-300],[250,-372],[60,-425],[-80,-412],[-180,-385],[-250,-330],[-298,-262],[-400,-225],[-480,-120],[-478,-10],[-412,60],[-378,190],[-312,244]]];
// cada prueba lleva su recorrido, su tiempo y sus reglas: c cielo y mar, g puertas (con la salida), t0 segundos al salir, s semilla
export const PRUEBA=[
 {n:'Las calas',c:'amanecer',g:24,t0:30,oro:35,plata:18,s:77},
 {n:'Los islotes',c:'atardecer',g:24,t0:20,oro:40,plata:20,s:131},
 {n:'El levante',c:'temporal',g:19,t0:24,oro:38,plata:18,s:211},
 {n:'Mar abierto',c:'amanecer',g:24,t0:16,oro:44,plata:20,s:307},
 {n:'El laberinto',c:'atardecer',g:24,t0:14,oro:40,plata:20,s:409},
 {n:'La gran travesía',c:'temporal',g:31,t0:35,oro:45,plata:22,s:503}];
export const course={k:-1,N:640,x:[],z:[],tx:[],tz:[],len:0,gates:[]};
// cada recorrido se calcula una vez; al cambiar se rellenan las mismas listas, que usa todo el juego
const REC=CP.map(C=>{const cv=new THREE.CatmullRomCurve3(C.map(p=>new THREE.Vector3(p[0],0,p[1])),true,'centripetal'),o={x:[],z:[],tx:[],tz:[],gates:[],len:cv.getLength()};cv.arcLengthDivisions=2000;cv.updateArcLengths();const N=course.N;
 for(let i=0;i<N;i++){const p=cv.getPointAt(i/N),t=cv.getTangentAt(i/N);o.x.push(p.x);o.z.push(p.z);o.tx.push(t.x);o.tz.push(t.z)}
 const ng=15;for(let g=0;g<ng;g++){const i=Math.round(g/ng*N+30)%N;o.gates.push({i,x:o.x[i],z:o.z[i],tx:o.tx[i],tz:o.tz[i],w:g===0?15:10.5})}return o});
export function setCourse(k){const r=REC[k];course.k=k;course.len=r.len;for(const a of['x','z','tx','tz','gates'])course[a].splice(0,course[a].length,...r[a])}
setCourse(0);
export const lejos=(x,z)=>Math.min(...REC.map(r=>{let b=1e9;for(let i=0;i<course.N;i+=2)b=Math.min(b,Math.hypot(r.x[i]-x,r.z[i]-z));return b}));
export function nearest(x,z,hint=-1,span=40){let b=1e9,bi=0;const N=course.N;
 if(hint<0){for(let i=0;i<N;i++){const d=(course.x[i]-x)**2+(course.z[i]-z)**2;if(d<b){b=d;bi=i}}}
 else for(let k=-span;k<=span;k++){const i=(hint+k+N)%N,d=(course.x[i]-x)**2+(course.z[i]-z)**2;if(d<b){b=d;bi=i}}
 return [bi,Math.sqrt(b)]}
export const trackDist=(x,z)=>nearest(x,z)[1];
export const S=1844;
export const W={N:2048,M:1024};                       // T: terreno 2048², U: terreno+rocas 1024² (física y agua)
async function inflate(u8){return new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())}
function h16(b,n){const o=new Float32Array(n*n),K=532/65535,m=n*n;for(let j=0,k=0;j<n;j++){let a=0;for(let i=0;i<n;i++,k++){a=(a+(b[k]|b[m+k]<<8))&65535;o[k]=a*K-32}}return o}
export async function loadWorld(buf,meta){const A=meta.arr,get=async n=>{const[o,l,t,s]=A[n],r=await inflate(new Uint8Array(buf,o,l)),C={uint8:Uint8Array,uint16:Uint16Array,int16:Int16Array}[t];return C===Uint8Array?r:new C(r.buffer)};
 const[t,u,ao]=await Promise.all(['T','U','ao'].map(get));W.T=h16(t,W.N);{const f=await get('F'),n=A.F[3][1],h=h16(f,n);for(let i=0;i<h.length;i++)h[i]=(h[i]+32)*3-60;W.far={n,h,w:18000,z0:836,d:9000}}W.U=h16(u,W.M);W.ao=ao;W.rocks={};
 for(const n in meta.rocks){const m=meta.rocks[n],L=[];for(let l=0;l<3;l++){const[p,uv,a,ix]=await Promise.all(['p','u','a','i'].map(k=>get(n+l+k)));const g=new THREE.BufferGeometry(),P=new Float32Array(p.length);for(let i=0;i<p.length;i++)P[i]=p[i]*m.ps;
   g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2,true));g.setAttribute('ao',new THREE.BufferAttribute(a,1,true));g.setIndex(new THREE.BufferAttribute(ix,1));L.push(g)}
  W.rocks[n]={lod:L,r:m.r,m:m.m}}}
const samp=(H,n)=>(x,z)=>{const u=clamp((x/S+.5)*n-.5,0,n-1.001),v=clamp((z/S+.5)*n-.5,0,n-1.001),i=u|0,j=v|0,a=u-i,b=v-j,o=j*n+i;return (H[o]*(1-a)+H[o+1]*a)*(1-b)+(H[o+n]*(1-a)+H[o+n+1]*a)*b};
export const hAt=(x,z)=>samp(W.U,W.M)(x,z), tAt=(x,z)=>samp(W.T,W.N)(x,z);
export function slopeAt(x,z,e=2.5,h=hAt){return[(h(x+e,z)-h(x-e,z))/(2*e),(h(x,z+e)-h(x,z-e))/(2*e)]}
const c16=(()=>{const f=new Float32Array(1),i=new Int32Array(f.buffer);return v=>{f[0]=v;const x=i[0],s=x>>16&0x8000,e=(x>>23&255)-112,m=x&0x7fffff;if(e<=0)return s;if(e>30)return s|0x7bff;return s|e<<10|m>>13}})();
export function terrainTexture(){const n=W.N,H=W.T,d=new Uint16Array(n*n*4),q=S/n*2;for(let j=0,o=0;j<n;j++)for(let i=0;i<n;i++,o++){const l=H[i?o-1:o],r=H[i<n-1?o+1:o],u=H[j?o-n:o],v=H[j<n-1?o+n:o];d[o*4]=c16(H[o]);d[o*4+1]=c16((r-l)/q);d[o*4+2]=c16((v-u)/q);d[o*4+3]=c16(W.ao[(j>>1)*1024+(i>>1)]/255)}
 const t=new THREE.DataTexture(d,n,n,THREE.RGBAFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t}
export function bedTexture(){const n=W.M,d=new Uint16Array(n*n);for(let i=0;i<n*n;i++)d[i]=c16(W.U[i]);const t=new THREE.DataTexture(d,n,n,THREE.RedFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t}
// ---------- olas grandes (idénticas en CPU y GPU) ----------
export const NW=14;
export class Waves{
 constructor(){this.A=Array.from({length:NW},()=>new THREE.Vector4());this.B=Array.from({length:NW},()=>new THREE.Vector4());this.w=[];this.t=0;this.amp=1}
 set(amp,wind){this.amp=amp;const r=rng(4242);const L=[104,78,61,47,37,29.5,24,19.5,15.8,12.9,10.6,8.8,7.3,6.1],a=[.52,.50,.42,.33,.27,.22,.175,.14,.112,.088,.068,.053,.041,.032];
  this.w=L.map((l,i)=>{const th=wind+(r()+r()-1)*(i<3?.5:1.35),k=2*Math.PI/l,am=a[i]*amp;return{k,dx:Math.cos(th),dz:Math.sin(th),om:Math.sqrt(9.81*k),ph:r()*6.283,a:am,q:Math.min(.84,.62+.26*amp)}});this.update(this.t)}
 update(t){this.t=t;this.w.forEach((w,i)=>{const ph=(w.ph-w.om*t)%(2*Math.PI);w.p=ph;this.A[i].set(w.dx*w.k,w.dz*w.k,ph,w.a);this.B[i].set(w.dx*w.q*w.a,w.dz*w.q*w.a,w.k,w.q)})}
 expo(x,z){return .22+.78*sstep(0,11,-hAt(x,z))}
 // altura que nota un casco lanzado: corta las olas pequeñas en vez de copiarlas
 hull(x,z,sp){const E=this.expo(x,z);let X=x,Z=z,y=0;for(let it=0;it<3;it++){let sx=0,sz=0;y=0;for(const w of this.w){const th=w.k*(w.dx*X+w.dz*Z)+w.p,s=Math.sin(th);sx+=w.dx*w.q*w.a*s;sz+=w.dz*w.q*w.a*s;const q=w.k*sp*.125,f=1/(1+q*q*q*q);y+=w.a*f*Math.cos(th)}X=x+sx*E;Z=z+sz*E}return y*E}
 h(x,z){const E=this.expo(x,z);let X=x,Z=z,y=0;for(let it=0;it<3;it++){let sx=0,sz=0;y=0;for(const w of this.w){const th=w.k*(w.dx*X+w.dz*Z)+w.p,s=Math.sin(th);sx+=w.dx*w.q*w.a*s;sz+=w.dz*w.q*w.a*s;y+=w.a*Math.cos(th)}X=x+sx*E;Z=z+sz*E}return y*E}
}
