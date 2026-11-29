"""MFET 410 program checker: rules, SPH-410 and SPH-430 intent checks, plots, and reports.

Usage:
  python mfet410_gcheck.py MAIN.nc [SUBPROGRAM.nc ...] --material 6061|NAB|316L|17-4
                           [--part auto|SPH-410|SPH-430] [--setup auto|op10|op20|op30|none] [--html report.html] [--plot plot.png]

A finding is ERROR (the program is wrong or unsafe), WARN (a process or programming problem
to fix or justify), or INFO (worth knowing). The checker reads programs; it does not replace a
simulator, and a clean report does not prove a program is safe to run on a machine.
"""
import math, re, json, sys, os, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gcore import Interpreter, load_programs, LOAD_ERRORS, Finding, MacroError

# ------------------------------------------------------------------ course data
MATERIALS = ['6061', 'NAB', '316L', '17-4']
MAT_NAMES = {'6061': '6061-T6 aluminum', 'NAB': 'C95800 nickel-aluminum bronze', '316L': '316L stainless steel', '17-4': '17-4 PH stainless (H1150)'}
# course values: vc (m/min) and f (mm/rev) or fz (mm/tooth), by operation; order 6061, NAB, 316L, 17-4
COURSE = {
 'turn_rough':  dict(vc=(690, 195, 245, 210), f=(0.30, 0.25, 0.25, 0.25)),
 'turn_finish': dict(vc=(965, 185, 235, 205), f=(0.20, 0.20, 0.20, 0.20)),
 'lathe_drill': dict(vc=(120, 80, 60, 55), f=(0.20, 0.15, 0.12, 0.12)),
 'bore_rough':  dict(vc=(300, 150, 150, 130), f=(0.20, 0.20, 0.15, 0.15)),
 'bore_finish': dict(vc=(400, 180, 200, 180), f=(0.10, 0.10, 0.10, 0.10)),
 'groove':      dict(vc=(200, 100, 90, 80), f=(0.08, 0.06, 0.05, 0.05)),
 'thread':      dict(vc=(150, 90, 80, 70)),
 'spot':        dict(vc=(120, 70, 50, 45), f=(0.10, 0.08, 0.06, 0.06)),
 'drill':       dict(vc=(150, 80, 60, 55), f=(0.25, 0.18, 0.12, 0.12)),
 'drill_small': dict(vc=(150, 80, 60, 55), f=(0.18, 0.14, 0.10, 0.10)),
 'cbore':       dict(vc=(120, 60, 50, 45), f=(0.10, 0.08, 0.06, 0.06)),
 'ream':        dict(vc=(40, 25, 15, 15), f=(0.30, 0.25, 0.20, 0.20)),
 'mill':        dict(vc=(400, 140, 120, 110), fz=(0.08, 0.05, 0.05, 0.05)),
 'disc':        dict(vc=(300, 120, 100, 90), fz=(0.08, 0.05, 0.04, 0.04)),
}
OK_BAND, BAD_BAND = (0.65, 1.35), (0.4, 2.0)
MACHINES = {'mill': dict(name='VMC-R1', rpm=12000, travel=(760, 450, 510)),
            'lathe': dict(name='TC-R1', rpm=4500)}

def load_tooltable(path=None):
    if path:
        return json.load(open(path))
    from tools import MILL_TOOLS, LATHE_TOOLS
    return {'mill': {t['T']: t for t in MILL_TOOLS}, 'lathe': {t['T']: t for t in LATHE_TOOLS}}

def tool_op(kind, tool, mat):
    """Map a course tool to an operation key in COURSE."""
    k = tool.get('kind', '')
    if kind == 'lathe':
        T = tool['T']
        return {1: 'turn_rough', 2: 'turn_finish', 3: 'groove', 4: 'thread', 5: 'lathe_drill', 6: 'bore_rough', 7: 'bore_finish',
                8: 'groove', 9: 'bore_rough', 10: 'bore_finish'}.get(T)
    if k == 'spot drill': return 'spot'
    if k == 'drill': return 'drill' if tool.get('D', 0) >= 10 else 'drill_small'
    if k == 'counter bore': return 'cbore'
    if k == 'reamer': return 'ream'
    if k == 'slot mill': return 'disc'
    if 'mill' in k: return 'mill'
    return None

# ------------------------------------------------------------------ part geometry (part coordinates = STEP model)
# Two parts: the SPH-410 (worked part in the course examples) and the SPH-430 (capstone part).
# Origin on datum B (bore axis) in face A, +Z toward the hub end. The active part is set by set_part().
class Part:
    def __init__(self, **k): self.__dict__.update(k)

def _bolts(n, r, a0): return [(r * math.cos(math.radians(a0 + 360.0 * k / n)), r * math.sin(math.radians(a0 + 360.0 * k / n))) for k in range(n)]

PARTS = {
 'SPH-410': Part(name='SPH-410', L=70.0, zE=18.0, rF=75.0, rH=45.0, rT=23.0, rB=26.0, zB=30.0, rel=(53.0, 58.0, 43.25),
                 flats=(18.0, 38.0, 40.0), bolts=_bolts(6, 60.0, 0.0), rb=5.5, Db=11.0, rcb=9.0, Dcb=18.0, cbz=7.0, cbtol=0.015, cbtxt='11.000 +/- 0.015',
                 dowels=[(0.0, 60.0), (0.0, -60.0)], rd=4.0, Dd=8.0, key=(20.0, 29.0, 5.0, 50.0, 70.0), groove=None, gallow=None,
                 prog=(4101, 4102, 4103, 4104), thread=dict(name='M90x2', major=90.0, P=2.0, zend=(-17.0, -12.0)),
                 chamfers=[(45.0, 70.0, 1.0, -1, -1), (75.0, 18.0, 1.0, -1, -1), (75.0, 0.0, 1.0, -1, +1), (26.0, 70.0, 0.5, +1, -1), (23.0, 0.0, 0.5, +1, +1)],
                 blank10=lambda R, PZ: (R <= 80) & (PZ >= -4) & (PZ <= 74),
                 raw20=lambda R, PZ: (R <= 80) & (R >= 23) & (PZ >= -4) & (PZ < 10), split20=10.0,
                 grid=(82.0, -80.0, 8.0)),
 'SPH-430': Part(name='SPH-430', L=82.0, zE=20.0, rF=88.0, rH=50.0, rT=27.5, rB=31.0, zB=22.0, rel=(63.0, 68.0, 48.25),
                 flats=(20.0, 44.0, 45.0), bolts=_bolts(8, 73.0, 22.5), rb=6.75, Db=13.5, rcb=10.0, Dcb=20.0, cbz=8.0, cbtol=0.015, cbtxt='12.000 +/- 0.015',
                 dowels=[(0.0, 65.0), (0.0, -65.0)], rd=5.0, Dd=10.0, key=(25.0, 34.3, 6.0, 58.0, 82.0),
                 groove=(51.4, 56.0, 2.64), gallow=(51.35, 56.0, 2.72),  # drawing: OD 112.0 primary, 4.6 +0.1/0 wide, 2.64 +0.08/0 deep
                 prog=(4301, 4302, 4303, 4304), thread=dict(name='M100x2', major=100.0, P=2.0, zend=(-19.0, -14.0)),
                 chamfers=[(50.0, 82.0, 1.0, -1, -1), (88.0, 20.0, 1.0, -1, -1), (88.0, 0.0, 1.0, -1, +1), (31.0, 82.0, 0.5, +1, -1), (27.5, 0.0, 0.5, +1, +1)],
                 # near-net blank: flange dia 190 from z -2 to 22, hub dia 106 to z 84, cored bore dia 50 through
                 blank10=lambda R, PZ: (R >= 25) & (((R <= 95) & (PZ >= -2) & (PZ <= 22)) | ((R <= 53) & (PZ > 22) & (PZ <= 84))),
                 raw20=lambda R, PZ: (R <= 95) & (R >= 27.5) & (PZ >= -2) & (PZ < 11), split20=11.0,
                 grid=(97.0, -88.0, 8.0)),
}
PART = PARTS['SPH-410']

def set_part(name):
    global PART, BOLTS, DOWELS, MILL_FEATURES, CHAMFERS, LATHE_SURFACES
    PART = PARTS[name]; P = PART
    BOLTS, DOWELS = P.bolts, P.dowels
    CHAMFERS = P.chamfers
    MILL_FEATURES = (
        [dict(name=f'Bolt hole {i+1} dia {P.Db:g} thru at ({x:.1f}, {y:.1f})', kind='hole', xy=(x, y), D=P.Db, top=P.zE, bottom=0.0, tol=0.3) for i, (x, y) in enumerate(BOLTS)] +
        [dict(name=f'Counterbore {i+1} dia {P.Dcb:g} x {P.zE - P.cbz:.3f} deep at ({x:.1f}, {y:.1f})', kind='cbore', xy=(x, y), D=P.Dcb, top=P.zE, bottom=P.cbz, tol=P.cbtol) for i, (x, y) in enumerate(BOLTS)] +
        [dict(name=f'Dowel hole {i+1} dia {P.Dd:g} H7 thru at ({x:.1f}, {y:.1f})', kind='dowel', xy=(x, y), D=P.Dd, top=P.zE, bottom=0.0, tol=0.0) for i, (x, y) in enumerate(DOWELS)] +
        [dict(name=f'Wrench flat {s} at Y{P.flats[2]*sg:+.0f}, Z{P.flats[0]:g} to Z{P.flats[1]:g}', kind='flat', y=P.flats[2] * sg, sgn=sg) for s, sg in (('+Y', 1), ('-Y', -1))])
    LATHE_SURFACES = lathe_surfaces(P)

def turned_solid(x, y, z):
    P = PART; r = math.hypot(x, y)
    if r < P.rT - 1e-9: return False
    if P.zB <= z <= P.L and r < P.rB - 1e-9: return False
    if P.groove and P.groove[0] < r < P.groove[1] and 0 <= z < P.groove[2]: return False
    if 0 <= z <= P.zE: return r <= P.rF
    if P.zE < z <= P.L:
        if P.rel[0] < z < P.rel[1] and r > P.rel[2]: return False
        return r <= P.rH
    return False

def final_solid(x, y, z):
    P = PART
    if not turned_solid(x, y, z): return False
    if P.flats[0] <= z <= P.flats[1] and abs(y) > P.flats[2]: return False
    for (bx, by) in P.bolts:
        d = math.hypot(x - bx, y - by)
        if d < P.rb and 0 <= z <= P.zE: return False
        if d < P.rcb and P.cbz <= z <= P.zE: return False
    for (dx, dy) in P.dowels:
        if math.hypot(x - dx, y - dy) < P.rd and 0 <= z <= P.zE: return False
    k = P.key
    if k[0] <= x <= k[1] and abs(y) < k[2] and k[3] <= z <= k[4]: return False  # key slot (EDM)
    return True

def turned_solid_v(x, y, z):
    """Vectorized turned_solid for numpy arrays (same boundaries)."""
    P = PART; r = np.hypot(x, y)
    bore = (r < P.rT - 1e-9) | ((z >= P.zB) & (z <= P.L) & (r < P.rB - 1e-9))
    flange = (z >= 0) & (z <= P.zE) & (r <= P.rF)
    hub = (z > P.zE) & (z <= P.L) & (r <= P.rH) & ~((z > P.rel[0]) & (z < P.rel[1]) & (r > P.rel[2]))
    s = ~bore & (flange | hub)
    if P.groove: s &= ~((r > P.groove[0]) & (r < P.groove[1]) & (z >= 0) & (z < P.groove[2]))
    return s

def final_solid_v(x, y, z):
    P = PART
    s = turned_solid_v(x, y, z) & ~((z >= P.flats[0]) & (z <= P.flats[1]) & (np.abs(y) > P.flats[2]))
    for (bx, by) in P.bolts:
        d = np.hypot(x - bx, y - by)
        s &= ~((d < P.rb) & (z >= 0) & (z <= P.zE)) & ~((d < P.rcb) & (z >= P.cbz) & (z <= P.zE))
    for (dx, dy) in P.dowels:
        s &= ~((np.hypot(x - dx, y - dy) < P.rd) & (z >= 0) & (z <= P.zE))
    k = P.key
    s &= ~((x >= k[0]) & (x <= k[1]) & (np.abs(y) < k[2]) & (z >= k[3]) & (z <= k[4]))
    return s

# lathe nominal boundary in (r, part z); chamfer zones allowed
def lathe_map(setup):
    L = PART.L
    if setup == 'op10': return lambda X, Z: (abs(X) / 2.0, L + Z)
    if setup == 'op20': return lambda X, Z: (abs(X) / 2.0, -Z)
    return None

def turned_section(r, z):  # 2D final turned part, revolved
    return turned_solid(r, 0.0, z)

def _allowed(r, z):
    g = PART.gallow  # material the drawing tolerance lets the program remove beyond the nominal (low-limit) groove
    return bool(g) and g[0] < r < g[1] and 0 <= z < g[2]

def turned_section_ch(r, z):
    """Final turned section with the allowed corner chamfers (and tolerance zones) removed."""
    if not turned_section(r, z): return False
    if _allowed(r, z): return False
    for (rc, zc, c, sr, sz) in PART.chamfers:
        dr, dz = (r - rc) * sr, (z - zc) * sz
        if dr >= 0 and dz >= 0 and dr + dz < c: return False
    return True

def turned_section_ch_v(r, z):
    s = turned_solid_v(r, np.zeros_like(r), z)
    g = PART.gallow
    if g: s &= ~((r > g[0]) & (r < g[1]) & (z >= 0) & (z < g[2]))
    for (rc, zc, c, sr, sz) in PART.chamfers:
        dr, dz = (r - rc) * sr, (z - zc) * sz
        s &= ~((dr >= 0) & (dz >= 0) & (dr + dz < c))
    return s

def lathe_surfaces(P):
    """Surfaces each setup must finish: (name, points (r, part z), outward normal (nr, nz), allowed material left)."""
    if P.name == 'SPH-410':
        return {
 'op10': [('Hub OD dia 90, z 20 to 52', [(45.0, z) for z in np.linspace(20, 52, 17)], (1, 0)),
          ('Thread major dia 90 before threading, z 59 to 68', [(45.0, z) for z in np.linspace(59, 68, 7)], (1, 0)),
          ('Face E, r 46 to 73', [(r, 18.0) for r in np.linspace(46, 73, 10)], (0, 1)),
          ('Flange OD dia 150, z 11 to 16.5', [(75.0, z) for z in np.linspace(11, 16.5, 6)], (1, 0)),
          ('Hub end face, r 27 to 43.5', [(r, 70.0) for r in np.linspace(27, 43.5, 8)], (0, 1)),
          ('Bore dia 52 H7, z 31 to 69', [(26.0, z) for z in np.linspace(31, 69, 20)], (-1, 0)),
          ('Bore shoulder at z 30', [(r, 30.0) for r in np.linspace(23.3, 25.7, 4)], (0, 1)),
          ('Bore dia 46, z 1 to 29', [(23.0, z) for z in np.linspace(1, 29, 12)], (-1, 0)),
          ('Thread relief dia 86.5, z 53.5 to 57.5', [(43.25, z) for z in np.linspace(53.5, 57.5, 5)], (1, 0))],
 'op20': [('Face A, r 24 to 73.5', [(r, 0.0) for r in np.linspace(24, 73.5, 15)], (0, -1)),
          ('Flange OD dia 150, z 1.5 to 10', [(75.0, z) for z in np.linspace(1.5, 10, 6)], (1, 0)),
          ('Bore entry chamfer 0.5 x 45 at face A', [(23.25, 0.25)], (-1, -1))]}
    return {
 'op10': [('Hub OD dia 100, z 21 to 62', [(50.0, z) for z in np.linspace(21, 62, 18)], (1, 0)),
          ('Thread major dia 100 before threading, z 69 to 80.5', [(50.0, z) for z in np.linspace(69, 80.5, 7)], (1, 0)),
          ('Face E, r 51 to 86.5', [(r, 20.0) for r in np.linspace(51, 86.5, 12)], (0, 1)),
          ('Flange OD dia 176, z 12.5 to 18.5', [(88.0, z) for z in np.linspace(12.5, 18.5, 6)], (1, 0)),
          ('Hub end face, r 32 to 48.5', [(r, 82.0) for r in np.linspace(32, 48.5, 8)], (0, 1)),
          ('Bore dia 62 H7, z 23 to 81', [(31.0, z) for z in np.linspace(23, 81, 24)], (-1, 0)),
          ('Bore shoulder at z 22', [(r, 22.0) for r in np.linspace(27.8, 30.7, 4)], (0, 1)),
          ('Bore dia 55, z 1 to 21', [(27.5, z) for z in np.linspace(1, 21, 9)], (-1, 0)),
          ('Thread relief dia 96.5, z 63.5 to 67.5', [(48.25, z) for z in np.linspace(63.5, 67.5, 5)], (1, 0))],
 'op20': [('Face A inside the groove, r 28.5 to 51', [(r, 0.0) for r in np.linspace(28.5, 51, 8)], (0, -1)),
          ('Face A outside the groove, r 56.5 to 86.5', [(r, 0.0) for r in np.linspace(56.5, 86.5, 10)], (0, -1)),
          ('Flange OD dia 176, z 1.5 to 11.5', [(88.0, z) for z in np.linspace(1.5, 11.5, 6)], (1, 0)),
          ('Bore entry chamfer 0.5 x 45 at face A', [(27.75, 0.25)], (-1, -1)),
          ('O-ring groove OD wall dia 112.0', [(56.0, z) for z in np.linspace(0.4, 2.4, 5)], (-1, 0), 0.03),
          ('O-ring groove ID wall dia 102.8 max (width 4.6 +0.1/0)', [(51.4, z) for z in np.linspace(0.4, 2.4, 5)], (1, 0), 0.03),
          ('O-ring groove floor 2.64 +0.08/0 deep', [(r, 2.64) for r in np.linspace(51.8, 55.6, 7)], (0, -1), 0.03)]}

def part_outline(P):
    """Outline data the browser page draws."""
    sec = [(0, P.rT)]
    if P.groove: sec += [(0, P.groove[0]), (P.groove[2], P.groove[0]), (P.groove[2], P.groove[1]), (0, P.groove[1])]
    sec += [(0, P.rF), (P.zE, P.rF), (P.zE, P.rH), (P.rel[0], P.rH), (P.rel[0], P.rel[2]), (P.rel[1], P.rel[2]), (P.rel[1], P.rH),
            (P.L, P.rH), (P.L, P.rB), (P.zB, P.rB), (P.zB, P.rT)]
    side = [(-P.rF, 0), (-P.rF, P.zE), (-P.rH, P.zE), (-P.rH, P.L), (-P.rB, P.L), (-P.rB, P.zB), (-P.rT, P.zB), (-P.rT, 0)]
    yf = P.flats[2]; half = math.sqrt(max(P.rH ** 2 - yf ** 2, 0))
    return dict(name=P.name, circles=[[P.rF, 0], [P.rH, 0], [P.rB, 1], [P.rT, 1]] + ([[P.groove[1], 1], [P.groove[0], 1]] if P.groove else []),
                bolts=[[x, y] for x, y in P.bolts], rb=P.rb, rcb=P.rcb, dowels=[[x, y] for x, y in P.dowels], rd=P.rd,
                flats=[[-half, yf, half, yf], [-half, -yf, half, -yf]], side=side, section=sec, L=P.L, rF=P.rF)

set_part('SPH-410')

# ------------------------------------------------------------------ the checker
class Checker:
    def __init__(self, files, material=None, setup='auto', tooltable=None, part='auto'):
        self.files = files; self.material = material; self.setup = setup; self.part = part
        progs = []; LOAD_ERRORS.clear()
        for f in files:
            progs += load_programs(open(f, encoding='utf-8', errors='replace').read(), os.path.basename(f))
        self.I = Interpreter(progs)
        self.kind = self.I.kind
        self.tt = load_tooltable(tooltable)[self.kind]
        self.F = []; self._tool_cache = {}; self.assumed_tools = set()
        for (src, ln, msg) in LOAD_ERRORS: self.add('ERROR', 'COMMENT', msg, f'{src} line {ln}')

    def add(self, sev, code, msg, where=None): self.F.append(Finding(sev, code, msg, where))

    POST_KINDS = [('SPOT DRILL', 'spot drill'), ('COUNTER BORE', 'counter bore'), ('COUNTERBORE', 'counter bore'), ('REAMER', 'reamer'),
                  ('TAP', 'tap'), ('SLOT MILL', 'slot mill'), ('FACE MILL', 'face mill'), ('BALL', 'ball end mill'), ('BULL', 'bull nose end mill'),
                  ('CHAMFER', 'chamfer mill'), ('END MILL', 'flat end mill'), ('DRILL', 'drill'), ('BORING', 'boring bar')]
    # tool kinds that may describe the same physical tool in a post comment and in the course table
    KIND_GROUPS = [{'drill'}, {'spot drill', 'chamfer mill'}, {'counter bore', 'flat end mill'}, {'reamer'}, {'tap'},
                   {'slot mill'}, {'face mill'}, {'ball end mill'}, {'bull nose end mill', 'flat end mill'}, {'boring bar'}]
    ASSUMED_STICK, ASSUMED_HOLDER = 60, 32
    def kinds_compatible(self, a, b):
        if a == b or 'unknown' in (a, b): return True
        return any(a in g and b in g for g in self.KIND_GROUPS)
    def tool(self, T):
        tc = getattr(self.I, 'tool_comments', {}).get(T)
        if tc:  # the program's own tool comment (Fusion post) describes the tool actually used
            if T in self._tool_cache: return self._tool_cache[T]
            txt = tc['text'].upper().split(' - ')[-1]; kind = 'unknown'
            for key, k in self.POST_KINDS:
                if key in txt: kind = k; break
            sig = re.search(r'TAPER=(\d+)DEG', tc['text'].upper())
            ct = self.tt.get(T) or self.tt.get(str(T))
            if ct and ct.get('D') is not None and abs(ct['D'] - tc['D']) <= 0.05 and self.kinds_compatible(kind, ct.get('kind', '')):
                # same tool as the course table: the post comment names it, the course table gives the geometry the post leaves out
                t = dict(T=T, kind=kind if kind != 'unknown' else ct.get('kind', 'unknown'), D=tc['D'], desc=tc['text'],
                         SIG=float(sig.group(1)) if sig else ct.get('SIG', 118), source='course table')
                for k in ('stick', 'holder', 'LCF', 'OAL', 'arbor', 'NOF'):
                    if k in ct: t[k] = ct[k]
                t.setdefault('LCF', max(3 * tc['D'], 1.0))
            else:
                t = dict(T=T, kind=kind, D=tc['D'], desc=tc['text'], SIG=float(sig.group(1)) if sig else 118, LCF=max(3 * tc['D'], 1.0),
                         stick=self.ASSUMED_STICK, holder=self.ASSUMED_HOLDER, source='assumed')
                self.assumed_tools.add(T)
            self._tool_cache[T] = t
            return t
        return self.tt.get(T) or self.tt.get(str(T))

    # ---------------------------------------------------------- main
    def run(self):
        self.I.run()
        self.F += self.I.findings
        m = self.I.m
        if self.part in (None, '', 'auto'): self.part = self.detect_part()
        set_part(self.part)
        if self.setup == 'auto': self.setup = self.detect_setup()
        self.structure_rules()
        self.tool_rules()
        self.feed_speed_rules()
        if self.kind == 'mill':
            self.apply_cutter_comp()
            self.mill_cycle_rules()
            if self.setup == 'op30': self.mill_intent()
        else:
            self.lathe_rules()
            if self.setup in ('op10', 'op20'): self.lathe_intent()
        if self.assumed_tools:
            ts = sorted(self.assumed_tools); names = ', '.join(f'T{t}' for t in ts)
            self.add('INFO', 'ASSUMED', f'{names}: stick-out assumed {self.ASSUMED_STICK} mm (holder dia {self.ASSUMED_HOLDER}) because the posted file does not carry it '
                     f'and the course tool table has no matching tool; a HOLDER or SHANK finding for {"this tool" if len(ts) == 1 else "these tools"} may be wrong')
        if self.I.unsupported:
            self.add('INFO', 'UNSUPPORTED', 'not simulated by this checker (check them in a simulator): ' + ', '.join(sorted(self.I.unsupported)))
        order = {'ERROR': 0, 'WARN': 1, 'INFO': 2}
        self.F.sort(key=lambda f: (order[f.sev], f.where or ''))
        return self

    def _ids(self):
        nums = [p.number for p in self.I.order]
        txt = ' '.join(c for p in self.I.order for _, _, cs in p.lines for c in cs).upper()
        return nums, txt

    def detect_part(self):
        nums, txt = self._ids()
        if 'SPH-430' in txt or any(n in nums for n in PARTS['SPH-430'].prog): return 'SPH-430'
        return 'SPH-410'

    def detect_setup(self):
        nums, txt = self._ids(); P = PART
        if P.name not in txt and not any(n in nums for n in P.prog): return 'none'
        if self.kind == 'mill': return 'op30'
        if P.prog[1] in nums or 'OP20' in txt: return 'op20'
        return 'op10'

    # ---------------------------------------------------------- structure
    def structure_rules(self):
        I = self.I; m = I.m; first = I.main
        if first.number is None: self.add('WARN', 'O-NUMBER', 'no program number (O####) at the top of the program')
        heads = ' '.join(t for _, t, _ in first.lines[:12])
        need = ['G21', 'G40', 'G80'] + (['G90', 'G17', 'G49'] if self.kind == 'mill' else ['G99'])
        miss = [c for c in need if not re.search(c + r'(?!\d)', heads)]
        if miss: self.add('WARN', 'SAFE-START', 'safe-start line is missing ' + ', '.join(miss) + ' in the first blocks')
        if m.modal['units'] is None: self.add('ERROR', 'UNITS', 'units never set; add G21 (metric) to the safe-start line')
        if not I.ended: self.add('ERROR', 'END', 'program does not end with M30 (or M02)')
        if self.kind == 'mill' and not any(mv['tool'] for mv in m.moves):
            self.add('WARN', 'TOOL', 'no tool was loaded with M06 before motion')
        if self.kind == 'mill':
            wcs_seen = False
            for mv in m.moves:
                pass
            txt = ' '.join(t for p in I.order for _, t, _ in p.lines)
            if not re.search(r'G5[4-9]', txt): self.add('WARN', 'WCS', 'no work offset (G54 to G59) is selected')
        # spans (mill travel)
        if self.kind == 'mill' and m.moves:
            for i, L in enumerate('XYZ'):
                vals = [v for mv in m.moves for v in (mv['a'][L], mv['b'][L]) if abs(v) < 900]
                span = max(vals) - min(vals)
                if span > MACHINES['mill']['travel'][i]:
                    self.add('ERROR', 'TRAVEL', f'{L} moves span {span:.1f} mm, more than the VMC-R1 {L} travel of {MACHINES["mill"]["travel"][i]} mm')

    # ---------------------------------------------------------- tools, spindle, compensation
    def tool_rules(self):
        m = self.I.m; mx = MACHINES[self.kind]['rpm']
        warned = set()
        last_tool = None; z_since = False
        for mv in m.moves:
            T = mv['tool']
            if not mv['rapid']:
                if mv['spindle'] is None and ('spin', T) not in warned:
                    self.add('ERROR', 'SPINDLE', f'T{T}: feed move with the spindle off (no M03/M04 since the tool change)', mv['where']); warned.add(('spin', T))
                if not mv['coolant'] and ('cool', T) not in warned:
                    self.add('INFO', 'COOLANT', f'T{T}: cutting with coolant off (M08)', mv['where']); warned.add(('cool', T))
            n = self.I.rpm_at(mv['b']) if mv['css'] else mv['S']
            if mv['S'] and not mv['css'] and mv['S'] > mx and ('rpm', T) not in warned:
                self.add('ERROR', 'RPM', f'T{T}: S{mv["S"]:g} is above the {MACHINES[self.kind]["name"]} maximum of {mx} rpm', mv['where']); warned.add(('rpm', T))
            if self.kind == 'mill' and T is not None:
                dz = mv['b']['Z'] != mv['a']['Z']
                if dz and mv['lencomp'] is None and ('h', T) not in warned and 'G28' not in mv['info']:
                    self.add('ERROR', 'G43', f'T{T}: Z move without tool length compensation (G43 H{T:02d} missing before the first Z move)', mv['where']); warned.add(('h', T))
                if mv['lencomp'] and mv['H'] is not None and mv['H'] != T and ('hm', T) not in warned:
                    self.add('ERROR', 'G43', f'T{T} is in the spindle but G43 uses H{mv["H"]:02d}; the tool length will be wrong', mv['where']); warned.add(('hm', T))
                if mv['comp'] in ('G41', 'G42') and mv['D'] is not None and mv['D'] != T and ('dm', T) not in warned:
                    self.add('WARN', 'G41', f'T{T} uses cutter compensation D{mv["D"]:02d}; course convention is D = T', mv['where']); warned.add(('dm', T))
        if self.kind == 'lathe':
            css_used = any(e['kind'] == 'spindle' and e.get('css') for e in m.events)
            if css_used and m.css_clamp is None:
                self.add('ERROR', 'G50', 'G96 constant surface speed is used with no G50 S spindle clamp; near the center the spindle would run away')
            if m.css_clamp and m.css_clamp > mx:
                self.add('ERROR', 'G50', f'G50 S{m.css_clamp:g} clamp is above the TC-R1 maximum of {mx} rpm')
        for T in sorted({mv['tool'] for mv in m.moves if mv['tool'] is not None}):
            t = self.tool(T)
            if t is None: self.add('WARN', 'TOOL', f'T{T} is not in the course tool library; feeds and geometry for it are not checked')
            elif t.get('D') is not None and t['D'] < 1.0:
                self.add('WARN', 'TOOL', f'T{T} has diameter {t["D"]} mm. That is a micro tool; check that this is the tool you meant (Fusion sample libraries mix inch micro tools into mm documents)')

    # ---------------------------------------------------------- feeds and speeds
    def feed_speed_rules(self):
        m = self.I.m; mat = self.material
        if mat is None:
            self.add('INFO', 'MATERIAL', 'no material given (--material); feeds and speeds were not compared with the course data'); return
        k = MATERIALS.index(mat)
        seen = {}
        for mv in m.moves:
            if mv['rapid'] or mv['tool'] is None: continue
            T = mv['tool']; t = self.tool(T)
            if t is None: continue
            op = tool_op(self.kind, t, mat)
            if op is None or op not in COURSE: continue
            if mv['info'].startswith(('G71 retract', 'G74 relief', 'G76 out')): continue
            key = (T, mv['S'], mv['F'], mv['css'])
            if key in seen: continue
            seen[key] = mv
            ref = COURSE[op]
            # cutting speed
            if self.kind == 'lathe':
                if mv['css']: vc = mv['S']
                else:
                    D = t.get('D') or max(abs(mv['a']['X']), abs(mv['b']['X']))
                    vc = math.pi * D * (mv['S'] or 0) / 1000
            else:
                vc = math.pi * t['D'] * (mv['S'] or 0) / 1000
            if mv.get('thread') and mv['css']:
                self.add('WARN', mv['info'][:3], f'T{T}: threading under G96; use G97 so the spindle speed does not change between passes', mv['where'])
            if mv['info'].startswith('G74') and mv['css']:
                self.add('WARN', 'G74', f'T{T}: drilling on center under G96 runs the spindle to the clamp; use G97', mv['where'])
            self.band(f'T{T} cutting speed', vc, ref['vc'][k], 'm/min', mv['where'], op)
            # feed
            DREF = {'spot': 10, 'drill': 11, 'drill_small': 7.8, 'cbore': 18, 'ream': 8, 'lathe_drill': 25}
            if op in DREF and t.get('D'):
                ref = dict(ref); ref['f'] = tuple(x * t['D'] / DREF[op] for x in ref['f'])  # drill feed scales with diameter
            if 'f' in ref and not mv.get('thread'):
                if self.kind == 'lathe':
                    if mv['feedmode'] == 'G98': self.add('WARN', 'FEED', f'T{T}: G98 feed per minute on the lathe; course programs use G99 feed per revolution', mv['where']); continue
                    f = mv['F']
                else:
                    n = mv['S'] or 0
                    f = (mv['F'] / n) if (n and mv['feedmode'] == 'G94') else mv['F']
                if f: self.band(f'T{T} feed', f, ref['f'][k], 'mm/rev', mv['where'], op)
            if 'fz' in ref:
                z = t.get('NOF') or 4; n = mv['S'] or 0
                if n and mv['F']:
                    fz = mv['F'] / (n * z); self.band(f'T{T} feed per tooth', fz, ref['fz'][k], 'mm/tooth', mv['where'], op)
        # Fusion sample presets
        for mv in m.moves:
            if not mv['rapid'] and mv['S'] == 5000 and mv['F'] in (1000, 1000.0):
                self.add('INFO', 'PRESET', f'T{mv["tool"]}: S5000 with F1000 looks like a Fusion sample preset; were feeds and speeds set for {MAT_NAMES[mat]}?', mv['where']); break

    def band(self, what, val, ref, unit, where, op):
        r = val / ref if ref else 1
        if r < BAD_BAND[0] or r > BAD_BAND[1]:
            self.add('ERROR', 'FEEDS', f'{what} {val:.3g} {unit} is {r:.2f} times the course value of {ref:.3g} {unit} for {MAT_NAMES[self.material]} ({op})', where)
        elif r < OK_BAND[0] or r > OK_BAND[1]:
            self.add('WARN', 'FEEDS', f'{what} {val:.3g} {unit} is {r:.2f} times the course value of {ref:.3g} {unit} for {MAT_NAMES[self.material]} ({op}); justify it or adjust', where)

    # ---------------------------------------------------------- mill: cutter compensation
    def apply_cutter_comp(self):
        """Replace compensated linear moves with the offset tool-center path (Fanuc type A start-up)."""
        m = self.I.m; mv = m.moves; i = 0
        while i < len(mv):
            if mv[i]['comp'] in ('G41', 'G42') and not mv[i]['rapid']:
                j = i
                while j < len(mv) and mv[j]['comp'] in ('G41', 'G42'): j += 1
                block = mv[i:j]; T = block[0]['tool']; t = self.tool(T) or {}
                R = (t.get('D') or 0) / 2.0; side = 1 if block[0]['comp'] == 'G41' else -1
                if R == 0: self.add('WARN', 'G41', f'T{T}: cutter compensation with unknown radius', block[0]['where'])
                pts = [block[0]['a']] + [b['b'] for b in block]
                if j < len(mv): pts.append(mv[j]['b']); block = block + [mv[j]]
                newp = [dict(p) for p in pts]
                def offset(a, b):
                    dx, dy = b['X'] - a['X'], b['Y'] - a['Y']; L = math.hypot(dx, dy)
                    if L < 1e-9: return (0, 0)
                    return (-dy / L * R * side, dx / L * R * side)
                for k in range(1, len(pts) - 1):
                    o1 = offset(pts[k - 1], pts[k]); o2 = offset(pts[k], pts[k + 1])
                    if k == 1: o1 = o2  # start-up: offset normal to the next segment at the first comp point
                    if k == len(pts) - 2: o2 = o1  # cancel: last comp point offset normal to its own segment
                    # intersection of offset lines (miter); fall back to average for collinear
                    ox, oy = (o1[0] + o2[0]) / 2, (o1[1] + o2[1]) / 2
                    if abs(o1[0] - o2[0]) > 1e-9 or abs(o1[1] - o2[1]) > 1e-9:
                        c = math.hypot(ox, oy)
                        if c > 1e-9: ox, oy = ox * R * R / (c * c) if R else 0, oy * R * R / (c * c) if R else 0
                    newp[k]['X'] = pts[k]['X'] + ox; newp[k]['Y'] = pts[k]['Y'] + oy
                for k, b in enumerate(block):
                    b['a'] = newp[k]; b['b'] = newp[k + 1]; b['center_path'] = True
                i = j + 1
            else: i += 1

    # ---------------------------------------------------------- mill canned cycles
    def surface_top(self, x, y):
        r = math.hypot(x, y); P = PART
        if r < P.rT: return None
        if r <= P.rH: return P.L
        if r <= P.rF: return P.zE
        return None

    def mill_cycle_rules(self):
        for e in self.I.m.events:
            if e['kind'] != 'hole': continue
            T = e['tool']; t = self.tool(T) or {}; D = t.get('D')
            top = self.surface_top(e['X'], e['Y']) if self.setup == 'op30' else None
            if top is not None and e['R'] <= top + 0.5:
                self.add('ERROR', 'R-PLANE', f'T{T} {e["cycle"]} at X{e["X"]:.3f} Y{e["Y"]:.3f}: R{e["R"]:g} is not above the part surface (Z{top:g}); the tool rapids into the part', e['where'])
            if e['init'] is not None and e['init'] < e['R']:
                self.add('ERROR', 'CYCLE', f'T{T}: initial point Z{e["init"]:g} is below the R plane', e['where'])
            if e['cycle'] in ('G73', 'G83') and not e.get('Q'):
                self.add('ERROR', 'CYCLE', f'T{T} {e["cycle"]} needs a peck depth Q', e['where'])
            if e['cycle'] == 'G82' and not e.get('P'):
                self.add('WARN', 'CYCLE', f'T{T} G82 without a dwell P; a flat-bottom counterbore needs a short dwell for a clean floor', e['where'])
            if D and t.get('kind') == 'drill':
                start = top if top is not None else e['R']
                depth = start - e['Z']; ld = depth / D
                if e['cycle'] in ('G81', 'G82') and ld > 3:
                    self.add('WARN', 'PECK', f'T{T} drills {depth:.1f} mm deep with dia {D:g} ({ld:.1f} x D) in one pass with {e["cycle"]}; above 3 x D use G83 (or G73 for chip breaking)', e['where'])
                if e['cycle'] == 'G73' and ld > 5:
                    self.add('WARN', 'PECK', f'T{T} G73 at {ld:.1f} x D: chip breaking does not clear chips from a deep hole; use G83', e['where'])
            if t.get('kind') == 'reamer' and e['cycle'] in ('G81', 'G73', 'G83'):
                self.add('INFO', 'REAM', f'T{T}: reamer with {e["cycle"]} retracts at rapid; G85 (feed out) protects the finished bore', e['where'])
        # tool changes / rapid cleanliness handled in collision checks

    # ---------------------------------------------------------- mill intent (OP30)
    def tool_shape(self, t):
        """Return list of (z_from_tip_lo, z_from_tip_hi, radius) bands for the cutting part, plus holder band."""
        D = t.get('D', 0); R = D / 2
        kind = t.get('kind', '')
        if kind in ('drill', 'spot drill'):
            sig = math.radians(t.get('SIG', 118)); tipL = R / math.tan(sig / 2)
            hs = np.arange(0.0, tipL, 0.5)
            bands = [(h, min(h + 0.5, tipL), h * math.tan(sig / 2)) for h in hs] + [(tipL, t.get('LCF', 3 * D), R)]
        else:
            bands = [(0.0, t.get('LCF', D), R)]
        body = [(t.get('LCF', D), t.get('stick', t.get('LCF', D) + 20), (t.get('arbor', D) / 2.0))]
        holder = (t.get('stick', 60), t.get('stick', 60) + 60, t.get('holder', 32) / 2.0)
        return bands, body, holder

    def mill_intent(self):
        m = self.I.m
        # 1. holes and counterbores against the drawing
        holes = [e for e in m.events if e['kind'] == 'hole']
        res = []
        for f in MILL_FEATURES:
            if f['kind'] == 'flat': continue
            hits = [e for e in holes if math.hypot(e['X'] - f['xy'][0], e['Y'] - f['xy'][1]) < 0.02]
            Ds = [(self.tool(e['tool']) or {}).get('D') for e in hits]
            kinds = [(self.tool(e['tool']) or {}).get('kind') for e in hits]
            ok = False; note = ''
            if f['kind'] == 'hole':
                good = [e for e, D in zip(hits, Ds) if D and abs(D - f['D']) < 0.3 and e['Z'] <= f['bottom'] - 2.0]
                ok = bool(good); note = 'drilled through' if ok else (f'no dia {f["D"]:g} drill reaches Z-2 or below' if hits else 'no hole cycle at this position')
            elif f['kind'] == 'cbore':
                good = [e for e, D, k in zip(hits, Ds, kinds) if D and abs(D - f['D']) < 0.05 and k in ('counter bore', 'flat end mill')]
                if good:
                    dz = good[-1]['Z'] - f['bottom']
                    ok = abs(dz) <= f['tol']; note = f'floor at Z{good[-1]["Z"]:.3f} (depth {f["top"] - good[-1]["Z"]:.3f}, drawing {PART.cbtxt})'
                else: note = f'no dia {f["D"]:g} flat-bottom tool at this position'
            elif f['kind'] == 'dowel':
                pre = [e for e, D, k in zip(hits, Ds, kinds) if k == 'drill' and D and f['D'] - 0.4 <= D <= f['D'] - 0.1 and e['Z'] <= -2]
                ream = [e for e, D, k in zip(hits, Ds, kinds) if k == 'reamer' and D and abs(D - f['D']) < 0.005 and e['Z'] <= -1.0]
                ok = bool(pre and ream); note = ('drilled and reamed' if ok else ('missing the reamer pass for H7' if pre else 'missing the pre-drill'))
                if ream and pre and ream[0]['line'] < pre[0]['line']: ok = False; note = 'reamed before drilling'
            res.append((f['name'], ok, note))
        # extra holes not on the drawing
        for e in holes:
            if not any(math.hypot(e['X'] - x, e['Y'] - y) < 0.02 for (x, y) in BOLTS + DOWELS):
                self.add('ERROR', 'INTENT', f'T{e["tool"]} {e["cycle"]} at X{e["X"]:.3f} Y{e["Y"]:.3f} is not a hole on the {PART.name} drawing', e['where'])
        # 2. flats, gouges, rapids, holder: sample the swept cutter
        gouges = []; rapids = []; holder_hits = []; shank_hits = []
        tmpl = {}
        HA = np.linspace(0, 2 * math.pi, 12, endpoint=False)
        for mv in m.moves:
            T = mv['tool']; t = self.tool(T)
            if t is None or T is None: continue
            if T not in tmpl:
                bands, body, holder = self.tool_shape(t)
                dz, dx, dy = [], [], []
                for (z0, z1, r) in bands:
                    for zz in np.linspace(z0, z1, max(2, int((z1 - z0) / 1.0) + 1)):
                        for rr in ((0.0, r * 0.97) if r > 0.5 else (0.0,)):
                            for ang in (np.linspace(0, 2 * math.pi, 16, endpoint=False) if rr > 0 else (0.0,)):
                                dz.append(zz); dx.append(rr * math.cos(ang)); dy.append(rr * math.sin(ang))
                hz0, hz1, hr = holder
                hx = np.repeat(hr * np.cos(HA), 2); hy = np.repeat(hr * np.sin(HA), 2); hzz = np.tile([hz0, hz0 + 5.0], 12)
                b0, b1, br = body[0]; bz_, bx_, by_ = [], [], []
                if b1 > b0 and br > 0:
                    for zz in np.linspace(b0, b1, max(2, int((b1 - b0) / 1.0) + 1)):
                        for ang in np.linspace(0, 2 * math.pi, 16, endpoint=False):
                            bz_.append(zz); bx_.append(br * 0.97 * math.cos(ang)); by_.append(br * 0.97 * math.sin(ang))
                tmpl[T] = (np.array(dz), np.array(dx), np.array(dy), hx, hy, hzz, np.array(bz_), np.array(bx_), np.array(by_))
            dz, dx, dy, hx, hy, hzz, bz_, bx_, by_ = tmpl[T]
            a, b = mv['a'], mv['b']; L = math.dist((a['X'], a['Y'], a['Z']), (b['X'], b['Y'], b['Z']))
            nstep = max(2, int(L / 1.0) + 1)
            s_ = np.linspace(0, 1, nstep)
            cx = a['X'] + (b['X'] - a['X']) * s_; cy = a['Y'] + (b['Y'] - a['Y']) * s_; cz = a['Z'] + (b['Z'] - a['Z']) * s_
            hit = turned_solid_v(cx[:, None] + hx[None, :], cy[:, None] + hy[None, :], cz[:, None] + hzz[None, :]).any(axis=1)
            if hit.any(): holder_hits.append((mv, float(cz[int(np.argmax(hit))])))
            if len(bz_) and not mv['rapid']:
                BX = cx[:, None] + bx_[None, :]; BY = cy[:, None] + by_[None, :]; BZ = cz[:, None] + bz_[None, :]
                bb = final_solid_v(BX, BY, BZ)
                if bb.any():
                    k = int(np.argmax(bb.ravel())); shank_hits.append((mv, (float(BX.ravel()[k]), float(BY.ravel()[k]), float(BZ.ravel()[k]))))
            if mv['rapid'] and self.in_cut_hole(0, 0, 0, mv): continue
            PX = cx[:, None] + dx[None, :]; PY = cy[:, None] + dy[None, :]; PZ = cz[:, None] + dz[None, :]
            bad = turned_solid_v(PX, PY, PZ) if mv['rapid'] else final_solid_v(PX, PY, PZ)
            if bad.any():
                k = int(np.argmax(bad.ravel())); p = (float(PX.ravel()[k]), float(PY.ravel()[k]), float(PZ.ravel()[k]))
                (rapids if mv['rapid'] else gouges).append((mv, p))
        def report(lst, code, msg, cap=6):
            # list each offending block once, up to `cap` blocks per tool, then say how many more there are
            seen = set(); shown = {}; extra = {}
            for mv, p in lst:
                k = (mv['tool'], mv['line'])
                if k in seen: continue
                seen.add(k); T = mv['tool']
                if shown.get(T, 0) < cap:
                    shown[T] = shown.get(T, 0) + 1; self.add('ERROR', code, msg.format(T=T, x=p[0], y=p[1], z=p[2]), mv['where'])
                else: extra[T] = extra.get(T, 0) + 1
            for T, n in extra.items():
                self.add('ERROR', code, f'T{T}: {n} more block{"s" if n > 1 else ""} with the same {code} finding (not listed)')
        report(gouges, 'GOUGE', 'T{T} cuts into the finished part near X{x:.2f} Y{y:.2f} Z{z:.2f} (material the drawing keeps)')
        report(shank_hits, 'SHANK', 'T{T}: the tool body above the flutes (shank or arbor) runs into the part near X{x:.2f} Y{y:.2f} Z{z:.2f}; the cutting length or the tool cannot reach this feature')
        report(rapids, 'RAPID', 'T{T} rapid move passes through stock near X{x:.2f} Y{y:.2f} Z{z:.2f}')
        seen = set(); shown = {}; extra = {}
        for mv, cz in holder_hits:
            k = (mv['tool'], mv['line'])
            if k in seen: continue
            seen.add(k); T = mv['tool']; t = self.tool(T)
            if shown.get(T, 0) < 6:
                shown[T] = shown.get(T, 0) + 1
                self.add('ERROR', 'HOLDER', f'T{T}: holder hits the part at tool tip Z{cz:.2f} (stick-out {t.get("stick")} mm; the hub top is Z{PART.L:g})', mv['where'])
            else: extra[T] = extra.get(T, 0) + 1
        for T, n in extra.items():
            self.add('ERROR', 'HOLDER', f'T{T}: {n} more block{"s" if n > 1 else ""} with the same HOLDER finding (not listed)')
        # flats coverage: sample the removal region and test against the swept cutter (from feed moves)
        for f in MILL_FEATURES:
            if f['kind'] != 'flat': continue
            P = PART; yf = P.flats[2]; hx = math.sqrt(P.rH ** 2 - yf ** 2) - 1.5
            samples = [(x, f['sgn'] * yy, z) for x in np.linspace(-hx, hx, 9) for yy in (yf + 0.3, yf + 2.0, (yf + P.rH) / 2 + 2.0)
                       for z in (P.flats[0] + 0.5, (P.flats[0] + P.flats[1]) / 2, P.flats[1] - 0.5)]
            samples = [p for p in samples if turned_solid(*p)]
            covered = self.covered(samples)
            ok = covered == len(samples)
            res.append((f['name'], ok, f'{covered} of {len(samples)} sample points removed'))
        self.intent = res
        for name, ok, note in res:
            if not ok: self.add('ERROR', 'INTENT', f'{name}: {note}')

    def in_cut_hole(self, x, y, z, mv):
        return 'G8' in mv['info'] or 'G7' in mv['info']  # cycle-internal rapids stay in the hole being made

    def covered(self, samples):
        m = self.I.m; segs = []
        for mv in m.moves:
            if mv['rapid'] or mv['tool'] is None: continue
            t = self.tool(mv['tool'])
            if not t: continue
            bands, _, _ = self.tool_shape(t)
            R = max(b[2] for b in bands); Lc = max(b[1] for b in bands)
            segs.append((mv['a']['X'], mv['a']['Y'], mv['a']['Z'], mv['b']['X'], mv['b']['Y'], mv['b']['Z'], R, Lc))
        if not segs or not samples: return 0
        S = np.array(segs); ax, ay, az, bx, by, bz, R, Lc = S.T
        zlo = np.minimum(az, bz); zhi = np.maximum(az, bz) + Lc
        dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
        cnt = 0
        for (x, y, z) in samples:
            inz = (zlo - 1e-6 <= z) & (z <= zhi + 1e-6)
            with np.errstate(divide='ignore', invalid='ignore'):
                tp = np.where(L2 < 1e-12, 0.0, np.clip(((x - ax) * dx + (y - ay) * dy) / np.where(L2 < 1e-12, 1.0, L2), 0, 1))
            d = np.hypot(x - (ax + tp * dx), y - (ay + tp * dy))
            if (inz & (d <= R + 1e-6)).any(): cnt += 1
        return cnt

    # ---------------------------------------------------------- lathe rules and intent
    def lathe_rules(self):
        m = self.I.m
        for e in m.events:
            if e['kind'] in ('g70',):
                pts = e['pts']; xs = [p['X'] for p in pts[1:]]
                ID = xs[-1] < xs[0] if len(xs) > 1 else False
                prof = self.I.profiles.get((e['P'], e['Q']), {})
                ID = prof.get('ID', ID)
                if e['comp'] == 'G42' and ID: self.add('ERROR', 'TNR', f'G70 P{e["P"]} Q{e["Q"]}: G42 on an ID (bore) contour; boring toward the chuck uses G41', e['where'])
                if e['comp'] == 'G41' and not ID: self.add('ERROR', 'TNR', f'G70 P{e["P"]} Q{e["Q"]}: G41 on an OD contour; turning toward the chuck uses G42', e['where'])
            if e['kind'] == 'thread':
                P = e['pitch']; kexp = 0.6134 * P; cyc = e.get('cycle', 'G76')
                if cyc == 'G92':
                    # G92 gives only the X of each pass; the last (deepest) X is the minor diameter, and the
                    # major diameter is the turned diameter, taken as minor + 2 x the ISO thread height
                    k = kexp
                    self.add('INFO', 'G92', f'G92 threading: {e["passes"]} passes from X{e["first"]:g} to X{e["minor"]:g} (straight radial infeed, minor dia {e["minor"]:.3f}); the checker takes the major dia as minor + 2 x 0.6134 x pitch', e['where'])
                else:
                    k = e['k']
                    if abs(k - kexp) > 0.01: self.add('WARN', 'G76', f'thread height P{k*1000:.0f} ({k:.3f} mm); ISO external thread height is 0.6134 x pitch = {kexp:.3f} mm', e['where'])
                    if e['angle'] != 60: self.add('WARN', 'G76', f'G76 infeed angle {e["angle"]} deg; ISO metric threads use 60', e['where'])
                major = e['minor'] + 2 * k
                if e['zstart'] < 2 * P: self.add('WARN', cyc, f'thread starts only {e["zstart"]:.1f} mm before the part; allow at least 2 x pitch ({2*P:.1f} mm) to reach full feed', e['where'])
                self.thread = dict(major=major, minor=e['minor'], P=P, zend=e['zend'], passes=e['passes'], cycle=cyc)
            if e['kind'] == 'g71' and e['comp'] is None:
                pass

    def lathe_intent(self):
        """Raster stock simulation in lathe coordinates (r = X/2, Zl), free end toward +Zl in both setups."""
        m = self.I.m; mp = lathe_map(self.setup); res = []; tol = 0.02; h = 0.05; P = PART
        rmax, zlo, zhi = P.grid
        rr = np.arange(0, rmax + h / 2, h); zl = np.arange(zlo, zhi + h / 2, h)
        R, Z = np.meshgrid(rr, zl, indexing='ij')
        if self.setup == 'op10':
            stock = P.blank10(R, Z + P.L)
        else:
            PZ = -Z  # part z
            raw = P.raw20(R, PZ)
            sec = turned_section_ch_v(R, PZ) & (PZ >= P.split20)
            stock = raw | sec
        stock0 = stock.copy()
        nR, nZ = len(rr) - 1, len(zl) - 1
        ir = lambda r: min(max(int(round(r / h)), 0), nR); iz = lambda z: min(max(int(round((z - zlo) / h)), 0), nZ)
        def remove(kind, r, z, t):
            if kind == 'od': stock[ir(r):, iz(z):] = False
            elif kind == 'id': stock[:ir(r) + 1, iz(z):] = False
            elif kind == 'drill': stock[:ir(t['D'] / 2) + 1, iz(z):] = False
            elif kind == 'groove': stock[ir(r):, iz(z - t.get('width', 3.0)):iz(z) + 1] = False
            elif kind == 'facegroove': stock[ir(r - t.get('width', 3.0)):ir(r) + 1, iz(z):] = False
        def kind_of(t):
            k = (t or {}).get('kind', '')
            return {'turning general': 'od', 'turning boring': 'id', 'drill': 'drill', 'turning grooving': 'groove',
                    'turning face grooving': 'facegroove', 'turning threading': 'thread'}.get(k, 'od')
        fg_small = []; fg = dict(rmax=None, rmin=None, zmin=None)
        gouge = []; rapid_hits = []
        for mv in m.moves:
            T = mv['tool']; t = self.tool(T) or {}; kind = kind_of(t)
            a, b = mv['a'], mv['b']; L = math.hypot((a['X'] - b['X']) / 2, a['Z'] - b['Z'])
            n = max(2, int(L / h) + 1)
            for s_ in np.linspace(0, 1, n):
                X = a['X'] + (b['X'] - a['X']) * s_; Zt = a['Z'] + (b['Z'] - a['Z']) * s_
                r = max(X / 2.0, 0.0)
                if mv['rapid']:
                    if 0 <= r < 82 and -80 <= Zt <= 8 and stock[ir(r), iz(Zt)]:
                        rapid_hits.append((mv, mp(X, Zt))); break
                    continue
                if kind == 'thread': continue
                pr, pz = mp(X, Zt)
                # Without G41/G42 the programmed point is the tool's imaginary tip (CAM output). Model the
                # round nose so ramps and corners are judged by the real cutting edge, not the imaginary tip.
                RE = t.get('RE', 0.0) if (mv['comp'] == 'G40' and kind in ('od', 'id') and not mv['info']) else 0.0
                if RE > 0 and r > tol:
                    sg = 1 if kind == 'od' else -1; rc, zc = r + sg * RE, Zt + RE
                    arc = [(rc - sg * RE * math.sin(a_), zc - RE * math.cos(a_)) for a_ in np.linspace(0, math.pi / 2, 5)]
                    for k_, (qr, qz) in enumerate(arc):
                        if k_ in (0, 2, 4):
                            ppr, ppz = mp(2 * qr, qz)
                            if all(turned_section_ch(ppr + dr * tol, ppz + dz * tol) for dr in (-1, 0, 1) for dz in (-1, 0, 1)):
                                gouge.append((mv, (ppr, ppz))); break
                    for (qr, qz) in arc: remove(kind, max(qr, 0.0), qz, t)
                    continue
                if kind in ('od', 'id', 'groove', 'facegroove') and r > tol:
                    pts = [(pr, pz)]
                    if kind == 'facegroove':
                        pts.append((pr - t.get('width', 3.0), pz))
                        w_ = t.get('width', 3.0)
                        fg['rmax'] = pr if fg['rmax'] is None else max(fg['rmax'], pr)
                        fg['rmin'] = pr - w_ if fg['rmin'] is None else min(fg['rmin'], pr - w_)
                        fg['zmin'] = pz if fg['zmin'] is None else max(fg['zmin'], pz)
                        if t.get('dmin') and 2 * (r - t.get('width', 3.0)) < t['dmin'] - 1e-6: fg_small.append((mv, (pr, pz)))
                    for (qr, qz) in pts:
                        if all(turned_section_ch(qr + dr * tol, qz + dz * tol) for dr in (-1, 0, 1) for dz in (-1, 0, 1)):
                            gouge.append((mv, (qr, qz))); break
                remove(kind, r, Zt, t)
        def rep(lst, code, fmt, cap=5):
            seen = set()
            for mv, p in lst:
                k = (mv['tool'], mv['line'])
                if k in seen: continue
                seen.add(k); self.add('ERROR', code, fmt.format(T=mv['tool'], r=p[0], z=p[1], info=mv['info'] or 'move'), mv['where'])
                if len(seen) >= cap: break
        rep(gouge, 'GOUGE', 'T{T} cuts into the finished part at r {r:.2f}, part z {z:.2f} ({info})')
        rep(rapid_hits, 'RAPID', 'T{T} rapid move goes through stock at r {r:.2f}, part z {z:.2f}')
        rep(fg_small, 'TOOL', 'T{T}: the face grooving tool cuts inside its minimum first-cut diameter near r {r:.2f}, part z {z:.2f}; the holder blade will rub the groove wall')
        # material left on each finished surface: stock thickness along the outward normal
        zsign = 1 if self.setup == 'op10' else -1
        def lathe_from_part(pr, pz): return pr, (pz - P.L) if self.setup == 'op10' else -pz
        for surf in LATHE_SURFACES[self.setup]:
            name, pts, (nr, nz) = surf[:3]; allow = surf[3] if len(surf) > 3 else 0.05
            worst = 0.0; nl = math.hypot(nr, nz); nr, nz = nr / nl, nz / nl
            bad = []; raw = []
            for (pr, pz) in pts:
                thick = 0.0; untouched = True
                for d in np.arange(h / 2, 1.0, h / 2):
                    qr, qz = lathe_from_part(pr + nr * d, pz + nz * d)
                    if 0 <= qr < rmax:
                        if stock[ir(qr), iz(qz)]: thick = d
                        if stock[ir(qr), iz(qz)] != stock0[ir(qr), iz(qz)] or not stock0[ir(qr), iz(qz)]: untouched = False
                worst = max(worst, thick)
                if thick > allow:
                    c_ = pz if abs(nr) > abs(nz) else pr
                    bad.append(c_)
                    if untouched: raw.append(c_)
            ok = worst <= allow
            if ok: note = 'finished to size'
            else:
                ax = 'z' if abs(nr) > abs(nz) else 'r'; amt = '1 mm or more' if worst >= 0.97 else f'{worst:.2f} mm'
                if len(raw) == len(pts): note = 'not machined by this program (still blank stock)'
                elif len(bad) == len(pts): note = f'up to {amt} of material left'
                else: note = f'material left from {ax} {min(bad):g} to {max(bad):g} (up to {amt})'
                if raw and len(raw) < len(pts): note += f'; still blank stock from {ax} {min(raw):g} to {max(raw):g}'
            res.append((name, ok, note))
        if self.setup == 'op20' and P.groove:
            if fg['rmax'] is None:
                res.append(('O-ring face groove: OD 112.0, width 4.6 +0.1/0, depth 2.64 +0.08/0', False, 'no face grooving tool cut the groove'))
            else:
                od, wd, dp = 2 * fg['rmax'], fg['rmax'] - fg['rmin'], fg['zmin']
                ok = abs(od - 112.0) <= 0.15 and 4.6 - 1e-6 <= wd <= 4.7 + 1e-6 and 2.64 - 1e-6 <= dp <= 2.72 + 1e-6
                res.append(('O-ring face groove: OD 112.0, width 4.6 +0.1/0, depth 2.64 +0.08/0', ok, f'OD {od:.3f}, width {wd:.3f}, depth {dp:.3f} (tool path, face grooving tool)'))
        if self.setup == 'op10':
            th = getattr(self, 'thread', None); spec = P.thread
            if th:
                good = abs(th['major'] - spec['major']) < 0.01 and abs(th['P'] - spec['P']) < 1e-6 and spec['zend'][0] < th['zend'] < spec['zend'][1]
                res.append((f'Thread {spec["name"]}: major {spec["major"]:g}, pitch {spec["P"]:g}, runs out in the relief', good, f'major {th["major"]:.3f}, minor {th["minor"]:.3f}, pitch {th["P"]:g}, ends at Z{th["zend"]:g}, {th["passes"]} passes ({th.get("cycle", "G76")})'))
            else: res.append((f'Thread {spec["name"]}', False, 'no thread cycle (G76 or G92) found'))
        self.intent = res
        for name, ok, note in res:
            if not ok: self.add('ERROR', 'INTENT', f'{name}: {note}')
        self.stock_final = (rr, zl, stock)

    # ---------------------------------------------------------- outputs
    def summary(self):
        c = {s: sum(f.sev == s for f in self.F) for s in ('ERROR', 'WARN', 'INFO')}
        return c

    def tool_table(self):
        m = self.I.m; rows = {}
        for mv in m.moves:
            if mv['tool'] is None or mv['rapid']: continue
            T = mv['tool']; t = self.tool(T) or {}
            r = rows.setdefault(T, dict(T=T, desc=t.get('desc', '?'), S=set(), F=set(), css=mv['css']))
            r['S'].add(mv['S']); r['F'].add(mv['F'])
        return [rows[k] for k in sorted(rows)]

    def text(self):
        L = []
        c = self.summary()
        L.append(f'MFET 410 program check: {", ".join(os.path.basename(f) for f in self.files)}')
        L.append(f'Machine: {MACHINES[self.kind]["name"]} ({self.kind}); material: {MAT_NAMES.get(self.material, "not given")}; part: {PART.name}; setup: {self.setup}')
        L.append(f'Result: {c["ERROR"]} errors, {c["WARN"]} warnings, {c["INFO"]} notes')
        if hasattr(self, 'intent'):
            L.append(f'\n{PART.name} features (verification against intent):')
            for name, ok, note in self.intent: L.append(f'  [{"OK " if ok else "NO "}] {name}: {note}')
        L.append('\nFindings:')
        for f in self.F: L.append(f'  {f.sev:5s} {f.code:11s} {f.where or "":22s} {f.msg}')
        if not self.F: L.append('  none')
        L.append('\nTools used:')
        for r in self.tool_table():
            L.append(f'  T{r["T"]}: {r["desc"]}; S {sorted(x for x in r["S"] if x)}{" (G96 m/min)" if r["css"] else " rpm"}; F {sorted(x for x in r["F"] if x)}')
        L.append(f'\nThis report checks the program against course rules and the {PART.name} drawing. It does not replace a simulator, and a clean report does not prove a program is safe to run on a machine.')
        return '\n'.join(L)

    def plot(self, path):
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        m = self.I.m
        colors = plt.cm.tab10.colors
        if self.kind == 'mill':
            fig, axs = plt.subplots(1, 2, figsize=(14, 6.5))
            ax = axs[0]
            th = np.linspace(0, 2 * math.pi, 200)
            O = part_outline(PART)
            for r, st in O['circles']: ax.plot(r * np.cos(th), r * np.sin(th), color='0.6', ls='--' if st else '-', lw=1)
            for (x, y) in O['bolts']: ax.add_patch(plt.Circle((x, y), O['rb'], fill=False, color='0.5')); ax.add_patch(plt.Circle((x, y), O['rcb'], fill=False, color='0.75'))
            for (x, y) in O['dowels']: ax.add_patch(plt.Circle((x, y), O['rd'], fill=False, color='0.5'))
            for (x0, y0, x1, y1) in O['flats']: ax.plot([x0, x1], [y0, y1], color='0.4')
            for mv in m.moves:
                T = mv['tool'] or 0; a, b = mv['a'], mv['b']
                ax.plot([a['X'], b['X']], [a['Y'], b['Y']], color=colors[T % 10], lw=0.6 if mv['rapid'] else 1.6, ls=':' if mv['rapid'] else '-')
            for e in m.events:
                if e['kind'] == 'hole': ax.plot(e['X'], e['Y'], 'o', ms=3, color=colors[(e['tool'] or 0) % 10])
            ax.set_aspect('equal'); ax.set_title('Top view (G54, X right, Y up): feed solid, rapid dotted'); ax.set_xlim(-110, 110); ax.set_ylim(-110, 110)
            ax = axs[1]
            prof = O['side'] + [O['side'][0]]
            ax.plot(*zip(*prof), color='0.5'); ax.plot(*zip(*[(-x, y) for x, y in prof]), color='0.5')
            for mv in m.moves:
                T = mv['tool'] or 0; a, b = mv['a'], mv['b']
                ax.plot([a['X'], b['X']], [a['Z'], b['Z']], color=colors[T % 10], lw=0.6 if mv['rapid'] else 1.6, ls=':' if mv['rapid'] else '-')
            ax.set_aspect('equal'); ax.set_title('Side view (X-Z), part section in grey'); ax.set_ylim(-10, 100)
            handles = [plt.Line2D([], [], color=colors[T % 10], label=f'T{T}') for T in sorted({mv['tool'] for mv in m.moves if mv['tool']})]
            ax.legend(handles=handles, loc='upper right', fontsize=8)
        else:
            mp = lathe_map(self.setup) or (lambda X, Z: (abs(X) / 2, Z))
            fig, ax = plt.subplots(figsize=(14, 6.5))
            if hasattr(self, 'stock_final'):
                rr, zl, st = self.stock_final
                pzz = (zl + PART.L) if self.setup == 'op10' else -zl
                ax.contourf(pzz, rr, st.astype(float), levels=[0.5, 1.5], colors=['#e8a58c'], alpha=0.8)
            sec = part_outline(PART)['section']; sec = sec + [sec[0]]
            ax.fill([s[0] for s in sec], [s[1] for s in sec], color='0.85', zorder=0); ax.plot([s[0] for s in sec], [s[1] for s in sec], color='0.4', lw=1)
            for mv in m.moves:
                T = mv['tool'] or 0; (r0, z0), (r1, z1) = mp(mv['a']['X'], mv['a']['Z']), mp(mv['b']['X'], mv['b']['Z'])
                ax.plot([z0, z1], [r0, r1], color=colors[T % 10], lw=0.5 if mv['rapid'] else 1.3, ls=':' if mv['rapid'] else '-')
            handles = [plt.Line2D([], [], color=colors[T % 10], label=f'T{T:02d}') for T in sorted({mv['tool'] for mv in m.moves if mv['tool']})]
            handles.append(matplotlib.patches.Patch(color='#e8a58c', label='stock left after this program'))
            ax.legend(handles=handles, loc='upper right', fontsize=8)
            ax.set_xlabel('part z (mm), face A at 0'); ax.set_ylabel('radius (mm)'); ax.set_aspect('equal')
            ax.set_xlim(-10, PART.L + 12); ax.set_ylim(0, PART.rF + 10)
            ax.set_title(f'Lathe {self.setup.upper()}: part section (grey), tool paths (rapid dotted)')
        fig.suptitle(f'{", ".join(os.path.basename(f) for f in self.files)}  |  {MAT_NAMES.get(self.material, "")}', fontsize=10)
        fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)

    def html(self, path):
        import html as H
        c = self.summary(); col = {'ERROR': '#b3261e', 'WARN': '#8a5a00', 'INFO': '#1F3A5F'}
        rows = ''.join(f'<tr><td style="color:{col[f.sev]};font-weight:700">{f.sev}</td><td>{f.code}</td><td>{H.escape(f.where or "")}</td><td>{H.escape(f.msg)}</td></tr>' for f in self.F)
        intent = ''
        if hasattr(self, 'intent'):
            intent = f'<h2>{PART.name} features</h2><table><tr><th></th><th>Feature</th><th>Result</th></tr>' + ''.join(
                f'<tr><td>{"&#10004;" if ok else "&#10008;"}</td><td>{H.escape(n)}</td><td>{H.escape(note)}</td></tr>' for n, ok, note in self.intent) + '</table>'
        doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>MFET 410 program check</title>
<style>body{{font-family:Arial,Helvetica,sans-serif;max-width:1100px;margin:24px auto;color:#222;padding:0 16px}}h1{{color:#1F3A5F}}table{{border-collapse:collapse;width:100%;margin:12px 0}}td,th{{border:1px solid #ccd;padding:5px 8px;text-align:left;vertical-align:top;font-size:14px}}th{{background:#E7EDF4}}.sum{{font-size:18px}}</style></head><body>
<h1>MFET 410 program check</h1><p>{H.escape(", ".join(os.path.basename(f) for f in self.files))}<br>Machine {MACHINES[self.kind]["name"]}; material {H.escape(MAT_NAMES.get(self.material, "not given"))}; part {PART.name}; setup {self.setup}</p>
<p class="sum"><b style="color:#b3261e">{c["ERROR"]} errors</b>, <b style="color:#8a5a00">{c["WARN"]} warnings</b>, {c["INFO"]} notes</p>{intent}
<h2>Findings</h2><table><tr><th>Severity</th><th>Rule</th><th>Where</th><th>Message</th></tr>{rows or "<tr><td colspan=4>none</td></tr>"}</table>
<p style="color:#5a6b80">This report checks the program against course rules and the {PART.name} drawing. It does not replace a simulator, and a clean report does not prove a program is safe to run on a machine.</p></body></html>'''
        open(path, 'w', encoding='utf-8').write(doc)

def main(argv=None):
    ap = argparse.ArgumentParser(description='MFET 410 G-code checker')
    ap.add_argument('files', nargs='+'); ap.add_argument('--material', choices=MATERIALS)
    ap.add_argument('--setup', default='auto', choices=['auto', 'op10', 'op20', 'op30', 'none'])
    ap.add_argument('--part', default='auto', choices=['auto', 'SPH-410', 'SPH-430'])
    ap.add_argument('--tools'); ap.add_argument('--html'); ap.add_argument('--plot'); ap.add_argument('--json')
    a = ap.parse_args(argv)
    ck = Checker(a.files, a.material, a.setup, a.tools, a.part).run()
    print(ck.text())
    if a.html: ck.html(a.html)
    if a.plot: ck.plot(a.plot)
    if a.json:
        def clean(o):
            if isinstance(o, float): return o if math.isfinite(o) else None
            if isinstance(o, (list, tuple)): return [clean(x) for x in o]
            if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
            if isinstance(o, (np.bool_,)): return bool(o)
            if isinstance(o, (np.floating,)): return clean(float(o))
            return o
        json.dump(clean(dict(summary=ck.summary(), findings=[vars(f) for f in ck.F], intent=getattr(ck, 'intent', None))), open(a.json, 'w'), indent=1)
    return 1 if ck.summary()['ERROR'] else 0

if __name__ == '__main__':
    sys.exit(main())
