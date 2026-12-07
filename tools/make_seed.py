"""Write db/seed.sql from the last Google Sheet snapshot and the JSON files in tools/.
Run from the repo root:  python3 tools/make_seed.py
The seed is safe to re-run: dishes/rules are upserted by name/key, slots by (week, slot)."""
import json, os
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "")
L = lambda f: json.load(open(T + f, encoding="utf-8"))
rows, rules, fixed, queries, health, approved = (L(f) for f in
    ("sheet_snapshot.json", "rules.json", "fixed_img.json", "queries.json", "health.json", "approved.json"))
FIX = {"ستيك غنم مع بطاطا بالفرن": "لحمة", "قورمه سبزي": "لحمة", "معكرونة بولونيز": "لحمة"}
q = lambda v: "'" + str(v).replace("'", "''") + "'"
out = ["-- طبخات الأسبوع — البيانات الأولى (مولّد من tools/make_seed.py، لا تعدّله بإيدك)", "begin;", ""]

vals = []
for r in rows:
    meal, name, cuisine, protein, status, source, date, prep, note, img, hl = (r + [""] * 11)[:11]
    vals.append("(" + ", ".join([q(meal), q(name), q(cuisine), q(FIX.get(name, protein)), q(status), q(source),
        q(date) + "::date" if date else "current_date", prep if str(prep).isdigit() else "null", q(note),
        q(img or fixed.get(name, "")), q(hl or "أصفر"), q(health["swap"].get(name, "")), q(queries.get(name, ""))]) + ")")
out += ["insert into dishes (meal, name, cuisine, protein, status, source, added_on, prep_min, note, image_url, health, swap, img_query) values",
        ",\n".join(vals),
        "on conflict (name) do update set meal=excluded.meal, cuisine=excluded.cuisine, protein=excluded.protein, status=excluded.status,",
        "  source=excluded.source, added_on=excluded.added_on, prep_min=excluded.prep_min, note=excluded.note, image_url=excluded.image_url,",
        "  health=excluded.health, swap=excluded.swap, img_query=excluded.img_query, updated_at=now();", ""]

out += ["insert into rules (key, value) values", ",\n".join(f"({q(k)}, {q(v)})" for k, v in rules.items()),
        "on conflict (key) do update set value = excluded.value;", ""]

out += ["insert into weeks (id, title, starts_on) values ('w20261213', 'منيو أسبوع ١٣ – ١٨ كانون الأول', '2026-12-13')",
        "on conflict (id) do update set title = excluded.title, starts_on = excluded.starts_on;", ""]
SLOTS = [  # block, key, title, subtitle, list, lunch_slot
 ("b1", "sun_bf", "فطور الأحد", "يومي، نص ساعة", "BF", None), ("b1", "sun_din", "غدا الأحد: سمك", "مع بطاطا وسلطة", "FISH", None),
 ("b1", "mon_bf", "فطور الاثنين", "يومي، نص ساعة", "BF", None), ("b1", "mon_lun", "غدا الاثنين للشغل: دجاج", "بينطبخ الأحد", "CH_MAIN", None),
 ("b1", "mon_din", "عشا الاثنين: دجاج", "من نفس دجاج الغدا", "CH_DIN", "mon_lun"), ("b1", "sm_sal", "سلطة الأحد والاثنين", "", "SAL", None),
 ("b2", "tue_bf", "فطور الثلاثاء", "يومي، نص ساعة", "BF", None), ("b2", "wed_bf", "فطور الأربعاء", "يومي، نص ساعة", "BF", None),
 ("b2", "tw_lun", "غدا الثلاثاء والأربعاء: لحمة", "بيكفي يومين · بينطبخ الاثنين مسا", "MEAT_MAIN", None),
 ("b2", "tw_din", "عشا الثلاثاء والأربعاء: لحمة", "بيكفي يومين، ومن نفس لحمة الغدا", "MEAT_DIN", "tw_lun"),
 ("b2", "tw_sal", "سلطة الثلاثاء والأربعاء", "", "SAL", None),
 ("b3", "thu_bf", "فطور الخميس", "يومي، نص ساعة", "BF", None), ("b3", "fri_bf", "فطور الجمعة", "يومي، نص ساعة", "BF", None),
 ("b3", "tf_lun", "غدا الخميس والجمعة: دجاج", "دجاج فريش مجمّد · بينطبخ الأربعاء مسا", "CH_MAIN", None),
 ("b3", "tf_din", "عشا الخميس والجمعة: دجاج", "من نفس دجاج الغدا، وبلا لحمة", "CH_DIN", "tf_lun"),
 ("b3", "tf_sal", "سلطة الخميس والجمعة", "", "SAL", None)]
sv = []
for i, (b, k, t, s, lk, lun) in enumerate(SLOTS):
    a = approved.get(k)
    sv.append(f"('w20261213', {q(k)}, {q(b)}, {i}, {q(t)}, {q(s)}, {q(lk)}, {q(lun) if lun else 'null'}, "
              + (f"(select id from dishes where name = {q(a)}), true)" if a else "null, false)"))
out += ["insert into plan_slots (week_id, slot_key, block, position, title, subtitle, list_key, lunch_slot, dish_id, approved) values",
        ",\n".join(sv),
        "on conflict (week_id, slot_key) do update set block=excluded.block, position=excluded.position, title=excluded.title,",
        "  subtitle=excluded.subtitle, list_key=excluded.list_key, lunch_slot=excluded.lunch_slot,",
        "  dish_id=coalesce(plan_slots.dish_id, excluded.dish_id), approved=plan_slots.approved or excluded.approved;", "",
        "commit;", ""]
open(os.path.join(T, "..", "db", "seed.sql"), "w", encoding="utf-8").write("\n".join(out))
print(len(vals), "dishes,", len(rules), "rules,", len(sv), "slots,", len(approved), "approved")
