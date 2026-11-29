-- Portales de México · esquema Supabase. Pegar completo en SQL Editor > Run.
create extension if not exists pgcrypto;
create table cities(id text primary key,name text not null,tagline text,lat numeric,lng numeric,domain text,active boolean default true);
create table categories(slug text primary key,label text not null,sort int default 0);
create table articles(id uuid primary key default gen_random_uuid(),city_id text references cities(id),category text references categories(slug),
 title text not null,subtitle text,body text,image text,source_name text,source_url text unique,
 is_manual boolean default false,priority int default 0,status text default 'published',published_at timestamptz default now());
create table sources(id uuid primary key default gen_random_uuid(),name text not null,url text not null,kind text default 'rss',
 city_id text references cities(id),category text references categories(slug),keywords text,active boolean default true,last_run timestamptz);
create table businesses(id uuid primary key default gen_random_uuid(),city_id text references cities(id),category text default 'bar',slug text not null,name text not null,
 template int default 1,plan text default 'free',logo text,cover text,description text,address text,lat numeric,lng numeric,hours text,phone text,
 instagram text,facebook text,whatsapp text,website text,facebook_embed text,lynk_url text,modules jsonb default '{}',owner_id uuid references auth.users,
 active boolean default true,featured boolean default false,unique(city_id,slug));
create table business_images(id uuid primary key default gen_random_uuid(),business_id uuid references businesses on delete cascade,url text not null,sort int default 0);
create table events(id uuid primary key default gen_random_uuid(),business_id uuid references businesses on delete cascade,city_id text references cities(id),title text not null,starts_at timestamptz,description text,image text);
create table promotions(id uuid primary key default gen_random_uuid(),business_id uuid references businesses on delete cascade,city_id text references cities(id),title text not null,body text,image text,starts_on date,ends_on date,active boolean default true);
create table ads(id uuid primary key default gen_random_uuid(),city_id text references cities(id),slot text not null,title text,image text,link text,active boolean default true,starts_on date,ends_on date);
create table users(id uuid primary key references auth.users on delete cascade,email text,role text default 'owner',business_id uuid references businesses);
create table settings(key text primary key,value text);

insert into cities values('ixtapa','Ixtapa','Ixtapa-Zihuatanejo, Gro.',17.67,-101.65,null,true),('acapulco','Acapulco','Acapulco, Gro.',16.85,-99.88,null,true),('lzc','Lázaro Cárdenas','Lázaro Cárdenas, Mich.',17.96,-102.2,null,true);
insert into categories values('local','Noticias locales',1),('nacional','Noticias nacionales',2),('internacional','Noticias internacionales',3),('ia','Inteligencia Artificial',4),('tecnologia','Avances tecnológicos',5),('ciberseguridad','Ciberseguridad',6),('sabias','¿Sabías que?',7),('tips','Consejos y tips',8),('turismo','Turismo',9);

-- Reglas comerciales: plan gratis = 5 fotos, pago = 10
create function limit_images() returns trigger language plpgsql as $$
declare n int; p text; lim int;
begin
 select plan into p from businesses where id=new.business_id;
 select count(*) into n from business_images where business_id=new.business_id;
 lim := 10;
 if p = 'free' then lim := 5; end if;
 if n >= lim then raise exception 'Limite de fotos del plan alcanzado'; end if;
 return new;
end $$;
create trigger t_limit before insert on business_images for each row execute function limit_images();

create function is_admin() returns boolean language sql security definer stable as $$ select exists(select 1 from users where id=auth.uid() and role='admin') $$;
create function owns(b uuid) returns boolean language sql security definer stable as $$ select exists(select 1 from businesses where id=b and owner_id=auth.uid()) $$;
-- El dueño edita contenido, NO plan, módulos, dueño ni estado (eso lo cambia solo el admin tras el pago)
create function lock_cols() returns trigger language plpgsql as $$ begin
 if not is_admin() then new.plan:=old.plan; new.modules:=old.modules; new.owner_id:=old.owner_id; new.active:=old.active; new.featured:=old.featured; end if; return new; end $$;
create trigger t_lock before update on businesses for each row execute function lock_cols();

do $$ declare t text; begin
 foreach t in array array['cities','categories','articles','sources','businesses','business_images','events','promotions','ads','users','settings'] loop
  execute format('alter table %I enable row level security',t);
  execute format('create policy "admin_all" on %I for all using (is_admin()) with check (is_admin())',t);
 end loop; end $$;
create policy pub_cities on cities for select using (true);
create policy pub_cat on categories for select using (true);
create policy pub_art on articles for select using (status='published');
create policy pub_biz on businesses for select using (active);
create policy pub_img on business_images for select using (true);
create policy pub_ev on events for select using (true);
create policy pub_pr on promotions for select using (active);
create policy pub_ads on ads for select using (active);
create policy pub_set on settings for select using (key like 'public\_%');
create policy me_user on users for select using (id=auth.uid());
create policy own_biz on businesses for update using (owner_id=auth.uid()) with check (owner_id=auth.uid());
create policy own_img on business_images for all using (owns(business_id)) with check (owns(business_id));
create policy own_ev on events for all using (owns(business_id)) with check (owns(business_id));
create policy own_pr on promotions for all using (owns(business_id)) with check (owns(business_id));
-- Primer admin: crea tu usuario en Authentication > Users, luego:
-- insert into users(id,email,role) values('<UUID_DEL_USUARIO>','tu@correo.com','admin');
