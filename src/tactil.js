// Mandos en la pantalla: a la izquierda se arrastra el pulgar para girar; a la derecha, gas, freno, turbo y truco
export const tac={x:0,g:0,b:0,k:0};
const $=i=>document.getElementById(i),RAD=54,P=new Map();let dir=null;
export const esTactil=()=>document.body.classList.contains('tac')&&!document.body.classList.contains('mando');
function pinta(){const V=[...P.values()],q=k=>V.includes(k)?1:0;tac.g=q('g');tac.b=q('b');tac.k=q('k');for(const e of $('tac').querySelectorAll('[data-t]'))e.classList.toggle('on',V.includes(e.dataset.t));
 const d=dir?Math.max(-1,Math.min(1,(dir.x-dir.x0)/RAD)):0,a=Math.abs(d);tac.x=a<.07?0:Math.sign(d)*Math.pow((a-.07)/.93,1.3);$('tk').style.transform=`translateX(${(d*RAD).toFixed(1)}px)`;$('tb').classList.toggle('on',!!dir)}
export function sueltaTodo(){P.clear();dir=null;$('tb').style.transform='';pinta()}
export function tactil(movil,{truco,camara,pausa}){const T=$('tac'),B=document.body.classList;if(movil)B.add('tac');
 // al tocar la pantalla aparecen; al usar un mando se esconden
 addEventListener('pointerdown',e=>{if(e.pointerType==='touch'){B.add('tac');B.remove('mando')}},true);
 const en=e=>document.elementFromPoint(e.clientX,e.clientY)?.closest?.('#tac [data-t]')?.dataset.t;
 T.addEventListener('pointerdown',e=>{if(e.target.closest('#tdir')){if(dir)return;const r=$('tdir').getBoundingClientRect(),b=$('tb'),w=b.offsetWidth/2,x=Math.max(r.left+w+6,Math.min(r.right-w,e.clientX));dir={id:e.pointerId,x:e.clientX,x0:e.clientX};b.style.transform=`translateX(${(x-r.left-b.offsetLeft-w).toFixed(0)}px)`;pinta();return}
  const k=e.target.closest('[data-t]')?.dataset.t;if(!k)return;if(k==='p'){sueltaTodo();pausa();return}if(k==='c'){camara();return}P.set(e.pointerId,k);if(k==='t')truco();pinta()});
 // el pulgar puede pasar de un botón a otro sin levantarse; si se sale un poco, sigue valiendo el último
 T.addEventListener('pointermove',e=>{if(dir?.id===e.pointerId){dir.x=e.clientX;const d=dir.x-dir.x0;if(Math.abs(d)>RAD)dir.x0=dir.x-Math.sign(d)*RAD;pinta();return}
  if(!P.has(e.pointerId))return;const k=en(e);if(!k||k==='p'||k==='c'||k===P.get(e.pointerId))return;P.set(e.pointerId,k);if(k==='t')truco();pinta()});
 for(const n of['pointerup','pointercancel'])addEventListener(n,e=>{if(dir?.id===e.pointerId){dir=null;$('tb').style.transform=''}else if(!P.delete(e.pointerId))return;pinta()});
 // sin lupa, menú ni zoom de Safari mientras se juega
 T.addEventListener('touchstart',e=>e.preventDefault(),{passive:false});addEventListener('gesturestart',e=>{if(document.body.dataset.m==='race')e.preventDefault()});
 addEventListener('blur',sueltaTodo);document.addEventListener('visibilitychange',()=>{if(document.hidden)sueltaTodo()})}
