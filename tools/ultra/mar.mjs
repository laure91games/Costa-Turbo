import fs from 'fs';import {monta,ubo,saca_} from './glsl/auto.mjs';import {CAB,NW,NL} from './glsl/comun.mjs';import * as M from './glsl/mar.mjs';import {wgsl,mini} from './lib.mjs';
const R=new URL('../../',import.meta.url).pathname;
const RB=[[-588,-416],[-478,-508],[-300,-350],[-100,-150],[500,900]],RI=`float kRia(vec2 p){float b=-416.;${[0,1,2,3].map(i=>`b=mix(b,${RB[i+1][1]}.,clamp((p.y-(${RB[i][0]}.))/${RB[i+1][0]-RB[i][0]}.,0.,1.));`).join('')}return p.x>b?1.:mix(1.,.45,smoothstep(-588.,-330.,p.y));}`;
const out={};const mk=(n,e,o={})=>{const m=monta(e,null,{mundo:1,...o}),v=wgsl(m.VS,'vertex',n),f=wgsl(m.FS,'fragment',n);out[n]={v,f,at:m.at,tx:m.tx,ubo:m.ubo,solo:o.solo?1:0,dis:/discard/.test(e.fs)?1:0,sto:e.sto?1:0};console.log(n,v.length,f.length)};
for(const i of[0,1])mk('sb'+i,{u:{},vs:`void main(){vec4 p=vec4(position,1.);${i?'p=instanceMatrix*p;':''}gl_Position=projectionMatrix*viewMatrix*(modelMatrix*p);}`,fs:'void main(){gl_FragColor=vec4(1.);}'},{solo:1,mundo:0});mk('agua',M.agua(''));mk('aguaR',M.agua(RI));mk('cielo',M.cielo);for(const n of['gotas','laminas','neblina','lluvia'])mk(n,M[n],{solo:1});
// revelado final: el mismo de la versión WebGL, con menos gotas en la lente
const FX=fs.readFileSync(R+'src/fx.js','utf8'),i0=FX.indexOf('this.fin=new Pass(`')+19;let fin=FX.slice(i0,FX.indexOf('`,{t:v(this.M.texture)',i0)).replace('precision highp float;varying vec2 vUv;','varying vec2 vUv;uniform vec4 aj;');
const c=(a,b)=>{if(!fin.includes(a))throw new Error('fin: '+a);fin=fin.replace(a,b)};
c('gl_FragColor=vec4(col,dot(col,vec3(.299,.587,.114)));','gl_FragColor=vec4(col,1.);');
fin=fin.replace('uniform sampler2D t,b,g;','uniform sampler2D tI,bI,gI;').replace(/texture2D\(([tbg]),(u(?:[-+]o)?)\)/g,(m,a,u)=>`texture2D(${a}I,ab(${u}))`).replace('vec3 agx(','vec2 ab(vec2 u){return vec2(u.x,1.-u.y);}\nvec3 agx(');
mk('fin',{u:{tI:'C',bI:'C',gI:'C',noi:'R'},vs:`varying vec2 vUv;void main(){vec2 q=vec2(float((gl_VertexIndex<<1)&2),float(gl_VertexIndex&2));vUv=q;gl_Position=vec4(q*2.-1.,0.,1.);}`,fs:fin},{solo:1,mundo:0});
// composición del bloque G
const g=CAB.match(/uniform G_\{([\s\S]*?)\};/)[1].split(';').map(s=>s.trim()).filter(Boolean).flatMap(d=>{const[,ty,ns]=d.match(/^(\w+)\s+([\s\S]+)$/);return ns.split(',').map(n=>{const q=n.trim().match(/^(\w+)(?:\[(\d+)\])?$/);return{n:q[1],ty,k:q[2]?+q[2]:0}})});
fs.writeFileSync('out_mar.json',JSON.stringify({SH:out,G:ubo(g),NW,NL,LS:M.LS}));
