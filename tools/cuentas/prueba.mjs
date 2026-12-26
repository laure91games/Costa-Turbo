// node prueba.mjs (necesita: npm i @electric-sql/pglite)
import {PGlite} from '@electric-sql/pglite';import fs from 'fs';
const d=new PGlite();const x=q=>d.exec(q);
await x(`create role anon; create role authenticated; create role service_role; create schema auth;
create table auth.users(id uuid primary key,email text);
create function auth.jwt() returns jsonb language sql stable as $$ select coalesce(nullif(current_setting('request.jwt',true),''),'{}')::jsonb $$;
create function auth.uid() returns uuid language sql stable as $$ select nullif(auth.jwt()->>'sub','')::uuid $$;
grant usage on schema auth,public to anon,authenticated;
create function public.apodo_permitido(p text) returns boolean language sql immutable as $$ select lower(p) not like '%mierda%' $$;
create table public.perfiles(id uuid); create table public.resultados(user_id uuid); create table public.partidas(user_id uuid); create table public.push_subs(user_id uuid); create table public.feedback(user_id uuid); create table public.apodos_historial(user_id uuid);
create table public.ct_pruebas(prueba smallint primary key);insert into public.ct_pruebas select generate_series(1,26);
create table public.ct_jugadores(jugador uuid primary key,apodo text not null,creado timestamptz not null default now(),ultimo timestamptz not null default now());create unique index on public.ct_jugadores(lower(apodo));
create table public.ct_crono(jugador uuid references public.ct_jugadores on delete cascade,prueba smallint references public.ct_pruebas,dia date,meta boolean,sobra numeric(6,2),tiempo numeric(6,2),puertas smallint,aros smallint,relojes smallint,creado timestamptz not null default now(),primary key(jugador,prueba,dia));
alter default privileges in schema public grant execute on functions to anon,authenticated,service_role;`);
await x(fs.readFileSync(new URL('./cuentas.sql',import.meta.url),'utf8'));
const U=n=>`00000000-0000-4000-8000-0000000000${n}`,A=U('a1'),B=U('b1'),P=U('c1'),Q=U('c2'),Z=U('c3');
await x(`insert into auth.users values('${A}','a'),('${B}','b')`);
const como=async(u,f,args,rol='authenticated',an=false)=>{await x(`set request.jwt='${u?JSON.stringify({sub:u,is_anonymous:an}):''}';set role ${rol}`);try{const k=Object.keys(args);return (await d.query(`select public.${f}(${k.map((q,i)=>q+'=>$'+(i+1)).join(',')}) r`,k.map(q=>q==='p_fases'&&args[q]?JSON.stringify(args[q]):args[q]))).rows[0].r}catch(e){return 'EXC '+e.message}finally{await x('reset role')}};
let ok=0,ko=0;const es=(n,c,v)=>{c?ok++:(ko++,console.log('MAL',n,JSON.stringify(v)))};let r;
r=await como(null,'ct_entra',{p_jugador:P},'anon');es('anon no entra',/permission/.test(r),r);
r=await como(null,'ct_entra',{p_jugador:P});es('sin sesión',r.error==='sesion',r);
r=await como(A,'ct_entra',{p_jugador:P},'authenticated',true);es('anónima',r.error==='sesion',r);
r=await como(null,'ct_apoda',{p_jugador:P,p_apodo:'  Laure  91 '},'anon');es('apodo',r.apodo==='Laure 91',r);
r=await como(null,'ct_apoda',{p_jugador:Q,p_apodo:'laure 91'},'anon');es('ocupado',r.error==='ocupado',r);
r=await como(null,'ct_apoda',{p_jugador:Q,p_apodo:'mierda x'},'anon');es('feo',r.error==='apodo_no',r);
r=await como(null,'ct_apoda',{p_jugador:Q,p_apodo:'<b>'},'anon');es('raro',r.error==='apodo',r);
r=await como(A,'ct_guarda',{p_sexo:'f'});es('sin cuenta',r.error==='cuenta',r);
r=await como(A,'ct_entra',{p_jugador:P});es('nueva',r.nueva===true&&r.jugador===P&&r.apodo==='Laure 91'&&r.fases.length===0,r);
r=await como(A,'ct_entra',{p_jugador:Q});es('ya existe',r.nueva===false&&r.jugador===P,r);
r=await como(A,'ct_guarda',{p_fases:[{f:0,p:20,m:2,s:12.5,g:24,t:100,c:3},{f:8,p:26,m:0,s:0,g:9,t:40,v:80.5}],p_sexo:'f',p_ropa:2,p_nivel:.51});es('guarda',r.ok&&r.fases.length===2&&r.fases[0].s===12.5&&r.sexo==='f'&&r.nivel===.51,r);
r=await como(A,'ct_guarda',{p_fases:[{f:0,p:20,m:1,s:5,g:26,t:90,c:1},{f:8,p:26,m:3,s:22,g:27,t:120,v:90}]});es('lo mejor',r.fases[0].s===12.5&&r.fases[0].t===100&&r.fases[0].m===2&&r.fases[0].c===1&&r.fases[1].s===22&&r.fases[1].v===80.5&&r.sexo==='f',r);
r=await como(A,'ct_guarda',{p_fases:[{f:0,p:22,m:0,s:null,g:null,t:null,c:4}]});es('circuito nuevo',r.fases[0].p===22&&r.fases[0].s===null&&r.fases[0].m===2&&r.fases[0].c===1,r);
r=await como(A,'ct_guarda',{p_fases:[{f:0,p:20,m:3,s:99,g:9,t:9}]});es('circuito viejo',r.fases[0].p===22&&r.fases[0].s===null&&r.fases[0].m===3,r);
for(const[n,f]of[['medalla 9',{f:1,p:20,m:9}],['prueba',{f:1,p:99,m:1}],['sin prueba',{f:1,m:1}],['fase',{f:900,p:20}],['texto',{f:'a',p:20}],['enorme',{f:1,p:20,s:1e9}]]){r=await como(A,'ct_guarda',{p_fases:[f]});es(n,r.error==='datos',r)}
r=await como(A,'ct_guarda',{p_fases:{a:1}});es('objeto',r.error==='datos',r);r=await como(A,'ct_guarda',{p_sexo:'x'});es('sexo',r.error==='datos',r);
r=await como(A,'ct_guarda',{p_fases:[{f:3,p:20,m:1},{f:3,p:20,m:1}]});es('repetida',r.ok,r);
// sumar marcas de otro equipo
await x(`insert into ct_jugadores values('${Q}','Movil');insert into ct_crono values('${P}',20,'2026-12-01',true,5,90,24,1,1),('${Q}',20,'2026-12-01',true,9,90,24,1,1),('${Q}',26,'2026-12-02',false,0,30,5,1,1)`);
r=await como(A,'ct_guarda',{p_otro:Q});es('suma',r.ok&&r.jugador===P&&r.apodo==='Laure 91',r);
let c=(await d.query(`select jugador,prueba,sobra from ct_crono order by prueba`)).rows;es('marcas',c.length===2&&c.every(q=>q.jugador===P)&&+c[0].sobra===9,c);es('fuera Movil',(await d.query(`select 1 from ct_jugadores where jugador='${Q}'`)).rows.length===0);
// otra cuenta no puede quedarse con el jugador de A
r=await como(B,'ct_entra',{p_jugador:P});es('B propio',r.nueva===true&&r.jugador!==P,r);
r=await como(B,'ct_guarda',{p_otro:P});es('B no roba',r.ok&&r.jugador!==P&&r.apodo===null,r);
await x(`insert into ct_jugadores values('${Z}','Zeta');insert into ct_crono values('${Z}',21,'2026-12-01',true,5,90,24,1,1)`);
r=await como(B,'ct_guarda',{p_otro:Z});es('B sin apodo adopta',r.jugador===Z&&r.apodo==='Zeta',r);
for(const t of['ct_cuentas','ct_progreso'])for(const q of['anon','authenticated']){await x('set role '+q);let e='';try{await d.query('select * from public.'+t)}catch(z){e=z.message}await x('reset role');es('cerrada '+t,/permission/.test(e),e)}
for(const f of["ct_yo()","ct_estado('"+A+"')"]){await x('set role authenticated');let e='';try{await d.query('select public.'+f)}catch(z){e=z.message}await x('reset role');es('interna '+f,/permission/.test(e),e)}
await x(`insert into perfiles values('${A}')`);
r=await como(A,'ct_borra',{});es('borra',r.ok,r);es('A sigue en Google',(await d.query(`select 1 from auth.users where id='${A}'`)).rows.length===1);es('A sin marcas',(await d.query(`select 1 from ct_crono where jugador='${P}'`)).rows.length===0);
r=await como(B,'ct_borra',{});es('B fuera',(await d.query(`select 1 from auth.users where id='${B}'`)).rows.length===0);es('vacío',(await d.query('select 1 from ct_cuentas union all select 1 from ct_progreso')).rows.length===0);
r=await como(B,'ct_entra',{p_jugador:Z});es('B token viejo',r.error==='sesion',r);
console.log('bien',ok,'mal',ko);
