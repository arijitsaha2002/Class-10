"""Merge qa/add-<slug>.txt into qa/<slug>.txt (short section) and report duplicates."""
import re, sys, difflib
from pathlib import Path
Q = Path(__file__).parent / "qa"

def norm(s):
    return re.sub(r"[\s‘’'\"?।,.;:()—\-–/]+", "", s)

def merge(slug):
    add = Q / f"add-{slug}.txt"
    lines = (Q / f"{slug}.txt").read_text().splitlines()
    adds, ch = {}, None
    for l in add.read_text().splitlines():
        if l.startswith("## "): ch = l; adds[ch] = []
        elif "|" in l: adds[ch].append(l)
    out, sec, cur = [], None, None
    def flush():
        if sec == "@short" and cur in adds: out.extend(adds.pop(cur))
    for l in lines:
        if l.startswith("@") or l.startswith("## "):
            flush()
            if l.startswith("@"): sec = l.strip(); cur = None
            else: cur = l
        out.append(l)
    flush()
    assert not adds, f"unmatched chapters: {list(adds)}"
    (Q / f"{slug}.txt").write_text("\n".join(out) + "\n")
    add.unlink()

def dupes(slug):
    items = []
    sec = None
    for l in (Q / f"{slug}.txt").read_text().splitlines():
        if l.startswith("@"): sec = l
        elif sec == "@short" and "|" in l:
            q, a = l.split("|", 1); items.append((q.strip(), a.strip()))
    seen, n = {}, 0
    for i, (q, a) in enumerate(items):
        k = norm(q)
        if k in seen: print("EXACT:", q); n += 1
        seen[k] = i
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (q1, a1), (q2, a2) = items[i], items[j]
            r = difflib.SequenceMatcher(None, norm(q1), norm(q2)).ratio()
            if r > 0.86 or (r > 0.6 and norm(a1) == norm(a2)):
                print(f"NEAR {r:.2f}: {q1} [{a1}]  ||  {q2} [{a2}]"); n += 1
    print(slug, "short:", len(items), "flags:", n)

for slug in sys.argv[1:]:
    if (Q / f"add-{slug}.txt").exists(): merge(slug)
    dupes(slug)
