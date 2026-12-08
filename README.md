# طبخات الأسبوع

صفحات ثابتة (GitHub Pages) + قاعدة بيانات Supabase (مجانية، بدون تسجيل دخول، محمية بـ RLS).

| الصفحة | المسار | من وين بتقرا | لوين بتكتب |
|---|---|---|---|
| الرئيسية | `/` | — | — |
| التفضيلات | `prefs/` | `dishes` (الحالة «جديد») | `set_dish_status` |
| المنيو | `menu/` | `weeks` + `plan_slots` + `dishes` + `rules` | `choose_slot` ثم `approve_block` (وبعدها بيفتح تيليغرام للمشاركة) |
| تقارير الطبخ | `r/report.html?w=…&b=…` | `plan_slots` + وصفات `dishes` (بيتركّب لحاله لكل يومين) | `add_ratings` |

## قاعدة البيانات
- المشروع: `xlosbhrqobdohufthujb` (Supabase، الخطة المجانية). العنوان والمفتاح العام بـ `config.js`.
- `db/schema.sql` ثم `db/seed.sql` (الاتنين بينفع ينعادوا بدون ما يخرّبوا شي).
- إذا فضّيت `config.js`، الصفحات بترجع لملفات JSON القديمة (`data.json`, `prefs/pool.json`) ولـ Zapier.

`db/seed.sql` مولّد من `tools/make_seed.py` (من آخر نسخة من الشيت + `tools/*.json`).

## الوصفات
كل أكلة إلها وصفتها بجدول `dishes` (`ingredients`, `steps`, `prep`, `tip`, `portion`, `effort`, `youtube`)، بكميات لـ ٣ أشخاص لوجبة وحدة.
التقرير بيضرب الكميات بـ ٢ للخانات اللي بتغطي يومين، وبيجمع المكونات، وبيرتّب التحضير حسب يوم الطبخ.
لتعبئة وصفات: `select import_recipes($R$ ... $R$);` بالصيغة اللي بـ `tools/recipes/01_plan.txt`.
