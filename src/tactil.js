// Mandos táctiles: el pulgar izquierdo gira (arrastrando desde donde se apoye) y el derecho lleva turbo, freno y truco.
// La moto acelera sola. Varios dedos a la vez; el pulgar derecho puede resbalar de un botón a otro.
import {MOVIL,IOS} from './disp.js';
const $=i=>document.getElementById(i),B=document.body;
export const dedo={on:MOVIL,x:0,t:0,k:0};
export const usa=v=>{if(dedo.on===v)return;dedo.on=v;B.classList.toggle('tactil',v);if(!v)suelta()};
let giro=null,acc=new Map(),R=54;
function suelta(){giro=null;acc.clear();dedo.x=dedo.t=dedo.k=0;pinta()}
const pinta=()=>{$('eje').classList.toggle('on',!!giro);$('pom').style.transform=`translateX(${(giro?giro.d:0).toFixed(1)}px)`;$('bt').classList.toggle('on',!!dedo.t);$('bk').classList.toggle('on',!!dedo.k)};
export function tactil({truco,pausa,camara}){
 B.classList.toggle('tactil',dedo.on);
 // cualquier toque trae de vuelta los mandos si se había usado teclado o mando
 addEventListener('pointerdown',e=>{if(e.pointerType==='touch'){usa(true);B.classList.remove('mando')}},true);
 const v=$('vol'),a=$('acc'),bs=[['bt','t'],['bk','k'],['bx','x']].map(([i,k])=>({e:$(i),k}));
 const eje=(x,y)=>{const q=v.getBoundingClientRect();$('eje').style.left=(x-q.left)+'px';$('eje').style.top=(y-q.top)+'px'};
 v.addEventListener('pointerdown',e=>{e.preventDefault();if(giro)return;try{v.setPointerCapture(e.pointerId)}catch(q){}giro={id:e.pointerId,x0:e.clientX,d:0};eje(e.clientX,e.clientY);pinta()});
 v.addEventListener('pointermove',e=>{if(!giro||e.pointerId!==giro.id)return;let d=e.clientX-giro.x0;if(Math.abs(d)>R){giro.x0=e.clientX-Math.sign(d)*R;d=Math.sign(d)*R;eje(giro.x0,parseFloat($('eje').style.top)+v.getBoundingClientRect().top)}giro.d=d;const q=Math.abs(d)/R;dedo.x=q<.07?0:Math.sign(d)*Math.pow((q-.07)/.93,1.3);if(q>.5&&!B.classList.contains('gira')){B.classList.add('gira');try{localStorage.setItem('marejada:gira','1')}catch(q){}}pinta()});
 const fin=e=>{if(giro&&e.pointerId===giro.id){giro=null;dedo.x=0;v.style.removeProperty('--p');$('eje').style.left=$('eje').style.top='';pinta()}};for(const n of['pointerup','pointercancel','lostpointercapture'])v.addEventListener(n,fin);
 // qué botones pisa cada dedo: los que tenga debajo; entre dos, ambos (turbo y freno a la vez para derrapar)
 const mira=()=>{let t=0,k=0,x=0;for(const p of acc.values()){let m=1e9,c=null,n=0;for(const b of bs){const q=b.e.getBoundingClientRect(),r=q.width/2,d=Math.hypot(p.x-q.left-r,p.y-q.top-r)/r;if(d<m){m=d;c=b.k}if(d<1.22){n++;b.k==='t'?t=1:b.k==='k'?k=1:x=1}}if(!n&&m<1.9)c==='t'?t=1:c==='k'?k=1:x=1}if(x&&!dedo.q)truco();dedo.q=x;dedo.t=t;dedo.k=k;$('bx').classList.toggle('on',!!x);pinta()};
 a.addEventListener('pointerdown',e=>{e.preventDefault();try{a.setPointerCapture(e.pointerId)}catch(q){}acc.set(e.pointerId,{x:e.clientX,y:e.clientY});mira()});a.addEventListener('pointermove',e=>{const p=acc.get(e.pointerId);if(!p)return;p.x=e.clientX;p.y=e.clientY;mira()});
 for(const n of['pointerup','pointercancel','lostpointercapture'])a.addEventListener(n,e=>{if(acc.delete(e.pointerId))mira()});
 $('bp').onclick=pausa;$('bc').onclick=camara;addEventListener('blur',suelta);
 // sin zoom, sin rebote y sin menú de pulsación larga
 for(const n of['gesturestart','gesturechange','dblclick'])document.addEventListener(n,e=>e.preventDefault());
 document.addEventListener('touchmove',e=>{if(!e.target.closest?.('.sheet')||e.touches.length>1)e.preventDefault()},{passive:false});
 for(const z of[v,a])z.addEventListener('touchstart',e=>e.preventDefault(),{passive:false});
 try{if(localStorage.getItem('marejada:gira'))B.classList.add('gira')}catch(e){}
 return{suelta}}
// que la pantalla no se apague a mitad de carrera
let wl=null;export async function despierta(v){try{if(v&&!wl&&!document.hidden){wl=await navigator.wakeLock?.request('screen')??null;wl?.addEventListener('release',()=>{wl=null})}else if(!v&&wl){await wl.release();wl=null}}catch(e){wl=null}}
export const vibra=(a,b,ms)=>{if(MOVIL&&!IOS)try{navigator.vibrate?.(Math.round(Math.min(90,ms*.22)*Math.max(a,b)))}catch(e){}};
