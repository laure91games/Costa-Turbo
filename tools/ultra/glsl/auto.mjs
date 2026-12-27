// Pasa los sombreadores de la versión WebGL al motor nuevo: mismos dibujos, con la luz y la salida del motor Ultra
import {CAB,MUNDO,SALIDA,OBJ} from './comun.mjs';import {HUESOS} from './pbr.mjs';
const ENG=new Set('sun sunL sh sky fogB uwOn time smA smB smMA smMB ter caus noi clip'.split(' '));
const TAM={float:[4,4],int:[4,4],vec2:[8,8],vec3:[16,12],vec4:[16,16],mat4:[16,64]};
const LOC={float:1,vec2:1,vec3:1,vec4:1,mat3:3};
// quita las declaraciones «clase tipo a,b[4];» y devuelve la lista
function saca(src,cl){const L=[];const t=src.replace(new RegExp('(^|[;}\\n])\\s*'+cl+'\\s+((?:highp|mediump|lowp)\\s+)?(\\w+)\\s+([^;]+);','g'),(m,a,p,ty,ns)=>{for(const n of ns.split(',')){const q=n.trim().match(/^(\w+)(?:\[([^\]]+)\])?$/);if(!q)throw new Error('declaración: '+n);L.push({n:q[1],ty,k:q[2]?+eval(q[2]):0})}return a+''});return[t,L]}
export const saca_=(s,c)=>{let[t,L]=saca(s,c);for(;;){const[u,M]=saca(t,c);if(!M.length)return[t,L];t=u;L=L.concat(M)}};
export function ubo(L){let o=0;const F=[];for(const u of L){let[a,s]=TAM[u.ty];if(u.k){a=16;const st=Math.ceil(s/16)*16;o=Math.ceil(o/16)*16;F.push({n:u.n,ty:u.ty,k:u.k,o});o+=st*u.k}else{o=Math.ceil(o/a)*a;F.push({n:u.n,ty:u.ty,o});o+=s}}return{F,size:Math.max(16,Math.ceil(o/16)*16)}}
const quita=(s,a)=>{const i=s.indexOf(a);return i<0?s:s.slice(0,i)+s.slice(i+a.length)};
// e: {vs,fs,at,u} · WORLD: texto original del bloque de luz · sal: [N,al,ao] · o: opciones
export function monta(e,WORLD,o={}){let vs=e.vs,fs=e.fs;if(!e.u)e.u={};const tieneW=WORLD&&fs.includes(WORLD);if(tieneW)fs=quita(fs,WORLD);for(const[a,b]of o.fr||[]){if(typeof a==='string'&&!fs.includes(a))throw new Error('no está: '+a.slice(0,60));fs=fs.replace(a,b)}for(const[a,b]of o.vr||[]){if(typeof a==='string'&&!vs.includes(a))throw new Error('no está (v): '+a.slice(0,60));vs=vs.replace(a,b)}
 let A,V1,V2,U1,U2;[vs,A]=saca_(vs,'attribute');[vs,V1]=saca_(vs,'varying');[fs,V2]=saca_(fs,'varying');[vs,U1]=saca_(vs,'uniform');[fs,U2]=saca_(fs,'uniform');
 const U=[];for(const u of[...U1,...U2])if(!ENG.has(u.n)&&!U.some(q=>q.n===u.n))U.push(u);const tx=U.filter(u=>/^sampler/.test(u.ty)),va=U.filter(u=>!/^sampler/.test(u.ty)),B=ubo(va);
 let D='';if(va.length)D+=`layout(set=1,binding=0,std140) uniform M_{${va.map(u=>`${u.ty} ${u.n}${u.k?`[${u.k}]`:''};`).join('')}};\n`;
 let decl='',defs='';tx.forEach((t,i)=>{const ar=t.ty==='sampler2DArray';decl+=`layout(set=1,binding=${i+1}) uniform ${ar?'texture2DArray':'texture2D'} ${t.n}_;`;const rep=/^[gcm][DN]$/.test(t.n)&&ar?'sR':o.wrap?.[t.n]??((e.u[t.n]||'R')[0]==='R'?'sR':'sC');defs+=`#define ${t.n} ${t.ty}(${t.n}_,${rep})\n`});
 const cab=CAB.replace('#define texture2D texture',decl+'\n#define texture2D texture')+defs+D;
 // atributos
 const usa=n=>new RegExp('\\b'+n+'\\b').test(vs),AT=[...A];for(const[n,ty]of[['position','vec3'],['normal','vec3'],['uv','vec2']])if(usa(n)&&!AT.some(a=>a.n===n))AT.push({n,ty});let l=0;let ain='';const at=[];for(const a of AT){if(!usa(a.n))continue;ain+=`layout(location=${l}) in ${a.ty} ${a.n};`;at.push([a.n,l]);l++}
 if(usa('instanceMatrix')){ain+=[0,1,2,3].map(i=>`layout(location=${l+i}) in vec4 im${i}_;`).join('')+'\n#define instanceMatrix mat4(im0_,im1_,im2_,im3_)\n';at.push(['instanceMatrix',l]);l+=4}
 // paso de vértice a fragmento
 let k=0;const VA=[];for(const v of V1){VA.push({...v,l:k,m:v.ty==='mat3'});k+=LOC[v.ty]}
 const io=(d,p)=>VA.map(v=>v.m?[0,1,2].map(i=>`layout(location=${v.l+i}) ${d} vec3 ${v.n}${i}${p};`).join(''):`layout(location=${v.l}) ${d} ${v.ty} ${v.n}${p};`).join(''),gl=VA.map(v=>`${v.ty} ${v.n};`).join('');
 const VS=cab+OBJ+(e.hu?HUESOS:'')+(e.sto?'layout(set=3,binding=0,std430) readonly buffer Pg{vec4 pg[];};\n':'')+ain+'\n'+io('out','_o')+'\n'+gl+'\n'+vs.replace(/void main\(\)/,'void main_()')+`\nvoid main(){main_();${VA.map(v=>v.m?[0,1,2].map(i=>`${v.n}${i}_o=${v.n}[${i}];`).join(''):`${v.n}_o=${v.n};`).join('')}gl_Position.y=-gl_Position.y;}`;
 const FSal=o.solo?`layout(location=0) out vec4 o0_;vec4 sal_;\n#define gl_FragColor sal_\n`:SALIDA;
 const FS=cab+(tieneW||o.mundo?MUNDO:'')+(o.noche?'#define irr(n) (irr(n)+farol(vW,n))\n':'')+FSal+io('in','_i')+'\n'+gl+'\n'+fs.replace(/void main\(\)/,'void main_()')+`\nvoid main(){${VA.map(v=>v.m?`${v.n}=mat3(${v.n}0_i,${v.n}1_i,${v.n}2_i);`:`${v.n}=${v.n}_i;`).join('')}main_();${o.solo?'o0_=sal_;':''}}`;
 const us=(s,n)=>new RegExp('\\b'+n+'\\b').test(s);return{VS,FS,at,tx:tx.map((t,i)=>({n:t.n,b:i+1,ar:t.ty==='sampler2DArray',v:(us(vs,t.n)?1:0)|(us(fs,t.n)?2:0)})),ubo:va.length?B:null}}
