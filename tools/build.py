"""Build data.json for the weekly menu from the sheet rows (rows12.json + daily rows below)."""
import json, datetime

# The sheet «قائمة الأصناف» is the database: meal, name, cuisine, protein, status, source, date, prep, note, image.
# sheet_snapshot.json is a fresh copy of rows 2.. (refreshed from the sheet before every build).
rows = json.load(open("sheet_snapshot.json"))
FIX = {"ستيك غنم مع بطاطا بالفرن": "لحمة", "قورمه سبزي": "لحمة", "معكرونة بولونيز": "لحمة"}
def cell(r, i): return r[i] if len(r) > i else ""
items = []
for r in rows:
    prep = cell(r, 7)
    items.append(dict(meal=cell(r, 0), name=cell(r, 1), cuisine=cell(r, 2), protein=FIX.get(cell(r, 1), cell(r, 3)),
                      status=cell(r, 4), prep=int(prep) if str(prep).isdigit() else 0, img=cell(r, 9), health=cell(r, 10)))
# ---- rules (from التفضيلات) ----
RULES = json.load(open("rules.json"))   # copy of the «القواعد» tab
split = lambda v: [x.strip() for x in v.replace("،", ",").split(",") if x.strip()]
today = datetime.date.today()
NO_LEVANT = bool(RULES.get("المنع لحد")) and today <= datetime.date.fromisoformat(RULES["المنع لحد"])
LEVANT = set(split(RULES.get("مطابخ ممنوعة", "")))
ORDER = split(RULES.get("ترتيب المطابخ", ""))
STAT = {st: n for n, st in enumerate(split(RULES.get("حالات المنيو", "مفضلة، ما جربها")))}

def ok(i):
    if i["status"] not in STAT: return False
    if NO_LEVANT and i["cuisine"] in LEVANT: return False
    return True
def key(i):
    return (STAT[i["status"]], ORDER.index(i["cuisine"]) if i["cuisine"] in ORDER else 99)
def pick(f, tag=""):
    return [dict(name=i["name"], cuisine=i["cuisine"], protein=i["protein"], tag=tag or {"مفضلة": "", "ما جربها": "ما جربناها"}[i["status"]])
            for i in sorted(filter(lambda i: ok(i) and f(i), items), key=key)]
def hidden(f):  # liked dishes hidden by the temporary no-Levantine rule
    return sum(1 for i in items if i["status"] in STAT and NO_LEVANT and i["cuisine"] in LEVANT and f(i))
NEUTRAL = lambda i: i["meal"] == "عشا" and i["protein"] not in ("دجاج", "لحمة")

F = {
 "BF": lambda i: i["meal"] == "فطور" and (i["prep"] or 0) <= int(RULES.get("أقصى وقت للفطور (دقيقة)", "30")),
 "FISH": lambda i: i["protein"] == "سمك" and i["meal"] in ("غدا", "سمك"),
 "CH_MAIN": lambda i: i["meal"] == "غدا" and i["protein"] == "دجاج",
 "CH_DIN": lambda i: i["meal"] == "عشا" and i["protein"] == "دجاج",
 "MEAT_MAIN": lambda i: i["meal"] == "غدا" and i["protein"] == "لحمة",
 "MEAT_DIN": lambda i: i["meal"] == "عشا" and i["protein"] == "لحمة",
 "SAL": lambda i: i["meal"] == "سلطة",
}
LISTS = {k: pick(f) for k, f in F.items()}
# light dinners that go with any lunch (tuna, halloumi, turkey, salmon…) come after the same-protein ones
for k in ("CH_DIN", "MEAT_DIN"):
    LISTS[k] += pick(NEUTRAL, tag="بيمشي مع أي غدا")
HIDDEN = {k: hidden(f) for k, f in F.items()}
for k in ("CH_DIN", "MEAT_DIN"): HIDDEN[k] += hidden(NEUTRAL)
# photos: the sheet's image column wins, then the pinned list
FIXED = json.load(open("fixed_img.json"))
FIXED.update({i["name"]: i["img"] for i in items if i["img"]})
# the preferences page shows every dish still waiting for a like or dislike
POOL = [dict(meal={"سمك": "غدا", "سلطة": "عشا"}.get(i["meal"], i["meal"]), name=i["name"], cuisine=i["cuisine"], protein=i["protein"],
             img=FIXED.get(i["name"], ""), prep=i["prep"]) for i in items if i["status"] == "جديد"]
json.dump({"updated": str(today), "pool": POOL}, open("../tabkhat_menu/prefs/pool.json", "w"), ensure_ascii=False, indent=1)

BLOCKS = [
 {"id": "b1", "t": "الأحد والاثنين", "slots": [
   ["sun_bf", "فطور الأحد", "يومي، نص ساعة", "BF"], ["sun_din", "غدا الأحد: سمك", "مع بطاطا وسلطة", "FISH"],
   ["mon_bf", "فطور الاثنين", "يومي، نص ساعة", "BF"], ["mon_lun", "غدا الاثنين للشغل: دجاج", "بينطبخ الأحد", "CH_MAIN"],
   ["mon_din", "عشا الاثنين: دجاج", "من نفس دجاج الغدا", "CH_DIN", "mon_lun"], ["sm_sal", "سلطة الأحد والاثنين", "", "SAL"]]},
 {"id": "b2", "t": "الثلاثاء والأربعاء", "slots": [
   ["tue_bf", "فطور الثلاثاء", "يومي، نص ساعة", "BF"], ["wed_bf", "فطور الأربعاء", "يومي، نص ساعة", "BF"],
   ["tw_lun", "غدا الثلاثاء والأربعاء: لحمة", "بيكفي يومين · بينطبخ الاثنين مسا", "MEAT_MAIN"], ["tw_din", "عشا الثلاثاء والأربعاء: لحمة", "بيكفي يومين، ومن نفس لحمة الغدا", "MEAT_DIN", "tw_lun"],
   ["tw_sal", "سلطة الثلاثاء والأربعاء", "", "SAL"]]},
 {"id": "b3", "t": "الخميس والجمعة", "slots": [
   ["thu_bf", "فطور الخميس", "يومي، نص ساعة", "BF"], ["fri_bf", "فطور الجمعة", "يومي، نص ساعة", "BF"],
   ["tf_lun", "غدا الخميس والجمعة: دجاج", "دجاج فريش مجمّد · بينطبخ الأربعاء مسا", "CH_MAIN"], ["tf_din", "عشا الخميس والجمعة: دجاج", "من نفس دجاج الغدا، وبلا لحمة", "CH_DIN", "tf_lun"],
   ["tf_sal", "سلطة الخميس والجمعة", "", "SAL"]]}]

# approved choices received from the family (Telegram), per slot
APPROVED = json.load(open("approved.json"))

out = dict(week="w20261213", title="منيو أسبوع ١٣ – ١٨ كانون الأول", updated=str(today),
           rule=("لحد " + RULES["المنع لحد"] + ": بلا " + "، ".join(sorted(LEVANT)) + "، والأجنبي أول") if NO_LEVANT else "الأجنبي أول", lists=LISTS, blocks=BLOCKS, approved=APPROVED, health=dict(r=[i["name"] for i in items if i["health"] == "أحمر"], g=[i["name"] for i in items if i["health"] == "أخضر"], swap=json.load(open("health.json"))["swap"], cap=int(RULES.get("أقصى أكلات تقيلة بكل يومين", "1"))), reports={"b1": "r/report.html?r=w20261213-b1"},
           fixed=FIXED, hidden=HIDDEN, queries=json.load(open("queries.json")))
json.dump(out, open("data.json", "w"), ensure_ascii=False, indent=1)
for k, v in LISTS.items(): print(k, len(v))
