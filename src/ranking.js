import {PRUEBA} from './world.js';
// Clasificación en línea del contrarreloj (Supabase). La clave es pública: la base solo admite estas funciones
export const BASE='https://kqceattxpviwufgognio.supabase.co/',URL_=BASE+'rest/v1/rpc/',KEY='sb_publishable_9ZEGzokPGI-aRMUy0D7Upg_eSq4lx-U';
const get=k=>{try{return JSON.parse(localStorage.getItem('marejada:'+k))}catch(e){return null}},set=(k,v)=>{try{localStorage.setItem('marejada:'+k,JSON.stringify(v))}catch(e){}};
// temporada: al subir el número, cada equipo aparta sus marcas, medallas y nivel de los rivales y empieza de cero; el apodo, el piloto y los ajustes se quedan
const TEMPORADA=2,STATS=['crono9','crono8','crono7','crono6','carreras7','vuelta7','medallas','puestos','nivel2','nivel'];
if(get('temporada')!==TEMPORADA){const v={},a=get('aparte');for(const k of STATS){const x=get(k);if(x!=null)v[k]=x;try{localStorage.removeItem('marejada:'+k)}catch(e){}if(a)delete a[k]}if(Object.keys(v).length)set('antes',v);if(a)set('aparte',a);set('temporada',TEMPORADA)}
const nuevo=()=>crypto.randomUUID?.()||'10000000-1000-4000-8000-100000000000'.replace(/[018]/g,c=>(+c^crypto.getRandomValues(new Uint8Array(1))[0]&15>>+c/4).toString(16));let id=get('jugador');
// el identificador del jugador es su llave: al entrar con Google pasa a ser el de su cuenta
export const quien=()=>id,soy=v=>{id=/^[0-9a-f-]{36}$/.test(v||'')?v:nuevo();set('jugador',id)};if(!/^[0-9a-f-]{36}$/.test(id||''))soy();
let mem='';export const apodo={get:()=>get('apodo')||mem,set:v=>{set('apodo',v);mem=v&&get('apodo')!==v?v:''}};
export async function rpc(f,b,tk){const c=new AbortController(),t=setTimeout(()=>c.abort(),8000);try{const r=await fetch(URL_+f,{method:'POST',headers:{apikey:KEY,'content-type':'application/json',...(tk&&{authorization:'Bearer '+tk})},body:JSON.stringify(b),signal:c.signal});if(!r.ok)throw Object.assign(new Error(r.status),{st:r.status});return await r.json()}finally{clearTimeout(t)}}
export const lista=(pr,hoy,n=20)=>rpc('ct_lista',{p_prueba:PRUEBA[pr].id,p_hoy:hoy,p_jugador:id,p_n:n});
export const envia=(ap,pr,c)=>rpc('ct_pon',{p_jugador:id,p_apodo:ap,p_prueba:PRUEBA[pr].id,p_meta:c.done===1,p_sobra:c.done===1?+c.left.toFixed(2):0,p_tiempo:+c.el.toFixed(2),p_puertas:c.pass,p_fallos:c.miss,p_aros:c.aros,p_relojes:c.relojes,p_rachas:c.rachas});
export const apoda=a=>rpc('ct_apoda',{p_jugador:id,p_apodo:a});
// apodo elegido sin conexión, todavía sin registrar
export const pend=v=>v===undefined?!!get('apodoP'):set('apodoP',v||null);
export const ERR={apodo:'El apodo debe tener entre 2 y 16 letras o números.',apodo_no:'Ese apodo no se admite. Prueba con otro.',ocupado:'Ese apodo ya lo usa otra persona. Prueba con otro.',espera:'Espera unos segundos y vuelve a publicar.',datos:'La marca no se ha podido validar.'};
export const RED='No se puede conectar con la clasificación. Tu marca sigue guardada en este ordenador.';
// pinta la lista; textContent siempre, porque los apodos los escribe la gente
export function pinta(ol,L){ol.replaceChildren(...L.map((r,i)=>{const li=document.createElement('li'),a=document.createElement('b'),n=document.createElement('span'),t=document.createElement('i');if(r.yo)li.className='me';if(i&&r.puesto-L[i-1].puesto>1)li.classList.add('salto');a.textContent=r.puesto;n.textContent=r.apodo;t.textContent=r.meta?(+r.sobra).toFixed(1).replace('.',',')+' s':r.puertas+' puertas';li.append(a,n,t);return li}))}
