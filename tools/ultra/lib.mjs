import {createRequire} from 'module';import {parseSpirv,validate,writeWgsl} from 'naga-wasm';
const require=createRequire(import.meta.url);const gl=await new Promise(r=>{const m=require('@webgpu/glslang')();const f=()=>{delete m.then;r(m)};m.compileGLSL?f():m.then(q=>{delete q.then;r(q)})});
export function wgsl(src,et,nom){let sp;try{sp=gl.compileGLSL(src,et,false,'1.1')}catch(e){const L=src.split('\n');const m=String(e.message||e).match(/:(\d+):/);console.error('GLSL',nom,et,String(e.message||e).slice(0,900));if(m)console.error('  >>',L[m[1]-1]?.slice(0,700));throw new Error('glsl '+nom)}
 let mod;try{mod=parseSpirv(sp)}catch(e){console.error('SPIRV',nom,et,e.formatted||e.message);throw e}
 let inf;try{inf=validate(mod)}catch(e){console.error('VALID',nom,et,(e.formatted||e.message).slice(0,1500));throw e}
 return 'diagnostic(off,derivative_uniformity);\n'+mini(writeWgsl(mod,inf))}
// compacta: fuera comentarios y espacios sobrantes
export function mini(s){return s.replace(/\/\/[^\n]*/g,'').replace(/\n\s+/g,'\n').replace(/\n+/g,'\n').replace(/ ?([=+*,;:{}()<>&|]) ?/g,(m,c)=>c==='<'||c==='>'||c==='&'||c==='|'||c==='='?m:c)}
