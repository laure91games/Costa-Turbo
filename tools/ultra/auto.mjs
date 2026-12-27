import fs from 'fs';import {monta} from './glsl/auto.mjs';import {wgsl} from './lib.mjs';
const R=JSON.parse(fs.readFileSync('sombra.json'));
const f0=Object.values(R).find(e=>e.fs&&e.fs.includes('uniform vec3 sun,sunL,sh[9];')).fs,WORLD=f0.slice(f0.indexOf('uniform vec3 sun,sunL,sh[9];'),f0.indexOf('*Fe*ao*ao;return c;}')+'*Fe*ao*ao;return c;}'.length);
const fN=Object.values(R).find(e=>e.fs&&e.fs.includes('vec3 farol(vec3 p,vec3 N)')&&e.fs.includes('#define irr(n)')&&!e.fs.includes('#undef irr'))?.fs,MN='#define irr(n) (irr(n)+farol(vW,n))\n',WN=fN&&fN.slice(fN.indexOf('uniform vec3 sun,sunL,sh[9];'),fN.indexOf(MN)+MN.length);
const F1='gl_FragColor=vec4(applyFog(c,-V,D,vW.y),1.);',F4='gl_FragColor=vec4(applyFog(c,-V,D,vW.y),al4);';
const tierra={fr:[[F1,'sale(applyFog(c,-V,D,vW.y),1.,N,a,t.a);']]};
// cada sombreador se reconoce por lo que contiene, no por su huella, que cambia al tocar cualquier línea
const OP=[
 [e=>e.fs.includes('uniform sampler2D atl;'),{fr:[[F1,'sale(applyFog(c,-V,D,vW.y),1.,N,al,ao);']]}],
 [e=>e.fs.includes('shoreWet(vW,a,rk)'),tierra],
 [e=>e.fs.includes('uniform vec3 tono;'),{fr:[[F1,'sale(applyFog(c,-V,D,vW.y),1.,N,a,ao);']]}],
 [e=>e.fs.includes('float hf(vec2 q)'),{fr:[['gl_FragColor=vec4(applyFog(c,-V,D,vW.y*.5),1.);','sale(applyFog(c,-V,D,vW.y*.5),1.,N,a,1.);']]}],
 [e=>e.fs.includes('varying mat3 vR;'),{fr:[[F1,'sale(applyFog(c,-V,D,vW.y),1.,N,a,ao);']]}],
 [e=>e.fs.includes('uniform sampler2D pD,pN;'),{fr:[['gl_FragColor=vec4(applyFog(c,-V,D,vW.y),clamp(a,0.,1.));','sale(applyFog(c,-V,D,vW.y),clamp(a,0.,1.),N,al,.45+.55*smoothstep(0.,.35,vY));'],['if(clip>-900.){','if(espejo>.5){'],['&&rA>0.)','&&rA>0.&&espejo<.5)']]}],
 [e=>e.fs.includes('uniform sampler2D rD,rN;'),{fr:[['gl_FragColor=vec4(applyFog(c,-V,D,vW.y),a);','sale(applyFog(c,-V,D,vW.y),a,N,al,vK.x>.5?ao*ao:ao*.8);']]}],
 [e=>e.fs.includes('void fachada('),{vr:[['vB=fb;','vB=floor(fb*255.+.5);']],fr:[[F4,'sale(applyFog(c,-V,D,vW.y),al4,N,al,ao);']]}],
 [e=>e.fs.includes('float hoja(vec4 q')&&e.fs.includes('al4'),{fr:[[F4,'sale(applyFog(c,-V,D,vW.y),al4,N,al,ao);']]}],
 [e=>e.fs.includes('c*vK.z*en'),{fr:[['gl_FragColor=vec4(applyFog(c,-V,D,vW.y),1.);return;','sale(applyFog(c,-V,D,vW.y),1.,-vec3(0.,1.,0.),vec3(0.),1.);return;'],['gl_FragColor=vec4(applyFog(c*vK.z*en,-V,D,vW.y),1.);','sale(applyFog(c*vK.z*en,-V,D,vW.y),1.,vec3(0.,1.,0.),vec3(0.),1.);']]}],
 [e=>e.fs.includes('uniform vec4 es[3];'),{fr:[['gl_FragColor=vec4(applyFog(o,-V,D,vW.y),clamp(a,0.,1.));','sale(applyFog(o,-V,D,vW.y),clamp(a,0.,1.),n,c,.85);']]}],
 [e=>e.fs.includes('varying vec3 vW,vN,vU;'),{fr:[[F1,'sale(applyFog(c,-V,D,vW.y),1.,N,al,1.);']]}]];
// los que el motor dibuja con código propio: cielo, agua, gotas y lluvia
const propio=e=>/uniform sampler2D eq;|uniform mat4 reflM|eyeD\(\)/.test(e.fs)||/attribute vec4 h;/.test(e.vs);
const O={};let tot=0;for(const k in R){const e=R[k];if(!e.fs||propio(e))continue;const q=OP.find(q=>q[0](e)),o={...q?.[1]};if(!q){o.solo=1;if(e.dw&&!e.tr&&e.n==='scene')throw new Error('sombreador opaco sin salida: '+k)}const m=monta(e,WN&&e.fs.includes(WN)?WN:WORLD,WN&&e.fs.includes(WN)?{...o,noche:1}:o),v=wgsl(m.VS,'vertex',k),f=wgsl(m.FS,'fragment',k);tot+=v.length+f.length;console.log(k,v.length,f.length);O[k]={v,f,at:m.at,tx:m.tx,ubo:m.ubo,solo:o.solo?1:0,dis:/discard/.test(e.fs)?1:0,sd:/discard/.test(e.fs)?1:0}}
fs.writeFileSync('out_auto.json',JSON.stringify(O));console.log('total',tot)
