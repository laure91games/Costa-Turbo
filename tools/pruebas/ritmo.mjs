// pantalla y gráfica simuladas: coste c0 ms a resolución completa (72 % por píxel), procesador j ms por cuadro, dos cuadros en vuelo
import {Ritmo} from '../../src/ritmo.js';
let s0=5;const R=()=>(s0=(s0*16807)%2147483647)/2147483647;
function prueba(nom,hz,c0,j,{sin=0,seg=60,pico=0,cambia,desde=0,atasco=0}={}){const T=1000/hz;let esc=1,camb=0;const r=new Ritmo(s=>{esc=s;camb++},null);let t=0,gpu=0,cola=[],main=0;const F=[];let cc=c0;
 for(let i=0;i<seg*hz;i++){t+=T;if(cambia&&t>cambia[0])cc=cambia[1];if(t<main)continue;const tt=t+(R()-.5)*.2;cola=cola.filter(x=>{if(x.f<=t){if(!sin)r.coste(x.f-Math.max(x.s,x.a)+.4);return false}return true});
  if(r.toca(tt,cola.length<2)){F.push(tt);const jj=j*(.8+.4*R());r.trabajo(jj);main=t+jj;const a=gpu;const c=(t>desde&&t<desde+atasco?30:0)+cc*(.28+.72*esc*esc)*(.93+.14*R())+(R()<pico?6:0);gpu=Math.max(gpu,main)+c;cola.push({s:main,a,f:gpu})}}
 const g=F.slice(1).map((x,i)=>x-F[i]).slice(-Math.floor(F.length*.4)),m=g.reduce((a,b)=>a+b)/g.length,mal=g.filter(x=>Math.abs(x-r.k*T)>T*.5).length/g.length;console.log(nom.padEnd(34),`${hz} Hz`,`k ${r.k}  escala ${r.s}  ${(1000/m).toFixed(0)} fps  irregulares ${(mal*100).toFixed(1)} %  cambios ${camb}  coste ${r.c.toFixed(1)}`)}
prueba('tu PC ahora (12 ms)',240,12,4.5);prueba('tu PC aligerado (7,8 ms)',240,7.8,4.5);prueba('aligerado (9 ms)',240,9,4.5);prueba('con picos',240,7.8,4.5,{pico:.03});prueba('gráfica muy buena (4 ms)',240,4,2.5);prueba('enorme (2.8)',240,2.8,2);
for(const hz of[60,75,120,144,165])for(const c of[5,8,12,20,34])prueba('coste '+c,hz,c,4.5);
prueba('sin medida de coste',240,8,4.5,{sin:1,seg:120});prueba('sin medida, 60 Hz lenta',60,24,5,{sin:1});prueba('procesador lento',240,5,9);prueba('se complica a mitad',240,6,4,{cambia:[20000,11],seg:80});prueba('se alivia a mitad',240,11,4,{cambia:[20000,6],seg:120});
console.log('---');for(const seg of[7,10,14,20,40])prueba('atasco al cargar 4 s, a los '+seg,240,7.8,4.5,{atasco:4000,seg});for(const seg of[25,28,32,40,60])prueba('atasco a los 20 s, a los '+seg,240,7.8,4.5,{desde:20000,atasco:3000,seg});
