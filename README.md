# طبخات الأسبوع

صفحات ثابتة (GitHub Pages) + قاعدة بيانات Supabase (مجانية، بدون تسجيل دخول، محمية بـ RLS).

| الصفحة | المسار | من وين بتقرا | لوين بتكتب |
|---|---|---|---|
| الرئيسية | `/` | — | — |
| التفضيلات | `prefs/` | `dishes` (الحالة «جديد») | `set_dish_status` |
| المنيو | `menu/` | `weeks` + `plan_slots` + `dishes` + `rules` | `choose_slot` ثم `approve_block` (وبعدها بيفتح تيليغرام) |
| تقارير الطبخ | `r/` | ملفات `r/*.json` | `add_ratings` |

## التشغيل لأول مرة
1. بمشروع Supabase: SQL Editor ← شغّل `db/schema.sql` وبعدو `db/seed.sql` (الاتنين بينفع ينعادوا).
2. حط عنوان المشروع والمفتاح العام (anon) بـ `config.js`.
3. طول ما `config.js` فاضي، الصفحات بتضل شغالة من ملفات JSON القديمة (`data.json`, `prefs/pool.json`) ومن Zapier.

`db/seed.sql` مولّد من `tools/make_seed.py` (من آخر نسخة من الشيت + `tools/*.json`).
