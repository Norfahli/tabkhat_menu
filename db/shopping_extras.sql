-- أغراض بتنضاف لقائمة التسوق بالإيد (مش من المنيو) — ١٠ كانون الأول ٢٠٢٦
-- كل غرض إله أسبوع، وبيتصنّف لحاله بـ shop_rule. بيظهر بـ shopping_list() بمفتاح 'x:<id>'.
create table if not exists shopping_extras(
  id bigserial primary key,
  week_id text not null references weeks(id) on delete cascade,
  item text not null check (length(item) between 1 and 120),
  qty text not null default '' check (length(qty) <= 60),
  store text check (store in ('ملحمة','هايبر')),
  created_at timestamptz not null default now());
alter table shopping_extras enable row level security;
revoke all on shopping_extras from anon, authenticated;
-- add_extra(week, item, qty, store?) و del_extra(id): security definer، والصفحات بتنادي عليهن بس.
-- shopping_list(): نفس pantry_core.sql + CTE «ex» للأغراض اليدوية (النسخة الحية بالداتابيز).

create or replace function add_extra(p_week text, p_item text, p_qty text default '', p_store text default null)
returns bigint language plpgsql security definer set search_path to 'public' as $$
declare v bigint;
begin
  p_item := btrim(coalesce(p_item,'')); p_qty := btrim(coalesce(p_qty,''));
  if not exists (select 1 from weeks where id = p_week) or p_item = '' or length(p_item) > 120 or length(p_qty) > 60
     or (p_store is not null and p_store not in ('ملحمة','هايبر')) then raise exception 'bad input'; end if;
  if (select count(*) from shopping_extras where week_id = p_week) >= 200 then raise exception 'too many'; end if;
  insert into shopping_extras(week_id, item, qty, store) values (p_week, p_item, p_qty, p_store) returning id into v;
  return v;
end $$;

create or replace function del_extra(p_id bigint)
returns void language plpgsql security definer set search_path to 'public' as $$
declare w text;
begin
  delete from shopping_extras where id = p_id returning week_id into w;
  if w is not null then delete from shopping_checks where week_id = w and item_key = 'x:' || p_id; end if;
end $$;
grant execute on function add_extra(text,text,text,text), del_extra(bigint) to anon, authenticated;

-- بـ shopping_list() انضاف هالـ CTE وانضم بـ union all:
--  ex as (select 'x:'||e.id k, e.item n, '' u, null::numeric a, e.qty t,
--         coalesce(e.store, case when r.store in ('ملحمة','هايبر') then r.store else 'هايبر' end) store,
--         r.category (أو 'متفرقات')، false st, '{}' ds, checked من shopping_checks, false lw, 0 srt
--         from shopping_extras e cross join lateral shop_rule(e.item) r where e.week_id = p_week)
