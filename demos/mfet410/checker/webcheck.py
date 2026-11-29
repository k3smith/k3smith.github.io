"""Browser entry point for the MFET 410 checker (runs under Pyodide; also works in CPython).

run(main_text, sub_text, material, setup, main_name, sub_name, part) returns a JSON string with the
report (summary, findings, part feature results, tools) and the geometry the page plots.
"""
import json, math, os, re
import numpy as np
import gcheck
from gcheck import Checker, MAT_NAMES, MACHINES, lathe_map, part_outline

WORK = '/tmp/mfet410check'
MAX_MOVES = 40000


def _safe(name, default):
    name = os.path.basename(name or '') or default
    name = re.sub(r'[^A-Za-z0-9._-]+', '_', name)
    return name if name.lower().endswith(('.nc', '.txt', '.tap', '.ngc')) else name + '.nc'


def _clean(o):
    if isinstance(o, (bool, np.bool_)): return bool(o)
    if isinstance(o, (int, np.integer)): return int(o)
    if isinstance(o, (float, np.floating)):
        o = float(o); return round(o, 4) if math.isfinite(o) else None
    if isinstance(o, (list, tuple)): return [_clean(x) for x in o]
    if isinstance(o, set): return sorted(_clean(x) for x in o if x is not None)
    if isinstance(o, dict): return {str(k): _clean(v) for k, v in o.items()}
    return o


def run(main_text, sub_text='', material='', setup='auto', main_name='program.nc', sub_name='subprogram.nc', part='auto'):
    os.makedirs(WORK, exist_ok=True)
    for f in os.listdir(WORK):
        os.remove(os.path.join(WORK, f))
    files = []
    p = os.path.join(WORK, _safe(main_name, 'program.nc'))
    open(p, 'w', encoding='utf-8').write(main_text)
    files.append(p)
    if sub_text and sub_text.strip():
        q = os.path.join(WORK, _safe(sub_name, 'subprogram.nc'))
        if q == p: q = os.path.join(WORK, 'sub_' + os.path.basename(p))
        open(q, 'w', encoding='utf-8').write(sub_text)
        files.append(q)
    try:
        ck = Checker(files, material or None, setup or 'auto', None, part or 'auto').run()
    except Exception as e:  # a program the interpreter cannot read at all
        return json.dumps(dict(ok=False, error=f'{type(e).__name__}: {e}'))

    out = dict(ok=True, kind=ck.kind, machine=MACHINES[ck.kind]['name'], setup=ck.setup, part=part_outline(gcheck.PART),
               material=MAT_NAMES.get(ck.material, 'not given'), files=[os.path.basename(f) for f in files],
               summary=ck.summary(), findings=[vars(f) for f in ck.F], intent=getattr(ck, 'intent', None),
               text=ck.text())
    out['tools'] = [dict(T=r['T'], desc=r['desc'], S=sorted(x for x in r['S'] if x), F=sorted(x for x in r['F'] if x),
                         css=bool(r['css'])) for r in ck.tool_table()]
    m = ck.I.m
    mv = []
    if ck.kind == 'mill':
        for x in m.moves:
            a, b = x['a'], x['b']
            if max(abs(a['X']), abs(a['Y']), abs(a['Z']), abs(b['X']), abs(b['Y']), abs(b['Z'])) >= 900: continue
            mv.append([x['tool'] or 0, 1 if x['rapid'] else 0, a['X'], a['Y'], a['Z'], b['X'], b['Y'], b['Z']])
        out['holes'] = [[e['tool'] or 0, e['X'], e['Y']] for e in m.events if e['kind'] == 'hole']
    else:
        mp = lathe_map(ck.setup) or (lambda X, Z: (abs(X) / 2.0, Z))
        for x in m.moves:
            a, b = x['a'], x['b']
            if max(abs(a['X']), abs(a['Z']), abs(b['X']), abs(b['Z'])) >= 299: continue
            r0, z0 = mp(a['X'], a['Z']); r1, z1 = mp(b['X'], b['Z'])
            mv.append([x['tool'] or 0, 1 if x['rapid'] else 0, z0, r0, z1, r1])
        if hasattr(ck, 'stock_final'):
            rr, zl, st = ck.stock_final
            k = 10  # 0.5 mm cells for the plot
            nr, nz = st.shape[0] // k, st.shape[1] // k
            ds = st[:nr * k, :nz * k].reshape(nr, k, nz, k).mean(axis=(1, 3)) > 0.5
            pz = (zl[:nz * k].reshape(nz, k).mean(axis=1) + gcheck.PART.L) if ck.setup == 'op10' else -zl[:nz * k].reshape(nz, k).mean(axis=1)
            runs = []
            for i in range(nr):
                row = ds[i]; j = 0
                while j < nz:
                    if row[j]:
                        j0 = j
                        while j < nz and row[j]: j += 1
                        runs.append([i, j0, j])
                    else: j += 1
            out['stock'] = dict(dr=float(rr[k] - rr[0]), r0=float(rr[:nr * k].reshape(nr, k).mean(axis=1)[0]),
                                pz=[float(v) for v in pz], runs=runs)
    out['moves_truncated'] = len(mv) > MAX_MOVES
    out['moves'] = mv[:MAX_MOVES]
    return json.dumps(_clean(out))


def report_html(result_json, svg=''):
    """Standalone HTML report for download (same content as gcheck --html, plus the plot)."""
    import html as H
    r = json.loads(result_json)
    col = {'ERROR': '#b3261e', 'WARN': '#8a5a00', 'INFO': '#1F3A5F'}
    c = r['summary']
    rows = ''.join(f'<tr><td style="color:{col[f["sev"]]};font-weight:700">{f["sev"]}</td><td>{f["code"]}</td><td>{H.escape(f["where"] or "")}</td><td>{H.escape(f["msg"])}</td></tr>' for f in r['findings'])
    intent = ''
    if r.get('intent'):
        intent = f'<h2>{r.get("part", {}).get("name", "Part")} features</h2><table><tr><th></th><th>Feature</th><th>Result</th></tr>' + ''.join(
            f'<tr><td>{"&#10004;" if ok else "&#10008;"}</td><td>{H.escape(n)}</td><td>{H.escape(note)}</td></tr>' for n, ok, note in r['intent']) + '</table>'
    tools = ''.join(f'<tr><td>T{t["T"]}</td><td>{H.escape(t["desc"])}</td><td>{", ".join(f"{v:g}" for v in t["S"])} {"m/min (G96)" if t["css"] else "rpm"}</td><td>{", ".join(f"{v:g}" for v in t["F"])}</td></tr>' for t in r['tools'])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>MFET 410 program check</title>
<style>body{{font-family:Arial,Helvetica,sans-serif;max-width:1100px;margin:24px auto;color:#222;padding:0 16px}}h1{{color:#1F3A5F}}table{{border-collapse:collapse;width:100%;margin:12px 0}}td,th{{border:1px solid #ccd;padding:5px 8px;text-align:left;vertical-align:top;font-size:14px}}th{{background:#E7EDF4}}.sum{{font-size:18px}}svg{{max-width:100%;height:auto}}</style></head><body>
<h1>MFET 410 program check</h1><p>{H.escape(", ".join(r["files"]))}<br>Machine {r["machine"]}; material {H.escape(r["material"])}; part {r.get("part", {}).get("name", "")}; setup {r["setup"]}</p>
<p class="sum"><b style="color:#b3261e">{c["ERROR"]} errors</b>, <b style="color:#8a5a00">{c["WARN"]} warnings</b>, {c["INFO"]} notes</p>{intent}
<h2>Findings</h2><table><tr><th>Severity</th><th>Rule</th><th>Where</th><th>Message</th></tr>{rows or "<tr><td colspan=4>none</td></tr>"}</table>
<h2>Tools used</h2><table><tr><th>Tool</th><th>Description</th><th>Speed</th><th>Feed</th></tr>{tools}</table>
<h2>Tool paths</h2>{svg}
<p style="color:#5a6b80">MFET 410 Program Checker. This report checks the program against course rules and the {r.get("part", {}).get("name", "part")} drawing. It does not replace a simulator, and a clean report does not prove a program is safe to run on a machine.</p></body></html>'''
