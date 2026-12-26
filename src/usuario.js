import * as RK from './ranking.js';
import * as CU from './cuenta.js';
// Panel «Tu usuario»: apodo y sincronización con Google
const $=id=>document.getElementById(id);let quieto=false,borrar=false,nota='';
const RED='No hay conexión. Tu progreso sigue guardado en este equipo; prueba otra vez en un momento.';
export function pinta(){const e=CU.estado(),a=RK.apodo.get(),d=e==='dentro',q=e==='duda',lib=e==='fuera'||e==='caduca',cerr=CU.encerrado();
 $('usn').textContent=a||'Tu usuario';$('usb').className='alt '+e;$('usb').setAttribute('aria-label',(a?'Tu usuario, '+a:'Tu usuario')+({dentro:'. Sincronizado con Google',duda:'. Falta un paso para sincronizar',caduca:'. Hay que volver a entrar en Google'}[e]||''));
 if($('usu').hidden)return;
 $('usf').hidden=q||borrar;$('usg').hidden=!lib||borrar;$('usc').hidden=!q;$('use').hidden=!d||borrar;$('usd').hidden=!borrar;$('usz').hidden=borrar;
 $('usi').textContent=!CU.aqui?'Para guardar tu progreso con Google, juega en laure91games.github.io/Costa-Turbo.':cerr?'Google no deja entrar desde esta aplicación. Abre el juego en Safari o en Chrome y entra desde allí.':e==='caduca'?'La sesión de Google ha terminado. Entra otra vez para seguir guardando tu progreso.':'Entra con Google y tus medallas, tus tiempos y tu piloto te seguirán en el móvil, la tablet o cualquier ordenador. Es opcional.';
 $('usgo').hidden=!CU.aqui||cerr;$('uscp').hidden=!CU.aqui||!cerr;
 $('usq').textContent='En este equipo ya hay progreso de antes. ¿Lo sumas a la cuenta'+(CU.dudaDe()?' de '+CU.dudaDe():'')+'?';
 $('usm').textContent=nota||(d&&!borrar?'Sincronizado con Google. Tu progreso te sigue en cualquier equipo.':'');$('usm').hidden=!$('usm').textContent;
 for(const b of $('usu').querySelectorAll('button'))b.disabled=quieto&&b.id!=='usz'}
const foco=()=>['usdn','ussi','usgo','uscp','usz'].map($).find(b=>b.offsetParent&&!b.disabled)?.focus({preventScroll:true});
async function haz(f,bien,texto='Un momento…',limpia=true){if(quieto)return;quieto=true;nota=texto;pinta();try{nota=await f()||bien||''}catch(e){nota=e.message==='sesion'?'La sesión de Google ha terminado. Entra otra vez.':RED}quieto=false;if(limpia)$('usa').value=RK.apodo.get();pinta();foco()}
export function abre(n=''){nota=n;borrar=false;$('usa').value=RK.apodo.get();$('usu').hidden=false;pinta();foco()}
export function cierra(){if(borrar){borrar=false;nota='';pinta();foco();return}$('usu').hidden=true;$('usb').focus({preventScroll:true})}
export function monta(){
 $('usb').onclick=()=>abre();$('usz').onclick=cierra;$('usdn').onclick=cierra;
 $('usf').onsubmit=e=>{e.preventDefault();const a=$('usa').value.trim();if(a.length<2){nota=RK.ERR.apodo;pinta();return}haz(async()=>{const r=await RK.apoda(a);if(r.error)return RK.ERR[r.error]||RK.ERR.apodo;RK.apodo.set(r.apodo);$('usa').value=r.apodo;return'Apodo guardado.'},'','Un momento…',false)};
 $('usgo').onclick=()=>haz(async()=>{await CU.entra();return'Abriendo Google…'},'','Abriendo Google…');
 $('uscp').onclick=async()=>{const u='https://laure91games.github.io/Costa-Turbo/';try{await navigator.clipboard.writeText(u);nota='Enlace copiado. Pégalo en Safari o en Chrome.'}catch(e){nota=u}pinta()};
 $('ussi').onclick=()=>haz(()=>CU.decide(true),'Hecho: tu progreso está sumado y sincronizado.');$('usno').onclick=()=>haz(()=>CU.decide(false),'Hecho: este equipo usa ya el progreso de tu cuenta.');
 $('uso').onclick=()=>haz(()=>CU.sale(),'Sesión cerrada. Tu progreso sigue en tu cuenta.');
 $('usx').onclick=()=>{borrar=true;nota='';pinta();$('usdn').focus({preventScroll:true})};
 $('usds').onclick=()=>haz(async()=>{await CU.borra();borrar=false},'Borrado. No queda nada tuyo en la clasificación ni en la nube.');
 pinta()}
// lo que se dice al volver de Google
export async function arranca(){const r=await CU.arranca();if(!CU.vuelve){pinta();return}abre({no:'No se ha completado la entrada con Google. Puedes intentarlo otra vez.',red:RED,nueva:'Listo. Tu progreso ya está guardado en tu cuenta.',dentro:'Listo. Este equipo ya está sincronizado con tu cuenta.',duda:''}[r]??'')}
