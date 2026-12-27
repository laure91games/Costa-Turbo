// Contador anónimo de visitas y partidas (Supabase). Usa un número al azar propio, distinto del de la clasificación, para que no se pueda unir a un apodo ni a una cuenta.
// Solo cuenta en la web publicada; ni en pruebas ni en copias. Si falla la red, el juego sigue igual. Se desactiva en privacidad.html
import {BASE,KEY,quien} from './ranking.js';
import {MOVIL} from './disp.js';
const P='marejada:',lee=k=>{try{return JSON.parse(localStorage.getItem(P+k))}catch(e){return null}},pon=(k,v)=>{try{localStorage.setItem(P+k,JSON.stringify(v))}catch(e){}};
const prueba=window.__mj?.contador,VALE=prueba||location.hostname==='laure91games.github.io'&&!window.__mj,no=()=>lee('sincuenta')===true||navigator.globalPrivacyControl===true||navigator.doNotTrack==='1';
let cal='alta';
function envia(que,lugar,modo){if(!VALE||no())return;let v=lee('visita');if(!/^[0-9a-f-]{36}$/.test(v||'')){if(!crypto.randomUUID)return;pon('visita',v=crypto.randomUUID());if(lee('visita')!==v)return}
 fetch(BASE+'rest/v1/rpc/ct_cuenta',{method:'POST',keepalive:true,headers:{apikey:KEY,'content-type':'application/json'},body:JSON.stringify({p_visita:v,p_que:que,p_aparato:MOVIL?'movil':'pc',p_calidad:cal,p_lugar:lugar,p_modo:modo})}).catch(()=>{})}
// partidas de cada apodo (fase, modo, si se acaba, puesto y segundos). Van con el identificador del jugador y nunca junto al número del contador
let abierta=null,cola=Promise.resolve();
function anota(ya,que,l,m,seg=0,puesto=null){if(!VALE||no())return;const f=()=>fetch(BASE+'rest/v1/rpc/ct_juega',{method:'POST',keepalive:true,headers:{apikey:KEY,'content-type':'application/json'},body:JSON.stringify({p_jugador:quien(),p_que:que,p_lugar:l,p_modo:m,p_seg:Math.round(seg)||0,p_puesto:puesto})}).catch(()=>{});if(ya)f();else cola=cola.then(f)}
// una entrada por pestaña: cambiar de fase o de calidad recarga la página y no es otra visita
export const entra=q=>{cal=q;try{if(sessionStorage.getItem('ct'))return;sessionStorage.setItem('ct','1')}catch(e){}envia('entra')};
export const empieza=(l,m)=>{envia('empieza',l,m);anota(0,'empieza',l,m);abierta=[l,m]},acaba=(l,m,s,p)=>{envia('acaba',l,m);anota(0,'acaba',l,m,s,p);abierta=null};
// se queda sin tiempo, o sale a medias
export const agota=s=>{if(abierta)anota(0,'agota',...abierta,s);abierta=null},deja=(s,ya)=>{if(abierta)anota(ya,'deja',...abierta,s);abierta=null};
