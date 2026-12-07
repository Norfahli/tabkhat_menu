import subprocess, urllib.parse, pathlib

OUT = pathlib.Path("/home/claude/pdfgen/out"); OUT.mkdir(exist_ok=True)
F = "/home/claude/fonts/fontsource-cairo-5.3.1/package/files"
FONTS = "".join(
    f"@font-face{{font-family:{fam};font-weight:{w};src:url('file://{F}/cairo-{sub}-{w}-normal.woff')}}"
    for fam, sub in [("Cairo", "arabic"), ("CairoL", "latin")] for w in (400, 700))

def yt(q): return "https://www.youtube.com/results?search_query=" + urllib.parse.quote(q)

PLAN = {
 "title": "الخطة ١ — الأحد والاثنين",
 "week": "أسبوع ١٣ – ١٨ كانون الأول ٢٠٢٦",
 "protein": "سمك + دجاج", "cuisine": "يوناني + غربي", "total": "حوالي ساعتين يوم الأحد، و١٥ دقيقة الاثنين",
 "dishes": [
  {"n":"١","slot":"الأحد — فطور بعد الجيم","name":"توست أفوكادو وبيض","cuisine":"غربي","time":"١٥ د","effort":"سهل",
   "grad":"linear-gradient(135deg,#6a994e,#e9c46a)",
   "ing":[("خبز توست أسمر","٥ شرايح"),("أفوكادو","٢ حبة"),("بيض","٥ حبات"),("ليمون","نص حبة"),("ملح + فلفل + شطة ناعمة","رشة")],
   "steps":["حمّص الخبز بالتوستر أو بالإير فراير على ١٨٠° لمدة ٣ دقايق.",
            "اهرس الأفوكادو بالشوكة مع عصير نص ليمونة ورشة ملح.",
            "اسلق البيض ٧ دقايق (صفارو طري)، أو اعمله عيون بمقلاية مدهونة بنقطة زيت.",
            "اقلب البيض المسلوق بمي باردة دقيقة وقشّره.",
            "افرد الأفوكادو عالتوست، وحط فوقه البيض مقطّع، ورشّ فلفل وشطة.",
            "للصغيرة: شريحة وحدة وبيضة، وبلا شطة."],
   "tip":"إذا الأفوكادو لسا قاسي، حطّه من السبت بكيس ورق مع موزة لحتى يستوي.",
   "yt":[("توست أفوكادو مع بيض",yt("avocado toast with egg"))]},
  {"n":"٢","slot":"الأحد — غدا رئيسية","name":"سيبريم مشوي بالفرن مع طرطور","cuisine":"يوناني","time":"٤٥ د","effort":"سهل",
   "grad":"linear-gradient(135deg,#1e6091,#76c7c0)",
   "ing":[("سمك سيبريم منظّف","٣ حبات وسط (حوالي ١.٢ كغ)"),("ليمون","٢ حبة"),("توم","٤ فصوص"),("زعتر أخضر أو أوريغانو","١ م.ص"),("زيت زيتون","٢ م.ك"),("ملح + فلفل","حسب الطعم"),("طحينة","٤ م.ك"),("بقدونس","نص ضمة")],
   "steps":["شغّل الفرن على ٢٠٠° وخلّيه يسخن ١٠ دقايق.",
            "اعمل ٣ شقوق مايلة على كل جهة من السمكة بالسكين.",
            "ادهن السمك من برا وجوا بالتتبيلة: ٢ م.ك زيت + عصير ليمونة + ٢ فص توم مدقوق + الزعتر + ملح وفلفل.",
            "حط شرايح ليمون وشوية بقدونس جوا بطن كل سمكة.",
            "رتّب السمك بصينية عليها ورق زبدة، ودخّلها الرف النص ٢٥ دقيقة.",
            "آخر ٣ دقايق شغّل الشوّاية من فوق مشان يتحمّر الجلد. السمكة بتكون جاهزة لما يتفتّت لحمها عند العضمة.",
            "خلال ما السمك بالفرن، اعمل الطرطور: ٤ م.ك طحينة + عصير نص ليمونة + فص توم مدقوق + رشة ملح.",
            "ضيف مي باردة ملعقة ملعقة مع الخفق لحتى يصير كريمي (٤–٥ ملاعق)، واخلط فيه بقدونس مفروم."],
   "tip":"للصغيرة: افصل لحم نص سمكة عن العضم قبل ما تقدّمها، وانتبه عالشوك الصغير.",
   "yt":[("سمك دنيس (سيبريم) بالفرن",yt("سمك دنيس بالفرن")),("طريقة الطرطور",yt("طريقة الطرطور"))]},
  {"n":"٣","slot":"الأحد — جانبي مع السمك","name":"بطاطا مقرمشة بالإير فراير","cuisine":"غربي","time":"٢٥ د","effort":"سهل",
   "grad":"linear-gradient(135deg,#e9a23b,#f6d365)",
   "ing":[("بطاطا","٦٠٠ غ"),("زيت زيتون","١ م.ك"),("بابريكا + ملح","نص م.ص من كل واحد")],
   "steps":["صفّي البطاطا من مي النقع ونشّفها منيح بمنشفة مطبخ، هاد سر القرمشة.",
            "اخلطها بوعاء مع ملعقة الزيت والبابريكا والملح.",
            "سخّن الإير فراير على ٢٠٠° لمدة ٣ دقايق.",
            "حط البطاطا بطبقة وحدة (إذا ما وسعت، عالدفعتين).",
            "شغّل ١٨ دقيقة، وهزّ السلة بالدقيقة ٩. إذا بدك قرمشة أكتر زيد ٣ دقايق."],
   "tip":"ابدأ فيها لما يضل للسمك ٢٠ دقيقة مشان يطلعوا سوا سخنين.",
   "yt":[("بطاطا مقرمشة بالإير فراير",yt("بطاطا مقرمشة اير فراير"))]},
  {"n":"٤","slot":"سلطة الأحد","name":"جرجير بالليمون","cuisine":"غربي","time":"١٠ د","effort":"سهل",
   "grad":"linear-gradient(135deg,#2d6a4f,#95d5b2)",
   "ing":[("جرجير","٢ ضمة"),("ليمون","١ حبة"),("توم","١ فص"),("زيت زيتون","١ م.ك"),("ملح","رشة")],
   "steps":["الجرجير مغسول ومنشّف من مرحلة ٣، قطّعه قطع كبيرة.",
            "بمرطبان صغير: عصير ليمونة + فص توم مدقوق + ملعقة زيت + رشة ملح، وخضّه.",
            "حط التتبيلة عالجرجير عند الأكل بس، مشان ما يدبل."],
   "tip":"إذا بقي جرجير، خلّيه بلا تتبيل بعلبة فيها محرمة ورق، بيضل منيح ليومين.",
   "yt":[("سلطة جرجير بالليمون والتوم",yt("سلطة جرجير بالليمون"))]},
  {"n":"٥","slot":"الاثنين — غدا للشغل (بينطبخ الأحد)","name":"ستيك صدر دجاج بالليمون والزعتر مع رز","cuisine":"غربي","time":"٣٥ د","effort":"سهل",
   "grad":"linear-gradient(135deg,#c0392b,#f39c12)",
   "ing":[("صدر دجاج متبّل (من مرحلة ٣)","٩٠٠ غ — ٥٠٠ غ للغدا و٤٠٠ غ لعشا الاثنين"),("رز بسمتي","١ كاسة"),("مي سخنة","١.٥ كاسة"),("ملح","نص م.ص")],
   "steps":["بعد ما يطلع السمك، ارفع حرارة الفرن لـ ٢٢٠°.",
            "صفّ كل صدور الدجاج (٩٠٠ غ) بصينية عليها ورق زبدة، بدون ما يركبوا فوق بعض.",
            "دخّلها ١٨–٢٠ دقيقة، وقلّبها مرة بالنص. آخر ٣ دقايق شوّاية من فوق للون.",
            "بنفس الوقت: حط الرز المصفّى من النقع بطنجرة مع المي السخنة والملح، وخلّيه يغلي.",
            "وطّي النار عالآخر وغطّي الطنجرة ١٥ دقيقة بلا ما تفتحها، وبعدين طفّي وخلّيه مغطّى ٥ دقايق.",
            "خلّي الدجاج يرتاح ٥ دقايق، وقطّعه شرايح.",
            "قسّم: علبتين للشغل (رز + ٢٥٠ غ دجاج + شريحة ليمون)، والباقي (٤٠٠ غ) بعلبة لحالها لعشا الاثنين.",
            "خلّي العلب تبرد قبل ما تسكّرها وتحطها بالبراد."],
   "tip":"إذا صدر الدجاج سميك، افرده بالنص بالسكين قبل التتبيل مشان يستوي متساوي وما ينشف.",
   "yt":[("صدر دجاج بالليمون والزعتر بالفرن",yt("lemon thyme chicken breast oven")),("رز بسمتي مفلفل",yt("طريقة رز بسمتي مفلفل"))]},
  {"n":"٦","slot":"الاثنين — فطور بعد الجيم","name":"بان كيك شوفان وموز","cuisine":"صحي","time":"٢٠ د","effort":"سهل",
   "grad":"linear-gradient(135deg,#b5651d,#f6d365)",
   "ing":[("شوفان","١ كاسة"),("موز","٢ حبة"),("بيض","٣ حبات"),("لبن يوناني","٤ م.ك + للتقديم"),("بيكنج باودر","١ م.ص"),("قرفة","رشة"),("عسل","١ م.ص للتزيين")],
   "steps":["بالخلاط: الشوفان + الموز + البيض + ٤ م.ك لبن يوناني + البيكنج باودر + القرفة، لحتى يصير خليط ناعم.",
            "خلّي الخليط يرتاح ٥ دقايق.",
            "سخّن مقلاية غير لاصقة على نار وسط، وامسحها بنقطة زيت بمحرمة.",
            "صبّ ربع كاسة لكل قرص، ولما تطلع فقاعات عالوش (دقيقتين) اقلبه دقيقة.",
            "قدّمه مع ملعقة لبن يوناني وشوية عسل."],
   "tip":"فيك تخلط الخليط من الأحد مسا وتحطه بالبراد، الصبح بس بتسخّن المقلاية.",
   "yt":[("بان كيك الشوفان والموز",yt("بان كيك شوفان وموز صحي"))]},
  {"n":"٧","slot":"الاثنين — عشا خفيف","name":"سلطة سيزر بصدر دجاج مشوي","cuisine":"غربي","time":"١٥ د","effort":"سهل",
   "grad":"linear-gradient(135deg,#6a994e,#a7c957)",
   "ing":[("دجاج مشوي (من طبخة ٥)","٤٠٠ غ"),("خس رومين","١ راس كبير"),("خبز توست أسمر","٢ شريحة"),("بارميزان مبشور","٣٠ غ"),("لبن يوناني","٥ م.ك"),("خردل","١ م.ص"),("ليمون + توم","نص ليمونة + فص")],
   "steps":["قطّع التوست مكعبات وحمّصها بالإير فراير على ١٨٠° لمدة ٥ دقايق بدون زيت.",
            "الصوص: ٥ م.ك لبن يوناني + الخردل + عصير نص ليمونة + فص توم مدقوق + نص البارميزان + رشة ملح وفلفل، واخفقهم.",
            "سخّن الدجاج دقيقة بالمايكرويف، أو قدّمه بارد.",
            "بصحن كبير: الخس المقطّع + الصوص، وقلّب.",
            "حط فوقه الدجاج والخبز المحمّص وباقي البارميزان."],
   "tip":"الصوص باللبن بدل المايونيز والزيت، فبيضل العشا خفيف وبلا زيت.",
   "yt":[("سلطة سيزر صحية بصوص اللبن",yt("healthy caesar salad greek yogurt dressing"))]},
 ],
 "all":[("سمك سيبريم منظّف","٣ حبات (١.٢ كغ)","٢",""),("صدر دجاج","٩٠٠ غ","٥ ، ٧",""),
        ("بيض","٨ حبات","١ ، ٦",""),("أفوكادو","٢ حبة","١",""),("موز","٢ حبة","٦",""),
        ("بطاطا","٦٠٠ غ","٣",""),("جرجير","٢ ضمة","٤",""),("خس رومين","١ راس","٧",""),("بقدونس","نص ضمة","٢",""),
        ("ليمون","٧ حبات","١ ، ٢ ، ٤ ، ٥ ، ٧",""),("توم","١٢ فص","٢ ، ٤ ، ٥ ، ٧",""),("زعتر أخضر أو أوريغانو","٣ م.ص","٢ ، ٥",""),
        ("خبز توست أسمر","٧ شرايح","١ ، ٧",""),("رز بسمتي","١ كاسة","٥",""),("شوفان","١ كاسة","٦",""),
        ("لبن يوناني","١٢ م.ك تقريباً (علبة ٤٠٠ غ)","٦ ، ٧",""),("بارميزان","٣٠ غ","٧",""),("طحينة","٤ م.ك","٢",""),
        ("خردل","١ م.ص","٧",""),("عسل","١ م.ص","٦",""),("بيكنج باودر + قرفة","١ م.ص + رشة","٦",""),
        ("زيت زيتون","٧ م.ك","٢ ، ٣ ، ٤ ، ٥",""),("بابريكا + ملح + فلفل + شطة","حسب الحاجة","الكل","")],
 "prep":[("تتبيل كل صدر الدجاج (٩٠٠ غ): عصير ٢ ليمونة + ٤ فصوص توم + ٢ م.ص زعتر + ٢ م.ك زيت + ملح وفلفل. سكّر العلبة وحطها بالبراد.","السبت مسا (قبل بيوم)","٥ ، ٧",True),
         ("إذا الأفوكادو قاسي: حطه بكيس ورق مع موزة.","السبت مسا (قبل بيوم)","١",True),
         ("نقع كاسة رز بمي فاترة.","الأحد، قبل الطبخ بـ ٣٠ د","٥",False),
         ("تقطيع البطاطا أصابع ونقعها بمي باردة.","الأحد، قبل الطبخ بـ ٣٠ د","٣",False),
         ("تنظيف السمك من جوا وشطفه، وتشقيقه وتتبيله.","الأحد، قبل الطبخ بـ ٢٠ د","٢",False),
         ("غسل الجرجير والخس وتنشيفهم وتخزينهم بعلب فيها محرمة ورق.","الأحد، قبل الطبخ بـ ٢٠ د","٤ ، ٧",False),
         ("دق التوم كله وفرم البقدونس مرة وحدة.","الأحد، قبل الطبخ بـ ١٥ د","٢ ، ٤ ، ٥ ، ٧",False),
         ("خلط خليط البان كيك وتخزينه بالبراد.","الأحد مسا","٦",False)],
}

Q={'توست أفوكادو وبيض': 'avocado toast egg', 'سيبريم مشوي بالفرن مع طرطور': 'baked sea bream', 'بطاطا مقرمشة بالإير فراير': 'roasted potato wedges', 'جرجير بالليمون': 'arugula salad', 'ستيك صدر دجاج بالليمون والزعتر مع رز': 'grilled chicken breast', 'بان كيك شوفان وموز': 'banana pancakes', 'سلطة سيزر بصدر دجاج مشوي': 'chicken caesar salad'}
FX={'توست أفوكادو وبيض': 'https://commons.wikimedia.org/wiki/Special:FilePath/Avocado_toast_with_eggs_(28508171495).jpg?width=600', 'بان كيك شوفان وموز': 'https://commons.wikimedia.org/wiki/Special:FilePath/Banana_on_pancake.jpg?width=600'}
def img(d, h):
    f=FX.get(d['name']) or ''
    st=f"background:{d['grad']};height:{h}px" + (f";background-image:url({f})" if f else '')
    return f"<div class='img' data-q='{Q.get(d['name']) or ''}' data-f='{f}' style='{st}'></div>"

CSS = FONTS + """
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
@page{size:A4;margin:14mm 14mm 16mm}
body{font-family:Cairo,CairoL;direction:rtl;color:#2b2b2b;font-size:11pt;line-height:1.7;margin:0}
.top{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:3px solid #8b2e16;padding-bottom:6px;margin-bottom:10px}
.top h1{margin:0;color:#8b2e16;font-size:22pt}.top .w{color:#888;font-size:10pt}
.badges span{display:inline-block;border:1.5px solid #8b2e16;color:#8b2e16;border-radius:20px;padding:0 12px;margin:0 0 0 6px;font-size:9.5pt}
.phase{margin:14px 0 8px;display:flex;align-items:center;gap:10px}
.phase .num{background:#8b2e16;color:#fff;border-radius:50%;width:30px;height:30px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13pt}
.phase h2{margin:0;font-size:15pt;color:#5a3e2b}
.phase small{color:#999;font-size:9.5pt}
.today{display:flex;gap:8px}
.today .it{flex:1;border:1px solid #ecdcd0;border-radius:10px;overflow:hidden;text-align:center}
.today .img{border-radius:0}.today b{display:block;font-size:9.5pt;line-height:1.4;padding:5px 4px 0}
.today .n{display:inline-block;background:#b5651d;color:#fff;border-radius:50%;width:20px;height:20px;line-height:20px;font-size:9pt;margin-top:-12px;position:relative}
.today .s{font-size:8pt;color:#999;padding-bottom:4px}
.img{background-size:cover!important;background-position:center!important;border-radius:10px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:9pt}
table{width:100%;border-collapse:collapse;font-size:10pt}
th{background:#f5ebe3;color:#5a3e2b;padding:5px 6px;text-align:right;font-size:9.5pt}
td{padding:4px 6px;border-bottom:1px solid #f0e4da;vertical-align:top}
td.i{color:#b5651d;font-weight:700;width:22px}
.src{font-size:8.5pt;border-radius:10px;padding:0 8px;white-space:nowrap}
.s1{background:#fde2e2;color:#a4161a}.s2{background:#e3f2e1;color:#2d6a4f}.s3{background:#eee;color:#666}
.when{font-weight:700;color:#5a3e2b;white-space:nowrap;font-size:9.5pt}
tr.rem td{background:#fff6e5}
.bell{font-size:8.5pt;background:#e09f3e;color:#fff;border-radius:10px;padding:0 7px;margin-right:4px}
.dish{page-break-inside:avoid;margin-bottom:14px;border-bottom:2px dashed #e0c9b8;padding-bottom:10px}.p4{page-break-before:always}.blk{page-break-inside:avoid}
.dish .hd{display:flex;gap:12px;align-items:center;margin-bottom:8px}
.dish .hd .img{width:150px;min-width:150px;height:95px}
.dish .tag{color:#b5651d;font-weight:700;font-size:10pt}
.dish h3{margin:0;color:#8b2e16;font-size:17pt;line-height:1.3}
.dish .meta{color:#888;font-size:9.5pt}
.dish h4{font-size:11.5pt;color:#5a3e2b;border-right:4px solid #b5651d;padding-right:8px;margin:10px 0 4px}
.ingline{font-size:10pt;color:#444}
ol.steps{margin:0;padding-right:0;list-style:none;counter-reset:s}
ol.steps li{counter-increment:s;position:relative;padding:5px 34px 5px 0;border-bottom:1px dotted #e6d6c9}
ol.steps li:before{content:counter(s);position:absolute;right:0;top:6px;background:#f5ebe3;color:#8b2e16;font-weight:700;border-radius:50%;width:24px;height:24px;text-align:center;line-height:24px;font-size:10pt}
.tip{background:#fff6e5;border-right:4px solid #e09f3e;padding:6px 10px;border-radius:4px;font-size:10pt;margin-top:8px}
ul.yt{list-style:none;padding:0;margin:4px 0}ul.yt a{color:#c0392b;text-decoration:none;font-size:10pt}
.rate th{background:#8b2e16;color:#fff}.rate td{border:1px solid #e0c9b8;height:28px}.st{letter-spacing:3px;color:#b5651d}
.last{page-break-before:always}
.pb{position:fixed;bottom:14px;left:14px;background:#8b2e16;color:#fff;border:0;border-radius:24px;padding:10px 18px;font:700 14px Cairo,sans-serif;box-shadow:0 2px 8px #0003}
@media print{.pb{display:none}}
@media screen{body{max-width:820px;margin:0 auto;padding:12px}}
@media screen and (max-width:600px){.today{flex-wrap:wrap}.today .it{flex:0 0 calc(33% - 6px)}.dish .hd{flex-direction:column;align-items:stretch}.dish .hd .img{width:100%;height:190px!important}.top{flex-direction:column;align-items:flex-start}}
"""

def src(s):
    c = {"سوق اللحمة":"s1","هايبرماركت":"s2"}.get(s,"s3")
    return f"<span class='src {c}'>{s}</span>"

ds = PLAN["dishes"]
h = f"""<div class='top'><div><div class='w'>{PLAN['week']}</div><h1>{PLAN['title']}</h1></div>
<div class='badges'><span>{PLAN['protein']}</span><span>{PLAN['cuisine']}</span><span>⏱ {PLAN['total']}</span></div></div>

<div class='phase'><div class='num'>١</div><h2>اليوم رح نحضّر</h2></div>
<div class='today'>""" + "".join(
    f"<div class='it'>{img(d,62)}<span class='n'>{d['n']}</span><b>{d['name']}</b><div class='s'>{d['slot']}</div></div>" for d in ds) + "</div>"

h += """<div class='phase'><div class='num'>٢</div><h2>كل الأغراض</h2><small>مجمّعة لكل الطبخات</small></div>
<table><tr><th></th><th>الغرض</th><th>الكمية</th><th>للطبخة</th></tr>""" + "".join(
    f"<tr><td class='i'>{i}</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>"
    for i,(a,b,c,s) in enumerate(PLAN['all'],1)) + "</table>"

h += """<div class='blk'><div class='phase'><div class='num'>٣</div><h2>تجهيز الأغراض</h2><small>🔔 = إلها تذكير لحالها قبل بيوم</small></div>
<table><tr><th></th><th>الشغلة</th><th>إيمتى</th><th>للطبخة</th></tr>""" + "".join(
    f"<tr class='{'rem' if r else ''}'><td class='i'>{i}</td><td>{t}</td><td class='when'>{'<span class=bell>🔔 تذكير</span><br>' if r else ''}{w}</td><td>{f}</td></tr>"
    for i,(t,w,f,r) in enumerate(PLAN['prep'],1)) + "</table></div>"

for k, d in enumerate(ds):
    first = "<div class='phase p4'><div class='num'>٤</div><h2>التحضير بالتفصيل</h2><small>بالترتيب</small></div>" if k == 0 else ""
    h += f"""{first}<div class='dish'><div class='hd'>{img(d,95)}<div><div class='tag'>{d['n']} · {d['slot']}</div><h3>{d['name']}</h3>
    <div class='meta'>المطبخ: {d['cuisine']} · ⏱ {d['time']} · الجهد: {d['effort']}</div></div></div>
    <h4>المكونات</h4><div class='ingline'>{" · ".join(f"<b>{a}</b> {b}" for a,b in d['ing'])}</div>
    <h4>الخطوات</h4><ol class='steps'>{"".join(f"<li>{s}</li>" for s in d['steps'])}</ol>
    <div class='tip'>💡 {d['tip']}</div>
    <h4>فيديوهات بتشرحها</h4><ul class='yt'>{"".join(f"<li><a href='{u}'>▶ {t}</a></li>" for t,u in d['yt'])}</ul></div>"""

h += """<div class='blk'><div class='phase'><div class='num'>⭐</div><h2>تقييم الخطة</h2><small>بعد كل أكلة</small></div>
<table class='rate'><tr><th>الطبخة</th><th>الطعم</th><th>التعب</th><th>الكمية</th><th>ملاحظات</th></tr>""" + "".join(
    f"<tr><td>{d['n']}. {d['name']}</td><td class='st'>☆☆☆☆☆</td><td>سهل / وسط / متعب</td><td>زاد / مظبوط / نقص</td><td></td></tr>" for d in ds) + "</table></div>"

html = OUT / "plan1.html"
html.write_text(f"<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{h}</body></html>", encoding="utf-8")
pdf = OUT / "plan1.pdf"
subprocess.run(["google-chrome","--headless","--no-sandbox","--disable-gpu","--no-pdf-header-footer",f"--print-to-pdf={pdf}",f"file://{html}"],check=True,capture_output=True)
print(pdf)

web = html.read_text(encoding="utf-8")
import re
web = re.sub(r"@font-face\{[^}]*\}", "", web)
web = web.replace("<head>", "<head><meta name='viewport' content='width=device-width,initial-scale=1'><title>تقرير الطبخ</title><link rel='stylesheet' href='https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap'>")
web = web.replace("</body>", open('/tmp/web.js',encoding='utf-8').read() + "</body>")
(OUT / "plan1-web.html").write_text(web, encoding="utf-8")
