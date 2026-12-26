import * as RK from './ranking.js';
// Cuenta de Google, opcional. Comparte la base con Cruciescaño, pero con sesión propia: entrar o salir aquí no toca la de allí.
// El juego funciona igual sin cuenta; con ella, las medallas, los tiempos y el piloto se guardan en la nube y pasan de un equipo a otro.
const AUTH=RK.BASE+'auth/v1/',CASA=window.__mj?.casa||'https://laure91games.github.io/Costa-Turbo/',P='marejada:';
const get=k=>{try{return JSON.parse(localStorage.getItem(P+k))}catch(e){return null}},set=(k,v)=>{try{v==null?localStorage.removeItem(P+k):localStorage.setItem(P+k,JSON.stringify(v))}catch(e){}};
// lo que es de la persona y no del equipo
const SUYO=['crono9','crono8','crono7','carreras7','vuelta7','medallas','puestos','apodo','jugador','nivel2','sexo','ropa'];
const junto=()=>Object.fromEntries(SUYO.map(k=>[k,get(k)])),pon=o=>{for(const k of SUYO)set(k,o?.[k]);RK.soy(o?.jugador)};
let ses=get('google'),J=null,duda=null,cola=null,ult=0; // ses: {at,rt,exp}; duda: cuenta que espera a que se decida qué hacer con lo de este equipo
export const aqui=(location.origin+location.pathname.replace(/index\.html$/,''))===CASA;
// dentro: sincronizando; duda: falta decidir; caduca: hay que volver a entrar; fuera: sin cuenta
export const estado=()=>ses?duda||ses.duda?'duda':'dentro':get('caduca')?'caduca':'fuera',ultima=()=>ult;
// los navegadores que llevan dentro algunas aplicaciones no dejan entrar en Google
export const encerrado=()=>{const u=navigator.userAgent,ios=/iP(hone|ad|od)/.test(u);return/FBAN|FBAV|Instagram|Line\/|WhatsApp|Twitter|MicroMessenger|GSA\/|TikTok|musical_ly/.test(u)||ios&&!/Safari/.test(u)||ios&&navigator.standalone===true};
const b64=b=>btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const guardaSes=v=>{ses=v;set('google',v)};
async function auth(r,b,tk){const c=new AbortController(),t=setTimeout(()=>c.abort(),12000);try{return await fetch(AUTH+r,{method:'POST',headers:{apikey:RK.KEY,'content-type':'application/json',...(tk&&{authorization:'Bearer '+tk})},body:JSON.stringify(b||{}),signal:c.signal})}finally{clearTimeout(t)}}
const deJson=j=>({at:j.access_token,rt:j.refresh_token,exp:Date.now()+(j.expires_in||3600)*1000,duda:ses?.duda});

export async function entra(){const v=b64(crypto.getRandomValues(new Uint8Array(48)));set('pkce',{v,t:Date.now()});const c=b64(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(v)));
  location.href=AUTH+'authorize?provider=google&prompt=select_account&redirect_to='+encodeURIComponent(CASA)+'&code_challenge='+c+'&code_challenge_method=s256'}

// a la vuelta de Google la dirección trae un código de un solo uso; se cambia por la sesión y se borra de la dirección
const q=new URLSearchParams(location.search),h=/error=/.test(location.hash)?new URLSearchParams(location.hash.slice(1)):null,cod=q.get('code'),fallo=q.get('error')||h?.get('error');
if(cod||fallo)try{history.replaceState(null,'',location.pathname)}catch(e){}
export const vuelve=!!(cod||fallo);
async function canjea(){const k=get('pkce');set('pkce',null);if(fallo||!k||Date.now()-k.t>9e5)return'no';const r=await auth('token?grant_type=pkce',{auth_code:cod,code_verifier:k.v});if(!r.ok)return'no';ses=null;guardaSes(deJson(await r.json()));set('caduca',null);return'si'}

let renueva=null;const caduca=()=>{guardaSes(null);duda=null;set('caduca',1)};
async function llave(ya){if(!ses)throw new Error('sesion');if(!ya&&ses.exp-Date.now()>6e4)return ses.at;
  return renueva??=(async()=>{try{const g=get('google');if(g&&g.rt!==ses.rt){ses=g;if(g.exp-Date.now()>6e4)return g.at} // otra pestaña ya la ha renovado
    const r=await auth('token?grant_type=refresh_token',{refresh_token:ses.rt});if(r.status>=400&&r.status<500&&r.status!==429){caduca();throw new Error('sesion')}if(!r.ok)throw new Error(r.status);guardaSes(deJson(await r.json()));return ses.at}finally{renueva=null}})()}
async function pide(f,b){try{return await ojo(await RK.rpc(f,b,await llave()))}catch(e){if(e.st!==401)throw e;return ojo(await RK.rpc(f,b,await llave(true)))}}
function ojo(r){if(r.error==='sesion'){caduca();throw new Error('sesion')}return r}

// J lo pone el juego: fases() da lo de este equipo, aplica(estado) lo mezcla con lo de la nube y cambia() repinta el menú
export function conecta(j){J=j}
const hayAlgo=()=>J.fases().length>0||!!RK.apodo.get();
function recibe(st,limpio){const otro=st.jugador!==RK.quien();if(limpio)for(const k of SUYO)set(k,null);if(otro){RK.soy(st.jugador);set('puestos',null)}RK.apodo.set(st.apodo||(otro?'':RK.apodo.get()));ult=Date.now();
  if(cola)st={...st,sexo:cola.p_sexo??st.sexo,ropa:cola.p_ropa??st.ropa,nivel:cola.p_nivel??st.nivel};J.aplica(st);J.cambia(otro)}
const mio=()=>({p_fases:J.fases(),p_sexo:get('sexo')||null,p_ropa:get('ropa'),p_nivel:get('nivel2')});
async function abre(){const st=await pide('ct_entra',{p_jugador:RK.quien()});if(st.error)throw new Error(st.error);
  if(!st.nueva&&st.jugador!==RK.quien()&&hayAlgo()){duda=st;guardaSes({...ses,duda:1});return'duda'}
  if(ses.duda)guardaSes({...ses,duda:undefined});const nuevo=st.nueva||st.jugador===RK.quien(),ap=RK.apodo.get();recibe(st);if(ap&&!st.apodo&&st.nueva)await RK.apoda(ap).then(r=>r.ok&&RK.apodo.set(r.apodo)).catch(()=>{});if(nuevo)await sube(st.nueva?mio():{});return st.nueva?'nueva':'dentro'}
async function sube(o={}){const r=await pide('ct_guarda',{p_fases:J.fases(),...o});if(r.error==='cuenta'){caduca();throw new Error('sesion')} // la cuenta se borró desde otro equipo: no se vuelve a crear sola
  if(r.error)throw new Error(r.error);recibe(r);return r}

// al arrancar: termina la entrada si se viene de Google, o recoge lo que haya cambiado en otro equipo
export async function arranca(){if(vuelve){try{if(await canjea()!=='si')return'no'}catch(e){return'red'}try{return await abre()}catch(e){return e.message==='sesion'?'no':'red'}}
  if(!ses)return'';try{if(ses.duda){await abre();return''}await sube();return''}catch(e){console.warn("cuenta",e);J.cambia(false);return''}}
// después de cada carrera o de cambiar de piloto; si no hay red, lo recoge el siguiente intento, porque siempre se manda todo
export function guarda(o){if(!ses||ses.duda)return;cola={...cola,...o};clearTimeout(guarda.t);guarda.t=setTimeout(async()=>{const c=cola;cola=null;try{await sube(c)}catch(e){cola={...c,...cola}}},900)}
export async function decide(sumar){const st=duda;if(!st)return;if(sumar){const r=await pide('ct_guarda',{p_fases:J.fases(),p_otro:RK.quien()});if(r.error)throw new Error(r.error);duda=null;guardaSes({...ses,duda:undefined});recibe(r)}
  else{set('aparte',junto());duda=null;guardaSes({...ses,duda:undefined});recibe(st,true)}}
export const dudaDe=()=>duda?.apodo||'';
function vacia(){const a=get('aparte');set('aparte',null);guardaSes(null);duda=null;set('caduca',null);cola=null;clearTimeout(guarda.t);pon(a);J.cambia(true)}
export async function sale(){if(!ses)return;const tk=ses.at;if(!ses.duda)await sube(cola||{});else{duda=null;const s=ses;guardaSes(null);auth('logout?scope=local',null,s.at).catch(()=>{});J.cambia(false);return}
  auth('logout?scope=local',null,ses?.at||tk).catch(()=>{});vacia()}
export async function borra(){const r=await pide('ct_borra',{});if(r.error)throw new Error(r.error);set('aparte',null);vacia()}
