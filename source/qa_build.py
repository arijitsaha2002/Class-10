"""Build question pages + home page.

qa/<slug>.txt format:
  @short | @saq | @broad      starts a section
  ## Chapter heading          starts a chapter
  question | answer           (short)   one per line
  question                    (saq/broad)
  # comment lines ignored
"""
import html as H, json, re, sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")

SUBJECTS = [  # slug, title, colour, english?
    ("bangla", "বাংলা", "#b0353a", False),
    ("english", "English", "#cf5c0c", True),
    ("ganit", "গণিত", "#6a3fb5", False),
    ("bhouto-bigyan", "ভৌত বিজ্ঞান", "#1f5fbf", False),
    ("jibon-bigyan", "জীবন বিজ্ঞান", "#1d8a5a", False),
    ("itihas", "ইতিহাস", "#8a5a14", False),
    ("bhugol", "ভূগোল", "#0f7c86", False),
]
KINDS = [  # kind, file suffix, label, blurb
    ("tree", "tree", "পড়ার গাছ", "শেষ মুহূর্তের রিভিশন"),
    ("short", "short", "সংক্ষিপ্ত প্রশ্নোত্তর", "১ নম্বর · উত্তরসহ"),
    ("saq", "saq", "২–৩ নম্বরের প্রশ্ন", "উত্তর নিজে লেখো"),
    ("broad", "broad", "রচনাধর্মী প্রশ্ন", "৪–৫ নম্বর · উত্তর নিজে লেখো"),
]


def parse(path):
    data = {"short": [], "saq": [], "broad": []}
    sec = ch = None
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("# "):
            continue
        if line.startswith("@"):
            sec = line[1:].strip(); ch = None; continue
        if line.startswith("## "):
            ch = {"name": line[3:].strip(), "items": []}
            data[sec].append(ch); continue
        if sec == "short":
            if "|" not in line:
                raise SystemExit(f"{path.name}: short item without answer: {line}")
            q, a = line.split("|", 1)
            ch["items"].append((q.strip(), a.strip()))
        else:
            ch["items"].append((line, None))
    return data


CSS = """
@page{size:A4;margin:12mm}
:root{color-scheme:light dark;--desk:light-dark(#e6e9ef,#191c23);--paper:#fff;--ink:#1b2235;--mute:#5e677b;--rule:#d9dee7}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--desk);font:16px/1.5 "Hind Siliguri","Noto Sans Bengali",system-ui,sans-serif;color:var(--ink);overflow-x:clip}
.bar{max-width:210mm;margin:14px auto 8px;padding:0 12px;display:flex;flex-direction:column;gap:7px;font-size:14px;color:light-dark(#4b5466,#a3abbd)}
.row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.row a,.row button{font:inherit;font-size:13.5px;color:inherit;text-decoration:none;padding:3px 11px;border-radius:999px;border:1px solid light-dark(#c5ccd8,#3a4150);background:transparent;cursor:pointer}
.row a[aria-current]{background:light-dark(#1b2235,#e6e9ef);color:light-dark(#fff,#1b2235);border-color:transparent}
.row .sp{flex:1}
.row .pdf{background:var(--c);color:#fff;border-color:transparent;font-weight:600}
.sheet{width:min(210mm,100% - 24px);margin:0 auto 32px;background:var(--paper);padding:clamp(18px,4vw,13mm) clamp(14px,3.5vw,12mm);border-radius:4px;box-shadow:0 10px 30px rgba(20,30,50,.18)}
.top{text-align:center;margin-bottom:10px}
.kicker{font-size:13.5px;color:var(--mute);margin:0 0 8px}
h1{display:inline-block;margin:0;background:var(--c);color:#fff;font:400 clamp(22px,4.5vw,30px)/1.2 "Tiro Bangla",serif;padding:9px 26px;border-radius:14px}
.meta{font-size:13.5px;color:var(--mute);margin:8px 0 0}
.toc{display:flex;flex-wrap:wrap;gap:5px 6px;justify-content:center;margin:12px 0 4px}
.toc a{font-size:12.5px;color:var(--c);text-decoration:none;border:1px solid color-mix(in srgb,var(--c) 35%,#fff);border-radius:6px;padding:1px 8px}
h2{font:600 18px/1.3 "Hind Siliguri",sans-serif;color:var(--c);margin:22px 0 8px;padding:0 0 4px;border-bottom:2px solid color-mix(in srgb,var(--c) 40%,#fff);break-after:avoid;scroll-margin-top:12px}
h2 small{font-weight:500;font-size:13px;color:var(--mute);margin-left:6px}
ol{margin:0;padding:0 0 0 2.2em;list-style-type:bengali}
.en ol{list-style-type:decimal}
li{padding:3px 0 5px;break-inside:avoid}
li::marker{color:var(--c);font-weight:700}
.q{font-weight:500}
.a{display:block;margin-top:2px;font-size:14.5px;color:#14532d;background:#eaf6ee;border-radius:6px;padding:1px 8px;width:fit-content;max-width:100%}
.a::before{content:"উ: ";font-weight:700}
.en .a::before{content:"Ans: "}
.a{cursor:pointer;position:relative}
.a.hid{color:transparent;background:#eef1f6;outline:1px dashed #c3cad6;user-select:none;min-width:9.5em}
.a.hid::after{content:"👁 উত্তর দেখো";position:absolute;left:8px;top:1px;color:#5e677b;font-weight:600}
.en .a.hid::after{content:"👁 Show answer"}
.chtog{float:right;font:inherit;font-size:12.5px;font-weight:600;color:var(--c);background:#fff;border:1px solid color-mix(in srgb,var(--c) 45%,#fff);border-radius:999px;padding:1px 10px;cursor:pointer;margin-top:2px}
.score{font-size:13px;color:var(--mute)}
.tick{float:right;margin:4px 0 0 8px;accent-color:var(--c);width:15px;height:15px}
li:has(.tick:checked) .q{color:var(--mute)}
.broad li{padding:5px 0 8px;border-bottom:1px dashed var(--rule)}
.foot{margin-top:9mm;padding-top:6px;border-top:1px dashed #cfd5df;display:flex;justify-content:space-between;gap:12px;font-size:13px;color:var(--mute)}
@media print{
  body{background:#fff}.bar,.tick,.toc{display:none}
  .sheet{width:auto;margin:0;padding:0;box-shadow:none}
  .cols{columns:2;column-gap:8mm}
  .a,.a.hid{color:#14532d!important;background:#eaf6ee!important;outline:0!important;min-width:0}
  .a.hid::after,.chtog,.score{display:none!important}
  h2{break-inside:avoid}
}
"""

JS = """
{
const bn = s => String(s).replace(/\\d/g, d => "০১২৩৪৫৬৭৮৯"[d]);
const KEY = "study-q-done";
let done = {}; try { done = JSON.parse(localStorage.getItem(KEY)) || {}; } catch {}
document.querySelectorAll(".tick").forEach(b => {
  b.checked = !!done[b.dataset.k];
  b.addEventListener("change", () => { b.checked ? done[b.dataset.k] = 1 : delete done[b.dataset.k]; try { localStorage.setItem(KEY, JSON.stringify(done)); } catch {} });
});
const sheet = document.querySelector(".sheet"), en = sheet.classList.contains("en");
const ans = [...document.querySelectorAll(".a")];
if (ans.length) {
  const L = en ? {show: "Show answers", hide: "Hide answers"} : {show: "উত্তর দেখাও", hide: "উত্তর লুকাও"};
  const score = document.getElementById("score");
  const paint = () => {
    document.querySelectorAll(".chtog").forEach(b => {
      const hidden = b.closest("h2").nextElementSibling.querySelectorAll(".a.hid").length;
      b.textContent = hidden ? L.show : L.hide;
    });
    const open = ans.filter(a => !a.classList.contains("hid")).length;
    if (score) score.textContent = en ? `${open}/${ans.length} answers open` : `${bn(open)}/${bn(ans.length)} উত্তর খোলা`;
  };
  const setAll = (list, hide) => { list.forEach(a => a.classList.toggle("hid", hide)); paint(); };
  setAll(ans, true);                                    /* practice mode: start hidden */
  document.getElementById("hideAll").onclick = () => setAll(ans, true);
  document.getElementById("showAll").onclick = () => setAll(ans, false);
  sheet.addEventListener("click", e => {
    const b = e.target.closest(".chtog");
    if (b) { const list = [...b.closest("h2").nextElementSibling.querySelectorAll(".a")]; setAll(list, !list.some(a => a.classList.contains("hid"))); return; }
    const a = e.target.closest(".a");
    if (a) { a.classList.toggle("hid"); paint(); }
  });
}
document.getElementById("pdf").onclick = () => print();
}
"""

FONTS = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;500;600;700&family=Tiro+Bangla&display=swap" rel="stylesheet">'''


def nav(slug, kind):
    subj = "".join(
        f'<a href="{s}-{kind}.html"{" aria-current=page" if s == slug else ""}>{H.escape(t)}</a>'
        for s, t, _, _ in SUBJECTS)
    kinds = "".join(
        f'<a href="{slug}-{k}.html"{" aria-current=page" if k == kind else ""}>{lab}</a>'
        for k, _, lab, _ in KINDS)
    return f'<div class="row"><a href="index.html">⌂ হোম</a>{subj}</div><div class="row">{kinds}'


def bn(n, en):
    return str(n) if en else str(n).translate(BN)


BN_TEXT = {"itihas", "bangla"}


def page(slug, title, colour, en, kind, chapters):
    if slug in BN_TEXT:
        chapters = [{"name": c["name"].translate(BN), "items": [(q.translate(BN), a.translate(BN) if a else a) for q, a in c["items"]]} for c in chapters]
    label = dict((k, l) for k, _, l, _ in KINDS)[kind]
    total = sum(len(c["items"]) for c in chapters)
    toc = "".join(f'<a href="#ch{i}">{H.escape(c["name"])}</a>' for i, c in enumerate(chapters, 1))
    body = []
    for i, c in enumerate(chapters, 1):
        items = []
        for j, (q, a) in enumerate(c["items"], 1):
            k = f"{slug}-{kind}-{i}-{j}"
            tick = f'<input class="tick" type="checkbox" data-k="{k}" aria-label="তৈরি">' if kind != "short" else ""
            ans = f'<span class="a">{H.escape(a)}</span>' if a is not None else ""
            items.append(f'<li>{tick}<span class="q">{H.escape(q)}</span>{ans}</li>')
        chbtn = '<button type="button" class="chtog"></button>' if kind == "short" else ""
        body.append(f'<h2 id="ch{i}">{chbtn}{H.escape(c["name"])}<small>{bn(len(c["items"]), en)}টি</small></h2>'
                    f'<div class="cols"><ol>{"".join(items)}</ol></div>')
    toggle = ('<span class="score" id="score"></span><button type="button" id="hideAll">{}</button><button type="button" id="showAll">{}</button>'
              .format(*(("Hide all", "Show all") if en else ("সব লুকাও", "সব দেখাও")))) if kind == "short" else ""
    hint = {"short": "অনুশীলন: উত্তর লুকোনো থাকে — আগে নিজে বলো, তারপর ‘👁 উত্তর দেখো’-তে ক্লিক করে মিলিয়ে নাও (আবার ক্লিক করলে লুকোবে)। প্রতিটি অধ্যায়ের পাশে আলাদা বোতাম আছে। PDF/প্রিন্টে সব উত্তর দেখা যাবে।",
            "saq": "প্রতিটি প্রশ্নের উত্তর খাতায় লিখে অভ্যাস করো। তৈরি হয়ে গেলে ডান পাশের ঘরে টিক দাও (এই ব্রাউজারে মনে থাকবে)।",
            "broad": "প্রতিটি প্রশ্নের পূর্ণাঙ্গ উত্তর লিখে অভ্যাস করো। তৈরি হয়ে গেলে ডান পাশের ঘরে টিক দাও (এই ব্রাউজারে মনে থাকবে)।"}[kind]
    return f'''<!DOCTYPE html>
<html lang="{"en" if en else "bn"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H.escape(title)} — {label}</title>
<meta name="claude:search" content="Madhyamik (WBBSE Class 10) {H.escape(title)} {kind} question bank, chapter-wise, printable / save as PDF.">
{FONTS}
<style>:root{{--c:{colour}}}{CSS}</style>
</head>
<body>
<div class="bar">{nav(slug, kind)}<span class="sp"></span>{toggle}<button type="button" class="pdf" id="pdf">⤓ PDF সেভ করো</button></div></div>
<main class="sheet{" en" if en else ""}{" broad" if kind == "broad" else ""}">
  <header class="top">
    <p class="kicker">মাধ্যমিক (WBBSE) · দশম শ্রেণি</p>
    <h1>{H.escape(title)} · {label}</h1>
    <p class="meta">{bn(len(chapters), en)}টি অধ্যায় · মোট {bn(total, en)}টি প্রশ্ন — {hint}</p>
    <nav class="toc">{toc}</nav>
  </header>
  {"".join(body)}
  <footer class="foot"><span>নাম: ______________________</span><span>তারিখ: ____________</span></footer>
</main>
<script>{JS}</script>
</body>
</html>'''


counts = {}
for slug, title, colour, en in SUBJECTS:
    src = HERE / "qa" / f"{slug}.txt"
    if not src.exists():
        continue
    data = parse(src)
    counts[slug] = {}
    for kind in ("short", "saq", "broad"):
        if data[kind]:
            (OUT / f"{slug}-{kind}.html").write_text(page(slug, title, colour, en, kind, data[kind]))
            counts[slug][kind] = sum(len(c["items"]) for c in data[kind])
    print(slug, counts[slug])
(HERE / "qa_counts.json").write_text(json.dumps(counts))
