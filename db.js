// طبخات الأسبوع — وصلة Supabase للصفحات (REST + RPC، بدون مكتبات).
(function () {
  const C = window.TABKHAT_DB || {};
  const on = !!(C.url && C.key);
  // المفتاح الجديد (sb_publishable_) بينبعت بـ apikey بس؛ القديم (JWT) كمان بـ Authorization
  const H = () => Object.assign({ apikey: C.key, "Content-Type": "application/json" }, /^eyJ/.test(C.key) ? { Authorization: "Bearer " + C.key } : {});
  async function get(path) {
    const r = await fetch(C.url.replace(/\/$/, "") + "/rest/v1/" + path, { headers: H() });
    if (!r.ok) throw new Error("db " + r.status);
    return r.json();
  }
  async function rpc(fn, args) {
    const r = await fetch(C.url.replace(/\/$/, "") + "/rest/v1/rpc/" + fn, { method: "POST", headers: H(), body: JSON.stringify(args) });
    if (!r.ok) throw new Error(await r.text());
    const t = await r.text();
    return t ? JSON.parse(t) : null;
  }
  const split = v => String(v || "").replace(/،/g, ",").split(",").map(x => x.trim()).filter(Boolean);
  const BLOCK_T = { b1: "الأحد والاثنين", b2: "الثلاثاء والأربعاء", b3: "الخميس والجمعة" };

  // نفس منطق tools/build.py، بس بيشتغل بالمتصفح كل ما تنفتح الصفحة
  async function menu(base) {
    const [weeks, dishes, rulesRows] = await Promise.all([
      get("weeks?select=id,title,starts_on&order=starts_on.desc&limit=4"),
      get("dishes?select=id,meal,name,cuisine,protein,status,prep_min,image_url,health,swap,img_query&limit=5000"),
      get("rules?select=key,value")]);
    if (!weeks.length) throw new Error("no week");
    // أقرب أسبوع لسا ما خلص وفيه خانات مش مرحّلة، وإلا آخر أسبوع
    const allSlots = await get("plan_slots?select=week_id,slot_key,block,position,title,subtitle,list_key,lunch_slot,dish_id,approved&week_id=in.(" + weeks.map(w => '"' + w.id + '"').join(",") + ")&order=position");
    const now = new Date(Date.now() + 4 * 3600e3).toISOString().slice(0, 10);
    const end = w => { const d = new Date(w.starts_on + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + 5); return d.toISOString().slice(0, 10); };
    const wk = [...weeks].reverse().find(w => end(w) >= now && allSlots.some(s => s.week_id === w.id && !s.approved)) || weeks[0];
    const slots = allSlots.filter(s => s.week_id === wk.id);
    // كل يومين إلهن تقرير بيتركّب من الداتابيز
    const reps = {};
    slots.forEach(s => { reps[s.block] = "r/report.html?w=" + encodeURIComponent(wk.id) + "&b=" + s.block; });
    const R = {}; rulesRows.forEach(r => R[r.key] = r.value);
    const today = new Date().toISOString().slice(0, 10);
    const NO_LEV = !!R["المنع لحد"] && today <= R["المنع لحد"];
    const LEV = new Set(split(R["مطابخ ممنوعة"]));
    const ORDER = split(R["ترتيب المطابخ"]);
    const STAT = {}; split(R["حالات المنيو"] || "مفضلة، ما جربها").forEach((s, n) => STAT[s] = n);
    const items = dishes.map(d => ({ ...d, prep: d.prep_min || 0 }));
    const ok = i => i.status in STAT && !(NO_LEV && LEV.has(i.cuisine));
    const rank = i => [STAT[i.status], ORDER.includes(i.cuisine) ? ORDER.indexOf(i.cuisine) : 99];
    const cmp = (a, b) => { const x = rank(a), y = rank(b); return x[0] - y[0] || x[1] - y[1]; };
    const pick = (f, tag) => items.filter(i => ok(i) && f(i)).sort(cmp).map(i => ({ id: i.id, name: i.name, cuisine: i.cuisine, protein: i.protein,
      tag: tag || (i.status === "ما جربها" ? "ما جربناها" : "") }));
    const hidden = f => items.filter(i => i.status in STAT && NO_LEV && LEV.has(i.cuisine) && f(i)).length;
    const NEUTRAL = i => i.meal === "عشا" && i.protein !== "دجاج" && i.protein !== "لحمة";
    const maxBf = +(R["أقصى وقت للفطور (دقيقة)"] || 30);
    const F = {
      BF: i => i.meal === "فطور" && (i.prep || 0) <= maxBf,
      FISH: i => i.protein === "سمك" && (i.meal === "غدا" || i.meal === "سمك"),
      CH_MAIN: i => i.meal === "غدا" && i.protein === "دجاج",
      CH_DIN: i => i.meal === "عشا" && i.protein === "دجاج",
      MEAT_MAIN: i => i.meal === "غدا" && i.protein === "لحمة",
      MEAT_DIN: i => i.meal === "عشا" && i.protein === "لحمة",
      SAL: i => i.meal === "سلطة" };
    const lists = {}, hid = {};
    for (const k in F) { lists[k] = pick(F[k]); hid[k] = hidden(F[k]); }
    for (const k of ["CH_DIN", "MEAT_DIN"]) { lists[k] = lists[k].concat(pick(NEUTRAL, "بيمشي مع أي غدا")); hid[k] += hidden(NEUTRAL); }
    const byId = {}; items.forEach(i => byId[i.id] = i);
    const blocks = [], approved = {}, chosen = {};
    for (const s of slots) {
      let b = blocks.find(x => x.id === s.block);
      if (!b) blocks.push(b = { id: s.block, t: BLOCK_T[s.block] || s.block, slots: [] });
      b.slots.push(s.lunch_slot ? [s.slot_key, s.title, s.subtitle, s.list_key, s.lunch_slot] : [s.slot_key, s.title, s.subtitle, s.list_key]);
      const d = byId[s.dish_id];
      if (d) (s.approved ? approved : chosen)[s.slot_key] = d.name;
    }
    const fixed = {}, queries = {}, swap = {}, ids = {};
    items.forEach(i => { ids[i.name] = i.id; if (i.image_url) fixed[i.name] = i.image_url; if (i.img_query) queries[i.name] = i.img_query; if (i.swap) swap[i.name] = i.swap; });
    return { db: true, week: wk.id, title: wk.title, updated: today,
      rule: NO_LEV ? "لحد " + R["المنع لحد"] + ": بلا " + [...LEV].sort().join("، ") + "، والأجنبي أول" : "الأجنبي أول",
      lists, blocks, approved, chosen, ids, reports: reps, fixed, hidden: hid, queries,
      health: { r: items.filter(i => i.health === "أحمر").map(i => i.name), g: items.filter(i => i.health === "أخضر").map(i => i.name),
        swap, cap: +(R["أقصى أكلات تقيلة بكل يومين"] || 1) } };
  }

  // الأصناف اللي لسا بتستنى لايك أو دسلايك
  async function pool() {
    const rows = await get("dishes?select=meal,name,cuisine,protein,image_url,prep_min&status=eq." + encodeURIComponent("جديد") + "&order=added_on.desc,id&limit=1000");
    return rows.map(i => ({ meal: { "سمك": "غدا", "سلطة": "عشا" }[i.meal] || i.meal, name: i.name, cuisine: i.cuisine, protein: i.protein, img: i.image_url, prep: i.prep_min || 0 }));
  }
  async function ids(names) {
    const q = names.map(n => '"' + String(n).replace(/"/g, '\\"') + '"').join(",");
    const rows = await get("dishes?select=id,name&name=in.(" + encodeURIComponent(q) + ")");
    const m = {}; rows.forEach(r => m[r.name] = r.id); return m;
  }
    // قائمة التقارير: كل أسبوع وكل يومين، وجاهز إذا انعتمد شي منهن
  async function reports() {
    const weeks = await get("weeks?select=id,title,starts_on&order=starts_on.desc&limit=8");
    if (!weeks.length) return [];
    const slots = await get("plan_slots?select=week_id,block,approved,dish_id,lunch_slot,slot_key,position&week_id=in.(" + weeks.map(w => '"' + w.id + '"').join(",") + ")&order=position");
    const ds = {}; const ids = [...new Set(slots.filter(s => s.dish_id).map(s => s.dish_id))];
    if (ids.length) (await get("dishes?select=id,name,meal&id=in.(" + ids.join(",") + ")")).forEach(d => ds[d.id] = d);
    const COOK = { b1: "بينطبخ الأحد", b2: "بينطبخ الاثنين مسا", b3: "بينطبخ الأربعاء مسا" }, N = { b1: "١", b2: "٢", b3: "٣" };
    return weeks.map(w => ({ id: w.id, title: w.title, blocks: ["b1", "b2", "b3"].filter(b => slots.some(s => s.week_id === w.id && s.block === b)).map(b => {
      const ss = slots.filter(s => s.week_id === w.id && s.block === b), ok = ss.some(s => s.approved);
      const main = ss.filter(s => s.approved && ds[s.dish_id] && /_(lun|din)$/.test(s.slot_key) && ds[s.dish_id].meal !== "عشا").map(s => ds[s.dish_id].name);
      return { n: N[b], t: BLOCK_T[b], cook: COOK[b], dish: main.join(" · "), r: ok ? w.id + "-" + b : null, w: w.id, b };
    }) }));
  }
  window.DB = { on, get, rpc, menu, pool, ids, reports };
})();
