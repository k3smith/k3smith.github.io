#!/usr/bin/env python3
"""Check every steel named in the MET 320 demos against materials.json (Mott Appendix 3).

Usage:  python check_materials.py            (run from demos/met320/shared, or pass the demo folder)
        python check_materials.py ../
Exit code 0 = every value matches a table row; 1 = at least one mismatch or unlisted condition.
"""
import json, re, sys, html, pathlib

here = pathlib.Path(__file__).resolve().parent
demo_dir = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent
data = json.loads((here / "materials.json").read_text(encoding="utf-8"))
table = {(r["sae"], r["condition"].lower()): r for r in data["steels"]}

COND = {"hr": "hot-rolled", "hot-rolled": "hot-rolled", "hot rolled": "hot-rolled",
        "cd": "cold-drawn", "cold-drawn": "cold-drawn", "cold drawn": "cold-drawn",
        "annealed": "annealed"}
pat = re.compile(r"(?:AISI|SAE)\s+(\d{4}|12L13)\s+(HR|CD|hot[- ]rolled|cold[- ]drawn|annealed|[OW]QT(?:\s*\d{3,4})?)", re.I)
num = lambda key, s: re.search(key + r"\s*(?:=|≈)?\s*(\d{2,4})", s)

problems = 0
for f in sorted(demo_dir.glob("M0*.html")):
    text = html.unescape(re.sub(r"<[^>]+>", "", f.read_text(encoding="utf-8")))
    seen = set()
    for m in pat.finditer(text):
        sae, cond_raw = m.group(1), re.sub(r"\s+", " ", m.group(2).strip())
        cond = COND.get(cond_raw.lower(), cond_raw.upper())
        tail = text[m.end(): m.end() + 90].split("\n")[0]
        sy, su = num(r"S\s*y", tail), num(r"S\s*u", tail)
        key = (sae, cond, sy.group(1) if sy else None, su.group(1) if su else None)
        if key in seen:
            continue
        seen.add(key)
        row = table.get((sae, cond.lower()))
        label = f"{f.name}: {sae} {cond_raw}"
        if row is None:
            print(f"NOT IN TABLE  {label}"); problems += 1; continue
        for name, got in (("Sy", sy), ("Su", su)):
            if got and float(got.group(1)) != row[name + "_MPa"]:
                print(f"MISMATCH      {label}: {name} {got.group(1)} MPa, table says {row[name + '_MPa']:.0f}")
                problems += 1
        if not sy and not su:
            print(f"ok (no value) {label}")
        elif all(not g or float(g.group(1)) == row[n + "_MPa"] for n, g in (("Sy", sy), ("Su", su))):
            print(f"ok            {label}")
print(f"\n{problems} problem(s)")
sys.exit(1 if problems else 0)
