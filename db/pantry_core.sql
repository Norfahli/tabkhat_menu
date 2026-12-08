-- إلغاء الجرد (٩ كانون الأول ٢٠٢٦): المونة معتبرة موجودة دايماً، وزر «خلص» بيرفعها لقائمة التسوق
alter table pantry drop column if exists qty, drop column if exists min_qty, drop column if exists used;
alter table pantry add column if not exists core boolean not null default false;
alter table pantry add column if not exists sort int not null default 0;

insert into pantry(item, core, sort) values
 ('رز',true,1),('سكر',true,2),('زيت قلي',true,3),('زيتون',true,4),('سمن حيواني',true,5),('بهارات',true,6)
on conflict (item) do update set core = true, sort = excluded.sort;

delete from shop_rules where prio in (15,16,17);
insert into shop_rules(prio, pattern, store, category, staple) values
 (15,'^(رز)','هايبر','حبوب ومعكرونة',true),
 (16,'^(زيتون)','هايبر','معلبات وصوصات',true),
 (17,'^(سكر|سمن)','هايبر','صوصات ومونة',true);

-- shopping_list(): نفس القديمة + صفوف المونة الأساسية (item_key = 'اسم|core') إذا ما في مكوّن بيبلش باسمها هالأسبوع
