// Contador anónimo de visitas y partidas (Supabase). Usa un número al azar propio, distinto del de la clasificación, para que no se pueda unir a un apodo ni a una cuenta.
// Solo cuenta en la web publicada; ni en pruebas ni en copias. Si falla la red, el juego sigue igual. Se desactiva en privacidad.html
import {BASE,KEY} from './ranking.js';
import {MOVIL} from './disp.js';
const P='marejada:',lee=k=>{try{return JSON.parse(localStorage.getItem(P+k))}catch(e){return null}},pon=(k,v)=>{try{localStorage.setItem(P+k,JSON.stringify(v))}catch(e){}};
const prueba=window.__mj?.contador,VALE=prueba||location.hostname==='laure91games.github.io'&&!window.__mj,no=()=>lee('sincuenta')===true||navigator.globalPrivacyControl===true||navigator.doNotTrack==='1';
let cal='alta';
function envia(que,lugar,modo){if(!VALE||no())return;let v=lee('visita');if(!/^[0-9a-f-]{36}$/.test(v||'')){if(!crypto.randomUUID)return;pon('visita',v=crypto.randomUUID());if(lee('visita')!==v)return}
 fetch(BASE+'rest/v1/rpc/ct_cuenta',{method:'POST',keepalive:true,headers:{apikey:KEY,'content-type':'application/json'},body:JSON.stringify({p_visita:v,p_que:que,p_aparato:MOVIL?'movil':'pc',p_calidad:cal,p_lugar:lugar,p_modo:modo})}).catch(()=>{})}
// una entrada por pestaña: cambiar de fase o de calidad recarga la página y no es otra visita
export const entra=q=>{cal=q;try{if(sessionStorage.getItem('ct'))return;sessionStorage.setItem('ct','1')}catch(e){}envia('entra')},empieza=(l,m)=>envia('empieza',l,m),acaba=(l,m)=>envia('acaba',l,m);
