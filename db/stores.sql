-- المحلات بقائمة التسوق — ١٢ كانون الأول ٢٠٢٦
-- اللحمة والسمك والخضار والفواكه من نستو دايماً، والباقي من مارك آند سيف.
-- عروض الفلايرات بتنحط كل أسبوع بـ shop_offers، وبتغلب على المحل التلقائي وبتطلع كسعر جنب الغرض.
-- الأغراض اليدوية: المحل نص مفتوح (مش قائمة)، وإذا فاضي بيتحدد لحاله.

update shop_rules set store = 'نستو'
 where store = 'ملحمة' or (store = 'هايبر' and category in ('خضار','خضرا وأعشاب','فواكه'));
update shop_rules set store = 'مارك آند سيف' where store = 'هايبر';

create table if not exists shop_offers(
  id bigserial primary key,
  week_id text not null references weeks(id) on delete cascade,
  pattern text not null,              -- regex على اسم الغرض، متل shop_rules
  store text not null check (length(store) between 1 and 40),
  price text not null default '' check (length(price) <= 60),
  prio int not null default 10);
alter table shop_offers enable row level security;
revoke all on shop_offers from anon, authenticated;

create or replace function shop_offer(p_week text, n text)
returns shop_offers language sql stable as $$
  select o from shop_offers o where o.week_id = p_week and n ~ o.pattern order by prio, id limit 1 $$;

-- محل الغرض اليدوي صار نص حر
alter table shopping_extras drop constraint if exists shopping_extras_store_check;
alter table shopping_extras add constraint shopping_extras_store_len check (store is null or length(store) between 1 and 40);

create or replace function norm_store(s text) returns text language sql immutable as $$
  select case when s is null or btrim(s) = '' then null
              when s ~* '(مارك|ماركت اند|mark)' then 'مارك آند سيف'
              when s ~* '(نستو|nesto)' then 'نستو'
              else btrim(s) end $$;

drop function if exists add_extra(text,text,text,text);
create function add_extra(p_week text, p_item text, p_qty text default '', p_store text default null)
returns bigint language plpgsql security definer set search_path to 'public' as $$
declare v bigint;
begin
  p_item := btrim(coalesce(p_item,'')); p_qty := btrim(coalesce(p_qty,'')); p_store := norm_store(p_store);
  if not exists (select 1 from weeks where id = p_week) or p_item = '' or length(p_item) > 120 or length(p_qty) > 60
     or length(coalesce(p_store,'')) > 40 then raise exception 'bad input'; end if;
  if (select count(*) from shopping_extras where week_id = p_week) >= 200 then raise exception 'too many'; end if;
  insert into shopping_extras(week_id, item, qty, store) values (p_week, p_item, p_qty, p_store) returning id into v;
  return v;
end $$;
grant execute on function add_extra(text,text,text,text) to anon, authenticated;

-- shopping_list: انضاف عمود offer، والمحل = العرض إذا في، وإلا القاعدة
drop function if exists shopping_list(text);
create function shopping_list(p_week text)
 returns table(item_key text, item text, unit text, amount numeric, note text, store text, category text,
               staple boolean, dishes text[], checked boolean, low boolean, offer text)
 language sql stable security definer set search_path to 'public' as $function$
  with ing as (
    select d.name dish, i->>'n' n,
           case when i->>'a' is null then '~' else coalesce(i->>'u','') end grp,
           case when i->>'a' is null then null else (i->>'a')::numeric * slot_mult(s.slot_key) * d.qty_factor end a,
           coalesce(i->>'t','') t
    from plan_slots s join dishes d on d.id = s.dish_id, jsonb_array_elements(d.ingredients) i
    where s.week_id = p_week and s.approved),
  g as (
    select n || '|' || grp k, n, nullif(grp,'~') u, round(sum(a), 2) a,
           string_agg(distinct nullif(t,''), '، ') t, array_agg(distinct dish) ds
    from ing group by n, grp),
  wk as (
    select g.k, g.n, coalesce(g.u,'') u, g.a, g.t, coalesce(o.store, r.store) store, r.category,
           r.staple and not coalesce(p.low, false) st, g.ds,
           coalesce(c.checked, false) ck, coalesce(p.low, false) lw, 0 srt, o.price ofr
    from g cross join lateral shop_rule(g.n) r
    left join lateral shop_offer(p_week, g.n) o on true
    left join pantry p on p.item = g.n
    left join shopping_checks c on c.week_id = p_week and c.item_key = g.k
    where r.store <> 'skip'),
  core as (
    select p.item || '|core' k, p.item n, '' u, null::numeric a, '' t, coalesce(o.store, r.store), r.category,
           not p.low st, '{}'::text[] ds, coalesce(c.checked, false) ck, p.low lw, p.sort srt, o.price
    from pantry p cross join lateral shop_rule(p.item) r
    left join lateral shop_offer(p_week, p.item) o on true
    left join shopping_checks c on c.week_id = p_week and c.item_key = p.item || '|core'
    where p.core and not exists (select 1 from wk where wk.n like p.item || '%')),
  ex as (  -- أغراض منضافة بإيدكم، مش من المنيو
    select 'x:' || e.id k, e.item n, '' u, null::numeric a, e.qty t,
           coalesce(e.store, o.store, case when r.store = 'skip' then 'مارك آند سيف' else r.store end) store,
           case when r.prio < 99 and r.store <> 'skip' then r.category else 'متفرقات' end category,
           false st, '{}'::text[] ds, coalesce(c.checked, false) ck, false lw, 0 srt,
           case when e.store is null then o.price end
    from shopping_extras e cross join lateral shop_rule(e.item) r
    left join lateral shop_offer(p_week, e.item) o on true
    left join shopping_checks c on c.week_id = p_week and c.item_key = 'x:' || e.id
    where e.week_id = p_week)
  select k, n, u, a, t, store, category, st, ds, ck, lw, nullif(ofr,'')
  from (select * from wk union all select * from core union all select * from ex) x
  order by (srt > 0) desc, srt, n
$function$;
grant execute on function shopping_list(text) to anon, authenticated;

-- عروض أسبوع ١٣ كانون الأول (فلايرات مارك آند سيف ونستو الطلّة، صالحة لـ ١٣/١٢)
insert into shop_offers(week_id, pattern, store, price) values
 ('w20261213','^لبن يوناني','مارك آند سيف','١٩٫٩٩ · حياتنا 0٪ ١ كغ'),
 ('w20261213','^بيض','مارك آند سيف','١٣٫٩٩ · ٣٠ حبة'),
 ('w20261213','^جبنة فيتا','مارك آند سيف','٥٫٩٩ · ٥٠٠ غ'),
 ('w20261213','^بذور شيا','مارك آند سيف','٩٫٩٩ · ٥٠٠ غ'),
 ('w20261213','^توت','مارك آند سيف','٩٫٩٩ · فريز مجمّد ٢×٤٠٠ غ'),
 ('w20261213','^زيت زيتون','مارك آند سيف','٣٤٫٩٩ · ٣ لتر'),
 ('w20261213','^(خبز )?تورتيلا','نستو','٤٫٩٩ · ٦ إنش'),
 ('w20261213','^ذرة حلوة','نستو','٦٫٩٩ · ٣ علب'),
 ('w20261213','^موزاريلا','نستو','١٠٫٩٩ · ٢×٢٠٠ غ'),
 ('w20261213','^عسل','نستو','٩٫٩٩ · ١ كغ'),
 ('w20261213','^أفوكادو','نستو','٩٫٩٩ / كغ'),
 ('w20261213','^جزر','نستو','٣٫٩٩ / كغ'),
 ('w20261213','^ملفوف أبيض','نستو','٢٫٩٩ / كغ'),
 ('w20261213','^موز($| )','نستو','٧٫٩٩ / كغ');
