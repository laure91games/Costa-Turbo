// une todo en src/u/wgsl.js
import fs from 'fs';import {mini} from './lib.mjs';
const R=new URL('../../',import.meta.url).pathname;
const A=JSON.parse(fs.readFileSync('out_auto.json')),S=JSON.parse(fs.readFileSync('out_std.json')),M=JSON.parse(fs.readFileSync('out_mar.json')),K={};
for(const f of fs.readdirSync('wgsl'))K[f.slice(0,-5)]=mini(fs.readFileSync('wgsl/'+f,'utf8'));
// las piezas comunes a muchos sombreadores se guardan una sola vez
const T=[],ix=new Map(),parte=s=>s.split(/(?=^fn )/m).map(p=>{if(!ix.has(p)){ix.set(p,T.length);T.push(p)}return ix.get(p)});const SH={};for(const[k,e]of Object.entries({...A,...S,...M.SH}))SH[k]={...e,v:parte(e.v),f:parte(e.f)};
const t=`// Generado por tools/ultra: sombreadores WGSL del motor Ultra. No editar a mano\nexport const T=${JSON.stringify(T)};\nexport const SH=${JSON.stringify(SH)};\nexport const G=${JSON.stringify(M.G)};\nexport const LS=${JSON.stringify(M.LS)};\nexport const K=${JSON.stringify(K)};\nexport const NW=${M.NW},NL=${M.NL};\n`;
fs.mkdirSync(R+'src/u',{recursive:true});fs.writeFileSync(R+'src/u/wgsl.js',t);console.log('wgsl.js',(t.length/1e3).toFixed(0)+' kB',T.length,'piezas')
