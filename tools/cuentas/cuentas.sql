-- Costa Turbo: cuenta de Google (auth.users) unida a un jugador de la clasificación, y su progreso por fase
create table public.ct_cuentas (
  usuario uuid primary key references auth.users(id) on delete cascade,
  jugador uuid not null unique,
  sexo text check (sexo in ('m','f')),
  ropa smallint check (ropa between 0 and 9),
  nivel numeric(4,3) check (nivel between 0 and 1),
  creado timestamptz not null default now(),
  ultimo timestamptz not null default now()
);
create table public.ct_progreso (
  usuario uuid not null references public.ct_cuentas(usuario) on delete cascade,
  fase smallint not null check (fase between 0 and 60),
  prueba smallint not null references public.ct_pruebas(prueba),
  medalla smallint not null default 0 check (medalla between 0 and 3),
  sobra numeric(6,2) check (sobra between 0 and 900),
  puertas smallint check (puertas between 0 and 99),
  tiempo numeric(6,2) check (tiempo between 0 and 999),
  carrera smallint check (carrera between 1 and 6),
  vuelta numeric(6,2) check (vuelta between 1 and 999),
  actualizado timestamptz not null default now(),
  primary key (usuario, fase)
);
alter table public.ct_cuentas enable row level security;
alter table public.ct_progreso enable row level security;
revoke all on public.ct_cuentas, public.ct_progreso from public, anon, authenticated;

-- quién llama; null sin sesión o con una sesión anónima
create function public.ct_yo() returns uuid language sql stable security definer set search_path to '' as $$
  select case when coalesce((auth.jwt()->>'is_anonymous')::boolean, false) then null else auth.uid() end
$$;

create function public.ct_estado(p_usuario uuid) returns jsonb language sql stable security definer set search_path to '' as $$
  select jsonb_build_object('ok', true, 'jugador', c.jugador, 'apodo', j.apodo, 'sexo', c.sexo, 'ropa', c.ropa, 'nivel', c.nivel,
    'fases', coalesce((select jsonb_agg(jsonb_build_object('f', p.fase, 'p', p.prueba, 'm', p.medalla, 's', p.sobra, 'g', p.puertas, 't', p.tiempo, 'c', p.carrera, 'v', p.vuelta) order by p.fase)
      from public.ct_progreso p where p.usuario = c.usuario), '[]'::jsonb))
  from public.ct_cuentas c left join public.ct_jugadores j on j.jugador = c.jugador where c.usuario = p_usuario
$$;

-- entrar: la primera vez crea la cuenta y se queda con el jugador de este equipo; después devuelve la que ya hay
create function public.ct_entra(p_jugador uuid) returns jsonb language plpgsql security definer set search_path to '' as $$
declare u uuid := public.ct_yo(); n boolean := false;
begin
  if u is null then return jsonb_build_object('error','sesion'); end if;
  if not exists (select 1 from public.ct_cuentas where usuario = u) then
    insert into public.ct_cuentas (usuario, jugador) values (u, coalesce(p_jugador, gen_random_uuid())) on conflict do nothing;
    n := found;
    if not n then
      insert into public.ct_cuentas (usuario, jugador) values (u, gen_random_uuid()) on conflict do nothing;
      n := found;
    end if;
  end if;
  update public.ct_cuentas set ultimo = now() where usuario = u;
  return public.ct_estado(u) || jsonb_build_object('nueva', n);
exception when foreign_key_violation then return jsonb_build_object('error','sesion');
end $$;

-- guardar: une lo que manda el equipo con lo que ya hay, se queda siempre con lo mejor y devuelve el resultado
create function public.ct_guarda(p_fases jsonb default null, p_sexo text default null, p_ropa integer default null, p_nivel numeric default null, p_otro uuid default null)
returns jsonb language plpgsql security definer set search_path to '' as $$
declare u uuid := public.ct_yo(); yo uuid;
begin
  if u is null then return jsonb_build_object('error','sesion'); end if;
  select jugador into yo from public.ct_cuentas where usuario = u for update;
  if yo is null then return jsonb_build_object('error','cuenta'); end if;
  if p_fases is not null and (jsonb_typeof(p_fases) <> 'array' or jsonb_array_length(p_fases) > 60) then return jsonb_build_object('error','datos'); end if;

  -- marcas publicadas en este equipo antes de entrar, si ese jugador no es de otra cuenta
  if p_otro is not null and p_otro <> yo and exists (select 1 from public.ct_jugadores where jugador = p_otro)
     and not exists (select 1 from public.ct_cuentas where jugador = p_otro) then
    if exists (select 1 from public.ct_jugadores where jugador = yo) then
      insert into public.ct_crono as t (jugador, prueba, dia, meta, sobra, tiempo, puertas, aros, relojes, creado)
        select yo, o.prueba, o.dia, o.meta, o.sobra, o.tiempo, o.puertas, o.aros, o.relojes, o.creado from public.ct_crono o where o.jugador = p_otro
        on conflict (jugador, prueba, dia) do update set meta = excluded.meta, sobra = excluded.sobra, tiempo = excluded.tiempo, puertas = excluded.puertas,
          aros = excluded.aros, relojes = excluded.relojes, creado = excluded.creado
        where (excluded.meta, excluded.sobra, excluded.puertas) > (t.meta, t.sobra, t.puertas);
      delete from public.ct_jugadores where jugador = p_otro;
    else
      update public.ct_cuentas set jugador = p_otro where usuario = u;
    end if;
  end if;

  insert into public.ct_progreso as t (usuario, fase, prueba, medalla, sobra, puertas, tiempo, carrera, vuelta)
    select distinct on (x.f) u, x.f, x.p, coalesce(x.m,0), x.s, x.g, x.t, x.c, x.v
      from jsonb_to_recordset(coalesce(p_fases,'[]'::jsonb)) as x(f integer, p integer, m integer, s numeric, g integer, t numeric, c integer, v numeric)
    on conflict (usuario, fase) do update set
      medalla = greatest(t.medalla, excluded.medalla),
      carrera = least(t.carrera, excluded.carrera),
      vuelta = case when excluded.prueba > t.prueba then excluded.vuelta when excluded.prueba < t.prueba then t.vuelta else least(t.vuelta, excluded.vuelta) end,
      (prueba, sobra, puertas, tiempo) = (select r.prueba, r.sobra, r.puertas, r.tiempo from (values
          (t.prueba, t.sobra, t.puertas, t.tiempo, 1), (excluded.prueba, excluded.sobra, excluded.puertas, excluded.tiempo, 2)) as r(prueba, sobra, puertas, tiempo, n)
        order by r.prueba desc, r.sobra desc nulls last, r.puertas desc nulls last, r.n limit 1),
      actualizado = now();
  update public.ct_cuentas set sexo = coalesce(p_sexo, sexo), ropa = coalesce(p_ropa, ropa), nivel = coalesce(round(p_nivel,3), nivel), ultimo = now() where usuario = u;
  return public.ct_estado(u);
exception when check_violation or foreign_key_violation or not_null_violation or numeric_value_out_of_range or invalid_text_representation then
  return jsonb_build_object('error','datos');
end $$;

-- elegir o cambiar el apodo sin tener que publicar una marca
create function public.ct_apoda(p_jugador uuid, p_apodo text) returns jsonb language plpgsql security definer set search_path to '' as $$
declare a text := regexp_replace(trim(coalesce(p_apodo,'')), '\s+', ' ', 'g');
begin
  if p_jugador is null then return jsonb_build_object('error','datos'); end if;
  if char_length(a) < 2 or char_length(a) > 16 or a !~ '^[[:alnum:]áéíóúüñÁÉÍÓÚÜÑ _.\-]+$' then return jsonb_build_object('error','apodo'); end if;
  if not public.apodo_permitido(a) then return jsonb_build_object('error','apodo_no'); end if;
  if exists (select 1 from public.ct_jugadores where lower(apodo) = lower(a) and jugador <> p_jugador) then return jsonb_build_object('error','ocupado'); end if;
  insert into public.ct_jugadores (jugador, apodo) values (p_jugador, a) on conflict (jugador) do update set apodo = excluded.apodo;
  return jsonb_build_object('ok', true, 'apodo', a);
exception when unique_violation then return jsonb_build_object('error','ocupado');
end $$;

-- borrar: quita apodo, marcas y progreso; y también el acceso de Google si esa persona no usa Cruciescaño
create function public.ct_borra() returns jsonb language plpgsql security definer set search_path to '' as $$
declare u uuid := public.ct_yo();
begin
  if u is null then return jsonb_build_object('error','sesion'); end if;
  delete from public.ct_jugadores j using public.ct_cuentas c where c.usuario = u and j.jugador = c.jugador;
  delete from public.ct_cuentas where usuario = u;
  if not exists (select 1 from public.perfiles where id = u) and not exists (select 1 from public.resultados where user_id = u)
     and not exists (select 1 from public.partidas where user_id = u) and not exists (select 1 from public.push_subs where user_id = u)
     and not exists (select 1 from public.feedback where user_id = u) and not exists (select 1 from public.apodos_historial where user_id = u) then
    delete from auth.users where id = u;
  end if;
  return jsonb_build_object('ok', true);
end $$;

revoke all on function public.ct_yo(), public.ct_estado(uuid), public.ct_entra(uuid), public.ct_guarda(jsonb,text,integer,numeric,uuid), public.ct_apoda(uuid,text), public.ct_borra() from public, anon, authenticated, service_role;
grant execute on function public.ct_entra(uuid), public.ct_guarda(jsonb,text,integer,numeric,uuid), public.ct_borra() to authenticated;
grant execute on function public.ct_apoda(uuid,text) to anon, authenticated;
