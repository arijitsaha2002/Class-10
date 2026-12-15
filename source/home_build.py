"""Build index.html (home page) from qa_counts.json. Run after qa_build.py.
   python3 source/home_build.py .    (from the Study folder)"""
import html as H, json, sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = Path(sys.argv[1])
BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
counts = json.loads((HERE / "qa_counts.json").read_text())

SUBJECTS = [  # slug, title, colour, focus note
    ("bangla", "বাংলা", "#b0353a", ""),
    ("english", "English", "#cf5c0c", ""),
    ("ganit", "গণিত", "#6a3fb5", "অঙ্ক অভ্যাসই মূল"),
    ("bhouto-bigyan", "ভৌত বিজ্ঞান", "#1f5fbf", "বেশি গুরুত্ব"),
    ("jibon-bigyan", "জীবন বিজ্ঞান", "#1d8a5a", "বেশি গুরুত্ব"),
    ("itihas", "ইতিহাস", "#8a5a14", "বেশি গুরুত্ব"),
    ("bhugol", "ভূগোল", "#0f7c86", "বেশি গুরুত্ব"),
]
KINDS = [("tree", "🌳", "পড়ার গাছ", "শেষ মুহূর্তের রিভিশন"),
         ("short", "✔", "সংক্ষিপ্ত প্রশ্নোত্তর", "১ নম্বর · উত্তরসহ"),
         ("saq", "✎", "২–৩ নম্বরের প্রশ্ন", "উত্তর নিজে লেখো"),
         ("broad", "❏", "রচনাধর্মী প্রশ্ন", "৪–৫ নম্বর")]

bn = lambda n: str(n).translate(BN)
cards = []
total = 0
for slug, title, colour, note in SUBJECTS:
    c = counts.get(slug, {})
    tiles = []
    for k, icon, label, sub in KINDS:
        n = c.get(k)
        total += n or 0
        meta = f"{bn(n)}টি প্রশ্ন · {sub}" if n else sub
        tiles.append(f'<a class="tile" href="{slug}-{k}.html"><span class="ic">{icon}</span>'
                     f'<span class="lb">{label}</span><span class="mt">{meta}</span></a>')
    prep = c.get("saq", 0) + c.get("broad", 0)
    badge = f'<span class="badge">{note}</span>' if note else ""
    cards.append(f'''<section class="card" style="--c:{colour}" data-slug="{slug}" data-total="{prep}">
  <h2>{H.escape(title)}{badge}</h2>
  <div class="tiles">{"".join(tiles)}</div>
  <p class="prog"><span class="bar"><span></span></span><span class="txt"></span></p>
</section>''')

PAGE = f'''<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>মাধ্যমিক প্রস্তুতি — হোম</title>
<meta name="claude:search" content="Home page for Madhyamik (WBBSE Class 10) Bengali study material: for each subject a revision tree, short questions with answers, 2-3 mark questions and broad questions, each printable / save as PDF.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;500;600;700&family=Tiro+Bangla&display=swap" rel="stylesheet">
<style>
/* Home: one card per subject, four big doors (tree, 1-mark Q&A, 2-3 mark, broad), a "prepared" progress bar per subject. */
:root{{color-scheme:light dark;--desk:light-dark(#e6e9ef,#191c23);--paper:#fff;--ink:#1b2235;--mute:#5e677b}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--desk);font:16px/1.45 "Hind Siliguri","Noto Sans Bengali",system-ui,sans-serif;color:var(--ink)}}
.sheet{{width:min(980px,100% - 24px);margin:20px auto 32px;background:var(--paper);padding:clamp(18px,4vw,36px) clamp(14px,3.5vw,32px);border-radius:6px;box-shadow:0 10px 30px rgba(20,30,50,.18)}}
.top{{text-align:center;margin-bottom:22px}}
.kicker{{font-size:13.5px;color:var(--mute);margin:0 0 8px}}
h1{{display:inline-block;margin:0;background:#1b2235;color:#fff;font:400 clamp(26px,5vw,36px)/1.15 "Tiro Bangla",serif;padding:10px 32px;border-radius:14px}}
.how{{font-size:14px;color:var(--mute);margin:12px auto 0;max-width:68ch}}
.how b{{color:var(--ink)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,420px),1fr));gap:16px}}
.card{{border:1.5px solid color-mix(in srgb,var(--c) 40%,#fff);border-radius:14px;padding:12px 14px 10px;background:color-mix(in srgb,var(--c) 4%,#fff)}}
h2{{margin:0 0 10px;font:400 24px/1.2 "Tiro Bangla",serif;color:var(--c);display:flex;align-items:center;gap:10px}}
.badge{{font:600 11.5px/1 "Hind Siliguri",sans-serif;background:var(--c);color:#fff;border-radius:999px;padding:4px 9px}}
.tiles{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}}
.tile{{display:grid;grid-template-columns:auto 1fr;gap:0 9px;align-items:center;text-decoration:none;color:var(--ink);background:#fff;border:1px solid color-mix(in srgb,var(--c) 30%,#fff);border-radius:10px;padding:9px 11px;transition:transform .12s,box-shadow .12s}}
.tile:hover{{transform:translateY(-1px);box-shadow:0 4px 12px rgba(20,30,50,.12);border-color:var(--c)}}
.ic{{grid-row:1/3;width:32px;height:32px;border-radius:9px;display:grid;place-items:center;background:var(--c);color:#fff;font-size:16px}}
.lb{{font-weight:600;font-size:15px;line-height:1.25}}
.mt{{font-size:12.5px;color:var(--mute)}}
.prog{{display:flex;align-items:center;gap:8px;margin:10px 0 0;font-size:12.5px;color:var(--mute)}}
.prog .bar{{flex:1;height:7px;border-radius:9px;background:color-mix(in srgb,var(--c) 15%,#fff);overflow:hidden}}
.prog .bar span{{display:block;height:100%;width:0;background:var(--c)}}
.foot{{margin-top:22px;font-size:13px;color:var(--mute);text-align:center}}
@media(max-width:420px){{.tiles{{grid-template-columns:minmax(0,1fr)}}}}
</style>
</head>
<body>
<main class="sheet">
  <header class="top">
    <p class="kicker">মাধ্যমিক (WBBSE) · দশম শ্রেণি · মোট {bn(total)}টি প্রশ্ন</p>
    <h1>মাধ্যমিক প্রস্তুতি</h1>
    <p class="how">প্রতিটি বিষয়ে চারটি অংশ — <b>পড়ার গাছ</b> (শেষ মুহূর্তের রিভিশন), <b>সংক্ষিপ্ত প্রশ্নোত্তর</b> (উত্তর লুকিয়ে নিজেকে যাচাই করো), <b>২–৩ নম্বরের প্রশ্ন</b> ও <b>রচনাধর্মী প্রশ্ন</b> (উত্তর খাতায় লিখে অভ্যাস করো, তৈরি হলে টিক দাও)। প্রতিটি পাতার উপরে <b>“⤓ PDF সেভ করো”</b> বোতাম আছে — চাপলে প্রিন্ট উইন্ডো খুলবে, সেখানে Destination-এ <b>“Save as PDF”</b> বেছে নিলেই PDF ডাউনলোড হবে।</p>
  </header>
  <div class="grid">
{"".join(cards)}
  </div>
  <p class="foot">অগ্রগতির বার = ২–৩ নম্বর ও রচনাধর্মী প্রশ্নে যত টিক দিয়েছ (শুধু এই ব্রাউজারে মনে থাকে)।</p>
</main>
<script>
{{
let done = {{}}; try {{ done = JSON.parse(localStorage.getItem("study-q-done")) || {{}}; }} catch {{}}
const bn = s => String(s).replace(/\\d/g, d => "০১২৩৪৫৬৭৮৯"[d]);
document.querySelectorAll(".card").forEach(c => {{
  const slug = c.dataset.slug, total = +c.dataset.total;
  const n = Object.keys(done).filter(k => k.startsWith(slug + "-saq-") || k.startsWith(slug + "-broad-")).length;
  c.querySelector(".prog .bar span").style.width = (total ? 100 * n / total : 0) + "%";
  c.querySelector(".prog .txt").textContent = `${{bn(n)}}/${{bn(total)}} প্রশ্ন তৈরি`;
}});
}}
</script>
</body>
</html>
'''
(OUT / "index.html").write_text(PAGE)
print("index.html written, total questions:", total)
