-- طبخات الأسبوع — قاعدة البيانات (Supabase / PostgreSQL)
-- بينفع ينشغّل أكتر من مرة بدون ما يخرّب شي (بعدو شغّل db/seed.sql). بيعمل الجداول والقيود والفهارس وسياسات الأمان (RLS).
-- الصفحات بتستعمل المفتاح العام (anon) فقط: قراءة كل شي، وتعديل محدود عن طريق دوال (RPC).
-- الإضافة والمسح الكامل بيصيروا من لوحة Supabase أو من Claude بس.

-- ───────────── الأصناف ─────────────
create table if not exists dishes (
  id          bigint generated always as identity primary key,
  meal        text not null check (meal in ('فطور','غدا','عشا','سمك','سلطة')),
  name        text not null unique,
  cuisine     text not null default '',
  protein     text not null default '',
  status      text not null default 'جديد' check (status in ('مفضلة','ما جربها','جديد','مرفوضة')),
  source      text not null default '',
  added_on    date not null default current_date,
  prep_min    int check (prep_min is null or prep_min between 0 and 600),
  note        text not null default '',
  image_url   text not null default '',
  health      text not null default 'أصفر' check (health in ('أخضر','أصفر','أحمر')),
  swap        text not null default '',          -- نسخة أخف للأكلات التقيلة
  img_query   text not null default '',          -- كلمات البحث عن صورة إذا ما في image_url
  updated_at  timestamptz not null default now()
);
alter table dishes add column if not exists img_query text not null default '';
create index if not exists dishes_status_idx on dishes (status);
create index if not exists dishes_meal_protein_idx on dishes (meal, protein);

-- ───────────── القواعد ─────────────
create table if not exists rules (
  key    text primary key,
  value  text not null,
  note   text not null default ''
);

-- ───────────── الأسابيع والخانات ─────────────
create table if not exists weeks (
  id         text primary key,               -- مثال: w20261213
  title      text not null,                  -- منيو أسبوع ١٣ – ١٨ كانون الأول
  starts_on  date not null
);

create table if not exists plan_slots (
  week_id    text not null references weeks(id) on delete cascade,
  slot_key   text not null,                  -- sun_bf, mon_lun, tw_din ...
  block      text not null check (block in ('b1','b2','b3')),
  position   int  not null default 0,
  title      text not null,
  subtitle   text not null default '',
  list_key   text not null,                  -- BF, FISH, CH_MAIN, CH_DIN, MEAT_MAIN, MEAT_DIN, SAL
  lunch_slot text,                           -- للعشا: خانة الغدا اللي لازم يمشي معها
  dish_id    bigint references dishes(id) on delete set null,
  approved   boolean not null default false,
  updated_at timestamptz not null default now(),
  primary key (week_id, slot_key)
);

-- ───────────── التقييمات ─────────────
create table if not exists ratings (
  id        bigint generated always as identity primary key,
  rated_on  date not null default current_date,
  week_id   text references weeks(id) on delete set null,
  dish_id   bigint not null references dishes(id) on delete cascade,
  stars     int not null check (stars between 1 and 5),
  note      text not null default ''
);
create index if not exists ratings_dish_idx on ratings (dish_id);

-- ───────────── المونة (بدون جرد: كل شي معتبر موجود لحتى ينكبس «خلص») ─────────────
create table if not exists pantry (
  id        bigint generated always as identity primary key,
  item      text not null unique,
  category  text not null default '',
  unit      text not null default '',
  core      boolean not null default false,  -- مونة أساسية: بتظهر دايماً بقسم المونة
  sort      int not null default 0,
  updated_at timestamptz not null default now()
);

-- ───────────── الأمان (RLS) ─────────────
alter table dishes     enable row level security;
alter table rules      enable row level security;
alter table weeks      enable row level security;
alter table plan_slots enable row level security;
alter table ratings    enable row level security;
alter table pantry     enable row level security;

-- القراءة مسموحة للصفحات
drop policy if exists "read dishes" on dishes;
create policy "read dishes" on dishes for select to anon using (true);
drop policy if exists "read rules" on rules;
create policy "read rules" on rules for select to anon using (true);
drop policy if exists "read weeks" on weeks;
create policy "read weeks" on weeks for select to anon using (true);
drop policy if exists "read plan_slots" on plan_slots;
create policy "read plan_slots" on plan_slots for select to anon using (true);
drop policy if exists "read ratings" on ratings;
create policy "read ratings" on ratings for select to anon using (true);
drop policy if exists "read pantry" on pantry;
create policy "read pantry" on pantry for select to anon using (true);
-- ما في سياسات كتابة للـ anon: الكتابة بس عن طريق الدوال تحت.
grant usage on schema public to anon;
grant select on dishes, rules, weeks, plan_slots, ratings, pantry to anon;
revoke insert, update, delete, truncate on dishes, rules, weeks, plan_slots, ratings, pantry from anon, authenticated;

-- لايك / دسلايك من صفحة التفضيلات
create or replace function set_dish_status(p_names text[], p_status text[])
returns int language plpgsql security definer set search_path = public as $$
declare n int := 0; i int;
begin
  if coalesce(array_length(p_names,1),0) = 0 or array_length(p_names,1) <> array_length(p_status,1)
     or array_length(p_names,1) > 100 then
    raise exception 'bad input';
  end if;
  for i in 1..array_length(p_names,1) loop
    if p_status[i] not in ('مفضلة','مرفوضة') then raise exception 'bad status'; end if;
    update dishes set status = p_status[i], added_on = current_date, updated_at = now()
     where name = p_names[i];
    if found then n := n + 1; end if;
  end loop;
  return n;
end $$;

-- اختيار صنف لخانة بالمنيو (ما بيقدر يغيّر خانة معتمدة)
create or replace function choose_slot(p_week text, p_slot text, p_dish bigint)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from dishes where id = p_dish and status in ('مفضلة','ما جربها')) then
    raise exception 'dish not allowed';
  end if;
  update plan_slots set dish_id = p_dish, updated_at = now()
   where week_id = p_week and slot_key = p_slot and approved = false;
end $$;

-- اعتماد بلوك كامل (يومين) بعد الإرسال
create or replace function approve_block(p_week text, p_block text)
returns int language plpgsql security definer set search_path = public as $$
declare n int;
begin
  update plan_slots set approved = true, updated_at = now()
   where week_id = p_week and block = p_block and dish_id is not null and approved = false;
  get diagnostics n = row_count;
  return n;
end $$;

-- تقييم طبخات من صفحة التقرير
create or replace function add_ratings(p_week text, p_dishes bigint[], p_stars int[])
returns int language plpgsql security definer set search_path = public as $$
declare n int := 0; i int;
begin
  if coalesce(array_length(p_dishes,1),0) = 0 or array_length(p_dishes,1) <> array_length(p_stars,1)
     or array_length(p_dishes,1) > 30 then
    raise exception 'bad input';
  end if;
  for i in 1..array_length(p_dishes,1) loop
    if p_stars[i] between 1 and 5 then
      insert into ratings (week_id, dish_id, stars) values (p_week, p_dishes[i], p_stars[i]);
      n := n + 1;
    end if;
  end loop;
  return n;
end $$;

revoke all on function set_dish_status(text[], text[]) from public;
revoke all on function choose_slot(text, text, bigint) from public;
revoke all on function approve_block(text, text) from public;
revoke all on function add_ratings(text, bigint[], int[]) from public;
grant execute on function set_dish_status(text[], text[]) to anon;
grant execute on function choose_slot(text, text, bigint) to anon;
grant execute on function approve_block(text, text) to anon;
grant execute on function add_ratings(text, bigint[], int[]) to anon;

-- ───────────── الوصفات (مرة وحدة لكل أكلة، والتقرير بيقرا منها) ─────────────
alter table dishes add column if not exists ingredients jsonb not null default '[]'::jsonb; -- [{n,a,u,t}] لـ ٣ أشخاص، وجبة وحدة
alter table dishes add column if not exists steps jsonb not null default '[]'::jsonb;       -- خطوات بدون كميات
alter table dishes add column if not exists prep jsonb not null default '[]'::jsonb;        -- [{t, d}] d=-1 قبل بيوم، 0 يوم التحضير
alter table dishes add column if not exists tip text not null default '';
alter table dishes add column if not exists portion text not null default '';
alter table dishes add column if not exists effort text not null default '';
alter table dishes add column if not exists youtube jsonb not null default '[]'::jsonb;     -- [[عنوان, كلمات بحث]]
alter table dishes add column if not exists recipe_on date;
-- import_recipes(text): بتقرا الصيغة المختصرة (شوف tools/recipes/01_plan.txt) وبتعبّي الأعمدة. مسكّرة عن الصفحات.
-- ما في أكلة بتدخل التفضيلات أو المنيو بدون وصفتها كاملة (إلا المرفوضة)
alter table dishes drop constraint if exists dish_has_recipe;
alter table dishes add constraint dish_has_recipe check (status = 'مرفوضة' or (jsonb_array_length(ingredients) > 0 and jsonb_array_length(steps) > 0));

-- ───────────── النظام الكامل (ecosystem) ─────────────
-- الكود الكامل بـ db/ecosystem.sql (مطبّق على Supabase كـ migrations: ecosystem_core, unlock_block)
