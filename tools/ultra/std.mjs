// compila los materiales estándar
import fs from 'fs';import {monta} from './glsl/auto.mjs';import * as P from './glsl/pbr.mjs';import {wgsl} from './lib.mjs';
const R=new URL('../../',import.meta.url).pathname;
const C=fs.readFileSync(R+'src/craft.js','utf8');
const entre=(a,b,d=0)=>{const i=C.indexOf(a,d);if(i<0)throw new Error('no está '+a);const j=C.indexOf(b,i+a.length);if(j<0)throw new Error('no está fin '+b);return C.slice(i+a.length,j)};
const kit=C.indexOf('const kitMat'),pel=C.indexOf('const hairMat');
const cam='// camisa'+entre('// camisa al viento','`+s.vertexShader',kit).replace(/^/,' al viento').replace(/\n`$/,'');
const nor=entre('#include <beginnormal_vertex>\n','`).replace(',C.indexOf("'#include <beginnormal_vertex>',`",kit)).replace('objectNormal=normalize(nn*sign','objectNormal=normalize(nn*sign');
const f0=entre("'#include <color_fragment>',`",'`)',kit).replace('if(!gl_FrontFacing&&pt==0)discard;','if(!gl_FrontFacing&&pt==0)discard;').replace(/ vec3 F=texture2D/,' vec3 F=texture2D');
const tf=entre("(tail?`",'`:',pel),tpos0=entre("`#include <begin_vertex>\n",'`+(tail?`',pel),tpos1=entre('`+(tail?`','`:`',C.indexOf("`#include <begin_vertex>\n",pel));
const pf=entre("+`float hq=",'`)',pel);
const out={};const mk=(n,e,o={})=>{const m=monta(e,null,{mundo:1,...o}),v=wgsl(m.VS,'vertex',n),f=wgsl(m.FS,'fragment',n);out[n]={v,f,at:m.at,tx:m.tx,ubo:m.ubo,solo:0,hu:e.hu?1:0,dis:/discard/.test(e.fs)?1:0,sd:/^(foto|playa|pelo1)$/.test(n)?1:0};console.log(n,v.length,f.length)};
const only=process.argv[2];
for(const map of[0,1])for(const emi of[0,1])for(const inst of[0,1])for(const ic of[0,1]){if(ic&&!inst||emi&&!map)continue;mk('std'+map+emi+inst+ic,P.std({map,emi,inst,ic}))}
mk('gorra',P.std({gorra:1}));mk('moto',P.moto);mk('foto',P.foto);mk('playa',P.playa({cam,nor},f0));mk('casas',P.casas);
mk('pelo1',P.pelo(1,{fun:tf,nor:'cadena(-position.y/.09);vec3 objectNormal=gira(normal);',pos:' '+tpos0.replace(/vTg=normalize\(normalMatrix\*\$\{[^}]*\}\);/,'')+tpos1+'}'},'float hq='+pf));
fs.writeFileSync('out_std.json',JSON.stringify(out));
