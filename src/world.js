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
 [[-240,284],[-90,300],[90,312],[230,290],[330,286],[430,346],[565,352],[690,292],[722,120],[692,-60],[600,-205],[432,-300],[250,-372],[60,-425],[-80,-412],[-180,-385],[-250,-330],[-298,-262],[-400,-225],[-480,-120],[-478,-10],[-412,60],[-378,190],[-312,244]],
 [[510,-270],[442,-180],[375,-110],[290,-120],[215,-80],[150,15],[70,85],[0,168],[-95,185],[-185,235],[-250,350],[-360,425],[-470,490],[-565,545],[-642,588],[-688,550],[-650,475],[-525,365],[-380,250],[-240,125],[-120,45],[-10,-55],[100,-140],[220,-255],[345,-285],[445,-375],[550,-450],[635,-412],[590,-340]],
 [[554.8,623.4],[486,544.4],[409.6,454.4],[339.7,389.5],[239.2,307.7],[131.3,217.5],[35.3,125.6],[-42.2,31.2],[-118.5,-74.6],[-175.4,-192.2],[-252.9,-298],[-332.3,-409.1],[-381.7,-521.2],[-431.9,-631.5],[-448.5,-643.5],[-466.4,-642.3],[-478.5,-629.1],[-479.6,-608.7],[-424.1,-500.9],[-376.5,-384.3],[-310.1,-261.3],[-246.5,-147.5],[-166.5,-42.1],[-84.8,64.4],[-4.4,162.3],[93.1,258.4],[195,356.8],[287.8,449.2],[362.3,503.3],[441.6,584.7],[513,660.7],[566.1,718.7],[585.4,725.8],[602.2,719.8],[610.3,703.8],[605.8,683.8]],
 [[-20,95],[-105,142],[-186,190],[-236,178],[-226,100],[-146,-48],[-70,-190],[-62,-292],[-105,-400],[-135,-520],[-150,-650],[-95,-765],[-10,-830],[85,-810],[170,-715],[235,-640],[190,-585],[85,-565],[5,-520],[-22,-440],[5,-365],[75,-335],[190,-365],[320,-410],[440,-450],[508,-430],[500,-375],[415,-300],[325,-215],[235,-170],[150,-215],[60,-205],[25,-110],[35,10]]];
// cada prueba lleva su recorrido, su tiempo y sus reglas: c cielo y mar, g puertas (con la salida), t0 segundos al salir, s semilla
export const PRUEBA=[
 {n:'Las calas',c:'amanecer',g:24,t0:30,oro:35,plata:18,s:77},
 {n:'Los islotes',c:'atardecer',g:24,t0:20,oro:40,plata:20,s:131},
 {n:'El levante',c:'temporal',g:19,t0:24,oro:38,plata:18,s:211},
 {n:'Mar abierto',c:'amanecer',g:24,t0:16,oro:44,plata:20,s:307},
 {n:'El laberinto',c:'atardecer',g:24,t0:14,oro:40,plata:20,s:409},
 {n:'La gran travesía',c:'temporal',g:31,t0:35,oro:45,plata:22,s:503},
 {n:'Nerja',c:'amanecer',m:'nerja',g:31,t0:30,oro:45,plata:22,s:601},
 {n:'Sevilla',c:'atardecer',m:'sevilla',g:31,t0:38,oro:42,plata:20,s:709},
 {n:'Málaga',c:'temporal',m:'malaga',g:31,t0:42,oro:42,plata:20,s:811}];
// lugares: ol olas respecto al tiempo elegido, az rumbo del sol, agua, color de los recercados y a qué punto del recorrido mira el menú
export const LUGAR={calas:{n:'Las calas',ol:1,laps:2,menu:34},
 nerja:{n:'Nerja',con:{amanecer:1.09},fog:{amanecer:.75},hoja:[.86,.94,.92],ol:.9,laps:1,menu:58,az:{amanecer:-2.62,manana:-1.95,atardecer:-.42,temporal:-1.6},agua:[1.0,1.18,1.12],tri:['#d9c9a4','#b9c9cf']},
 sevilla:{n:'Sevilla',hoja:[.66,.86,.86],ol:.24,laps:1,menu:74,rio:1,az:{amanecer:-2.75,manana:-1.9,atardecer:-.30,temporal:-1.6},deep:[.0085,.0125,.0060],scat:[.034,.045,.019],tri:['#d9a035','#a8492f']},
 malaga:{n:'Málaga',hoja:[.72,.88,.86],ol:.40,laps:1,menu:62,ex:{temporal:1.5},con:{temporal:1.12},sat:{temporal:1.12},fog:{temporal:.5},az:{amanecer:-2.7,manana:-1.9,atardecer:-.4,temporal:-1.6},deep:[.0050,.0200,.0250],scat:[.0170,.0640,.0600],tri:['#e4d6b6','#c98a5a']}};
// las cuatro fases del menú, una por lugar y con su tiempo fijo. El número de cada una en PRUEBA no cambia: con él se guardan las marcas. Los demás recorridos ya no se ofrecen
export const FASES=[0,6,7,8];
export let lugar='calas';export const setLugar=k=>{lugar=k};export const primera=k=>Math.max(0,PRUEBA.findIndex(p=>(p.m||'calas')===k));
export const course={k:-1,N:640,x:[],z:[],tx:[],tz:[],len:0,gates:[]};
// cada recorrido se calcula una vez; al cambiar se rellenan las mismas listas, que usa todo el juego
const REC=CP.map(C=>{const cv=new THREE.CatmullRomCurve3(C.map(p=>new THREE.Vector3(p[0],0,p[1])),true,'centripetal'),o={x:[],z:[],tx:[],tz:[],gates:[],len:cv.getLength()};cv.arcLengthDivisions=2000;cv.updateArcLengths();const N=course.N;
 for(let i=0;i<N;i++){const p=cv.getPointAt(i/N),t=cv.getTangentAt(i/N);o.x.push(p.x);o.z.push(p.z);o.tx.push(t.x);o.tz.push(t.z)}
 const ng=15;for(let g=0;g<ng;g++){const i=Math.round(g/ng*N+30)%N;o.gates.push({i,x:o.x[i],z:o.z[i],tx:o.tx[i],tz:o.tz[i],w:g===0?15:10.5})}return o});
export function setCourse(k){const r=REC[k];course.k=k;course.len=r.len;for(const a of['x','z','tx','tz','gates'])course[a].splice(0,course[a].length,...r[a])}
setCourse(0);
export const lejos=(x,z)=>Math.min(...REC.filter((_,k)=>(PRUEBA[k].m||'calas')===lugar).map(r=>{let b=1e9;for(let i=0;i<course.N;i+=2)b=Math.min(b,Math.hypot(r.x[i]-x,r.z[i]-z));return b}));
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
 const[t,u,ao]=await Promise.all(['T','U','ao'].map(get));W.T=h16(t,W.N);{const f=await get('F'),n=A.F[3][1],h=h16(f,n),[w,z0,d,fk]=meta.far||[18000,836,9000,3];for(let i=0;i<h.length;i++)h[i]=(h[i]+32)*fk-60;if(!meta.far)for(let j=0,o=0;j<n;j++)for(let i=0;i<n;i++,o++){const x=(i/(n-1)-.5)*w,z=j/(n-1)*d,c=sstep(880,1500,Math.abs(x)),f=sstep(0,1500,z-260-240*Math.sin(x/610)-130*Math.sin(x/233+1.7));h[o]=lerp(h[o],lerp(-34,h[o],f),c)} // a los lados del mapa la costa lejana baja al mar en vez de acabar en un muro
 W.far={n,h,w,z0,d}}
 if(A.Ev){W.d={};for(const n of['Ev','En','Eh','Wv','Wn','Wh','Tr','Hv','Hn'])W.d[n]=await get(n)}W.U=h16(u,W.M);W.ao=ao;W.rocks={};
 for(const n in meta.rocks){const m=meta.rocks[n],L=[];for(let l=0;l<3;l++){const[p,uv,a,ix]=await Promise.all(['p','u','a','i'].map(k=>get(n+l+k)));const g=new THREE.BufferGeometry(),P=new Float32Array(p.length);for(let i=0;i<p.length;i++)P[i]=p[i]*m.ps;
   g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2,true));g.setAttribute('ao',new THREE.BufferAttribute(a,1,true));g.setIndex(new THREE.BufferAttribute(ix,1));L.push(g)}
  // al simplificar, alguna roca dejó vértices disparados fuera de su tamaño real: esos triángulos se quitan
  L[0].computeBoundingBox();const bb=L[0].boundingBox.clone(),mg=bb.max.distanceTo(bb.min)*.04;bb.expandByScalar(mg);for(const g of L.slice(1)){const p=g.attributes.position,q=new THREE.Vector3(),ma=Array.from({length:p.count},(_,i)=>!bb.containsPoint(q.fromBufferAttribute(p,i)));if(!ma.some(Boolean))continue;const o=g.index.array,I=[];for(let i=0;i<o.length;i+=3)if(!ma[o[i]]&&!ma[o[i+1]]&&!ma[o[i+2]])I.push(o[i],o[i+1],o[i+2]);g.setIndex(I)}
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
