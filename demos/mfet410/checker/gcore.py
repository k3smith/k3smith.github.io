"""MFET 410 G-code interpreter (Fanuc dialect subset) used by the program checker.

Reads one or more program files, executes them block by block (including canned cycles,
lathe roughing and threading cycles, subprograms, and Fanuc Macro B), and records every
tool motion and every machining event so that rules and geometry checks can run on the result.
Course tool: not a controller emulator. Unsupported words are reported, never ignored silently.
"""
import math, re

# ---------------------------------------------------------------- parsing
COMMENT = re.compile(r'\([^)]*\)')
LOAD_ERRORS = []

class CommentError(Exception): pass

def strip_comments(line):
    for c in COMMENT.findall(line):
        if '(' in c[1:]: raise CommentError('comment contains "(" inside a comment; Fanuc ends a comment at the first ")" so the rest is read as code')
    comments = [c[1:-1].strip() for c in COMMENT.findall(line)]
    line = COMMENT.sub(' ', line)
    if ')' in line or '(' in line: raise CommentError('unbalanced parentheses in a comment')
    if ';' in line:
        line, c = line.split(';', 1); comments.append(c.strip())
    return line.strip(), comments

class Program:
    def __init__(self, number, lines, source):
        self.number = number; self.lines = lines; self.source = source  # lines: (lineno, text, comments)
        self.labels = {}
        for i, (_, t, _) in enumerate(lines):
            m = re.match(r'N(\d+)', t.replace(' ', ''), re.I)
            if m: self.labels.setdefault(int(m.group(1)), i)

def load_programs(text, source='file'):
    """Split a file into programs (O numbers). Returns list of Program."""
    progs = []; cur = None; buf = []
    for ln, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s: continue
        if s.startswith('%'): continue
        try:
            code, comments = strip_comments(s)
        except CommentError as e:
            LOAD_ERRORS.append((source, ln, str(e))); code, comments = '', [s]
        m = re.match(r'^[O:](\d+)', code.replace(' ', ''), re.I)
        if m:
            if cur is not None or buf: progs.append(Program(cur, buf, source))
            cur = int(m.group(1)); buf = []
            rest = re.sub(r'^\s*[O:]\s*\d+', '', code, flags=re.I).strip()
            buf.append((ln, '', comments))
            if rest: buf.append((ln, rest, []))
            continue
        if code.startswith('/'): code = code[1:]  # block delete treated as executed
        buf.append((ln, code.upper(), comments))
    if cur is not None or buf: progs.append(Program(cur, buf, source))
    return progs

# ---------------------------------------------------------------- macro expressions
class MacroError(Exception): pass

class Vars:
    def __init__(self):
        self.common = {}; self.frames = [{}]
    def get(self, n):
        n = int(n)
        if n == 0: return None
        if 1 <= n <= 33: return self.frames[-1].get(n)
        return self.common.get(n)
    def set(self, n, v):
        n = int(n)
        if 1 <= n <= 33: self.frames[-1][n] = v
        else: self.common[n] = v

FUNCS = {'SIN': lambda a: math.sin(math.radians(a)), 'COS': lambda a: math.cos(math.radians(a)),
         'TAN': lambda a: math.tan(math.radians(a)), 'ATAN': lambda a: math.degrees(math.atan(a)),
         'ASIN': lambda a: math.degrees(math.asin(a)), 'ACOS': lambda a: math.degrees(math.acos(a)),
         'SQRT': math.sqrt, 'ABS': abs, 'ROUND': lambda a: float(round(a)), 'FIX': lambda a: float(math.floor(a)),
         'FUP': lambda a: float(math.ceil(a)), 'LN': math.log, 'EXP': math.exp}

def tokenize_expr(s):
    toks = []; i = 0
    while i < len(s):
        c = s[i]
        if c in ' \t': i += 1; continue
        if c in '[]+-*/': toks.append(c); i += 1; continue
        if c == '#':
            toks.append('#'); i += 1; continue
        m = re.match(r'\d*\.?\d+(?:\.\d*)?|\d+\.', s[i:])
        if m and m.group(0): toks.append(float(m.group(0))); i += len(m.group(0)); continue
        m = re.match(r'[A-Z]+', s[i:])
        if m: toks.append(m.group(0)); i += len(m.group(0)); continue
        raise MacroError(f'cannot read "{s[i:]}" in expression')
    return toks

class ExprParser:
    """Recursive descent: or > and > comparison > additive > multiplicative > unary > atom."""
    def __init__(self, toks, vars_):
        self.t = toks; self.i = 0; self.v = vars_
    def peek(self): return self.t[self.i] if self.i < len(self.t) else None
    def take(self, x=None):
        tk = self.peek()
        if x is not None and tk != x: raise MacroError(f'expected {x}, found {tk}')
        self.i += 1; return tk
    def parse(self):
        v = self.or_(); return v
    def or_(self):
        v = self.and_()
        while self.peek() in ('OR', 'XOR'):
            op = self.take(); w = self.and_()
            v = float(bool(v) or bool(w)) if op == 'OR' else float(bool(v) != bool(w))
        return v
    def and_(self):
        v = self.cmp()
        while self.peek() == 'AND':
            self.take(); w = self.cmp(); v = float(bool(v) and bool(w))
        return v
    def cmp(self):
        v = self.add()
        if self.peek() in ('EQ', 'NE', 'GT', 'GE', 'LT', 'LE'):
            op = self.take(); w = self.add()
            a = 0.0 if v is None else v; b = 0.0 if w is None else w
            if op == 'EQ': return float((v is None and w is None) or (v is not None and w is not None and abs(a - b) < 1e-9))
            if op == 'NE': return float(not ((v is None and w is None) or (v is not None and w is not None and abs(a - b) < 1e-9)))
            return float({'GT': a > b, 'GE': a >= b, 'LT': a < b, 'LE': a <= b}[op])
        return v
    def add(self):
        v = self.mul()
        while self.peek() in ('+', '-'):
            op = self.take(); w = self.mul()
            v = (v or 0.0) + (w or 0.0) if op == '+' else (v or 0.0) - (w or 0.0)
        return v
    def mul(self):
        v = self.unary()
        while self.peek() in ('*', '/', 'MOD'):
            op = self.take(); w = self.unary()
            if op == '*': v = (v or 0.0) * (w or 0.0)
            elif op == '/':
                if not w: raise MacroError('division by zero')
                v = (v or 0.0) / w
            else: v = math.fmod(v or 0.0, w)
        return v
    def unary(self):
        if self.peek() == '-': self.take(); x = self.unary(); return -(x or 0.0)
        if self.peek() == '+': self.take(); return self.unary()
        return self.atom()
    def atom(self):
        tk = self.peek()
        if tk == '[': self.take(); v = self.or_(); self.take(']'); return v
        if tk == '#':
            self.take(); n = self.atom()
            if n is None: raise MacroError('variable number is empty')
            return self.v.get(n)
        if isinstance(tk, float): self.take(); return tk
        if isinstance(tk, str) and tk in FUNCS:
            self.take(); self.take('['); a = self.or_(); self.take(']')
            return FUNCS[tk](a or 0.0)
        raise MacroError(f'unexpected "{tk}"')

def eval_expr(s, vars_):
    p = ExprParser(tokenize_expr(s), vars_); v = p.parse()
    if p.i != len(p.t): raise MacroError(f'extra text in expression "{s}"')
    return v

# ---------------------------------------------------------------- words
WORD = re.compile(r'([A-Z])\s*(\[[^\]]*(?:\[[^\]]*\][^\]]*)*\]|#\s*\d+|#\[.*?\]|[-+]?\d*\.?\d*)')

def split_words(code, vars_):
    """Return list of (letter, value, had_decimal). Values may come from #vars or [expr]."""
    words = []; s = code.replace(' ', '')
    i = 0
    while i < len(s):
        c = s[i]
        if not c.isalpha(): raise MacroError(f'unexpected "{s[i:]}"')
        j = i + 1
        if j < len(s) and s[j] == '[':
            depth = 0; k = j
            while k < len(s):
                if s[k] == '[': depth += 1
                elif s[k] == ']':
                    depth -= 1
                    if depth == 0: break
                k += 1
            expr = s[j:k + 1]; v = eval_expr(expr, vars_); words.append((c, v, True)); i = k + 1; continue
        if j < len(s) and s[j] == '#':
            m = re.match(r'#(\d+)', s[j:])
            if not m: raise MacroError('bad variable')
            v = vars_.get(int(m.group(1))); words.append((c, v, True)); i = j + len(m.group(0)); continue
        m = re.match(r'[-+]?\d*\.?\d*', s[j:])
        txt = m.group(0)
        if txt in ('', '+', '-'): raise MacroError(f'address {c} has no value')
        words.append((c, float(txt), '.' in txt)); i = j + len(txt)
    return words

# ---------------------------------------------------------------- machine state and events
class Event(dict):
    pass

class Machine:
    def __init__(self, kind):
        self.kind = kind  # 'mill' or 'lathe'
        self.pos = {'X': 0.0, 'Y': 0.0, 'Z': 999.0} if kind == 'mill' else {'X': 400.0, 'Z': 300.0}
        self.rot = {}
        self.modal = dict(motion='G00', plane='G17' if kind == 'mill' else 'G18', dist='G90',
                          feedmode=('G94' if kind == 'mill' else 'G99'), units=None, comp='G40',
                          lencomp=None, wcs=None, cycle=None, retract='G98', css=False)
        self.F = None; self.S = 0; self.css_clamp = None; self.spindle = None; self.coolant = False
        self.tool = None; self.pending_tool = None; self.H = None; self.D = None
        self.cyc = {}
        self.moves = []; self.events = []

class Finding:
    def __init__(self, sev, code, msg, where=None):
        self.sev = sev; self.code = code; self.msg = msg; self.where = where
    def __repr__(self): return f'{self.sev} {self.code} {self.where}: {self.msg}'

class Interpreter:
    MAX_STEPS = 200000
    def __init__(self, programs, kind=None):
        self.progs = {}
        self.order = []
        for p in programs:
            if p.number in self.progs and p.number is not None:
                raise MacroError(f'program O{p.number} defined twice')
            self.progs[p.number] = p; self.order.append(p)
        self.main = self.order[0]
        self.kind = kind or self.detect_kind()
        self.m = Machine(self.kind)
        self.vars = Vars()
        self.findings = []
        self.unsupported = set()
        self.profiles = {}

    def detect_kind(self):
        txt = ' '.join(t for p in self.order for _, t, _ in p.lines)
        lathe = sum(bool(re.search(p, txt)) for p in [r'G18', r'G7[016]\b', r'\bU-?\d', r'\bW-?\d', r'T\d{4}', r'G50\s*S', r'G96'])
        mill = sum(bool(re.search(p, txt)) for p in [r'G17', r'M0?6\b', r'G43', r'G8[1-9]', r'G7[3]\b', r'\bY-?\d'])
        return 'lathe' if lathe > mill else 'mill'

    def add(self, sev, code, msg, where=None):
        self.findings.append(Finding(sev, code, msg, where))

    # ---------------------------------------------------------- run
    def run(self):
        stack = []  # (program, index, kind)
        prog = self.main; i = 0; steps = 0
        loops = {}  # (prog,num) -> while index
        self.ended = False
        while True:
            steps += 1
            if steps > self.MAX_STEPS: self.add('ERROR', 'RUN', 'program did not finish (endless loop?)'); break
            if i >= len(prog.lines):
                if stack: prog, i, _ = stack.pop(); self.vars.frames.pop() if _ == 'G65' else None; continue
                break
            ln, code, comments = prog.lines[i]
            self.where = f'O{prog.number} line {ln}' if prog.number is not None else f'line {ln}'
            self.lineno = ln; self.comments = comments
            self.handle_comments(comments)
            i += 1
            if not code: continue
            body = re.sub(r'^N\d+\s*', '', code)
            try:
                # ---- macro statements
                m = re.match(r'^#\s*(\d+)\s*=\s*(.+)$', body)
                if m:
                    n = int(m.group(1)); v = eval_expr(m.group(2), self.vars)
                    if n == 3000:
                        self.add('ERROR', 'ALARM', f'program raised alarm #3000 = {v}', self.where); break
                    self.vars.set(n, v); continue
                m = re.match(r'^IF\s*(\[.*\])\s*GOTO\s*(\d+)$', body)
                if m:
                    if eval_expr(m.group(1), self.vars): i = self.goto(prog, int(m.group(2)))
                    continue
                m = re.match(r'^IF\s*(\[.*\])\s*THEN\s*#\s*(\d+)\s*=\s*(.+)$', body)
                if m:
                    if eval_expr(m.group(1), self.vars): self.vars.set(int(m.group(2)), eval_expr(m.group(3), self.vars))
                    continue
                m = re.match(r'^GOTO\s*(\d+)$', body)
                if m: i = self.goto(prog, int(m.group(1))); continue
                m = re.match(r'^WHILE\s*(\[.*\])\s*DO\s*(\d)$', body)
                if m:
                    if eval_expr(m.group(1), self.vars): loops[(id(prog), m.group(2))] = i - 1
                    else: i = self.find_end(prog, i, m.group(2))
                    continue
                m = re.match(r'^END\s*(\d)$', body)
                if m:
                    key = (id(prog), m.group(1))
                    if key not in loops: raise MacroError(f'END{m.group(1)} without WHILE')
                    i = loops.pop(key); continue
                words = split_words(body, self.vars)
            except MacroError as e:
                self.add('ERROR', 'MACRO', str(e), self.where); break
            ctl = self.block(words, prog)
            if ctl is None: continue
            if ctl[0] == 'END': self.ended = True; break
            if ctl[0] == 'JUMP':
                i = prog.labels[ctl[1]] + 1; continue
            if ctl[0] == 'CALL':
                num, local, kind = ctl[1], ctl[2], ctl[3]
                if num not in self.progs:
                    self.add('ERROR', 'CALL', f'O{num} is called but not loaded (load the subprogram file too)', self.where); break
                stack.append((prog, i, kind))
                if kind == 'G65': self.vars.frames.append(local)
                prog = self.progs[num]; i = 0; continue
            if ctl[0] == 'RETURN':
                if not stack: self.add('WARN', 'M99', 'M99 in a main program', self.where); break
                prog, i, k = stack.pop()
                if k == 'G65': self.vars.frames.pop()
                continue
        return self

    def goto(self, prog, n):
        if n not in prog.labels: raise MacroError(f'GOTO {n}: no block N{n}')
        return prog.labels[n]
    def find_end(self, prog, i, tag):
        depth = 0
        for j in range(i, len(prog.lines)):
            b = re.sub(r'^N\d+\s*', '', prog.lines[j][1])
            if re.match(rf'^WHILE.*DO\s*{tag}$', b): depth += 1
            if re.match(rf'^END\s*{tag}$', b):
                if depth == 0: return j + 1
                depth -= 1
        raise MacroError(f'WHILE DO{tag} without END{tag}')

    def handle_comments(self, comments):
        for c in comments:
            m = re.match(r'T(\d+)\s+D=([\d.]+)', c)
            if m:  # Fusion post tool comment
                self.tool_comments = getattr(self, 'tool_comments', {})
                self.tool_comments[int(m.group(1))] = dict(D=float(m.group(2)), text=c)

    # ---------------------------------------------------------- one block
    def block(self, words, prog):
        m = self.m
        g = [v for (L, v, _) in words if L == 'G']
        mc = [int(v) for (L, v, _) in words if L == 'M']
        w = {}
        for (L, v, dec) in words:
            if L in ('G', 'M', 'N'): continue
            if L in w and L not in ('P',): self.add('WARN', 'WORD', f'address {L} given twice in one block', self.where)
            w[L] = (v, dec)
        # Fanuc reads an axis word without a decimal point in least input increments (0.001 mm)
        for L in 'XYZUWIJKR':
            if L in w and not w[L][1] and w[L][0] is not None and not (65.0 in g):
                if m.kind == 'lathe' and (71.0 in g or 74.0 in g or 76.0 in g): continue
                w[L] = (w[L][0] / 1000.0, False, w[L][0])
        val = lambda L: None if L not in w else w[L][0]
        # missing decimal point on axis words (Fanuc reads X10 as 0.010 mm on many controls)
        for L in 'XYZUWIJKR':
            if L in w and len(w[L]) == 3 and abs(w[L][2]) >= 1:
                self.add('WARN', 'DECIMAL', f'{L}{int(w[L][2])} has no decimal point; a Fanuc control reads it as {w[L][0]:g} mm (least input increment), not {w[L][2]:g} mm', self.where)
        # G65 macro call
        if 65.0 in g:
            num = int(val('P')); local = {}
            amap = {'A': 1, 'B': 2, 'C': 3, 'D': 7, 'E': 8, 'F': 9, 'H': 11, 'I': 4, 'J': 5, 'K': 6, 'M': 13, 'Q': 17,
                    'R': 18, 'S': 19, 'T': 20, 'U': 21, 'V': 22, 'W': 23, 'X': 24, 'Y': 25, 'Z': 26}
            for (L, v, _) in words:
                if L in amap: local[amap[L]] = v
            self.calls = getattr(self, 'calls', []); self.calls.append((num, self.where))
            return ('CALL', num, local, 'G65')
        # modal G codes
        for gv in g:
            gi = round(gv, 1)
            if gi in (0, 1, 2, 3): m.modal['motion'] = f'G0{int(gi)}'; m.modal['cycle'] = None if m.kind == 'mill' else m.modal['cycle']
            elif gi in (17, 18, 19): m.modal['plane'] = f'G{int(gi)}'
            elif gi in (20, 21):
                m.modal['units'] = f'G{int(gi)}'
                if gi == 20: self.add('ERROR', 'UNITS', 'G20 (inch) selected; course programs are metric (G21)', self.where)
            elif gi in (40, 41, 42):
                m.modal['comp'] = f'G{int(gi)}'
                if gi != 40 and m.kind == 'mill':
                    D = val('D')
                    if D is not None: m.D = int(D)
            elif gi in (43, 44): m.modal['lencomp'] = f'G{int(gi)}'; m.H = int(val('H')) if val('H') is not None else m.H
            elif gi == 49: m.modal['lencomp'] = None
            elif 54 <= gi <= 59: m.modal['wcs'] = f'G{int(gi)}'
            elif gi == 80: m.modal['cycle'] = None
            elif gi in (90, 91): m.modal['dist'] = f'G{int(gi)}'
            elif gi in (94, 95) and m.kind == 'mill': m.modal['feedmode'] = f'G{int(gi)}'
            elif gi in (98, 99):
                if m.kind == 'mill': m.modal['retract'] = f'G{int(gi)}'
                else: m.modal['feedmode'] = f'G{int(gi)}'
            elif gi == 96 and m.kind == 'lathe': m.modal['css'] = True
            elif gi == 97: m.modal['css'] = False
            elif gi == 50 and m.kind == 'lathe' and val('S') is not None: m.css_clamp = val('S')
            elif gi in (28, 4, 10, 53, 68, 69, 15, 16, 61, 64, 65, 70, 71, 72, 74, 75, 76, 73, 81, 82, 83, 84, 85, 86, 87, 88, 89, 50, 52, 92):
                pass
            else: self.unsupported.add(f'G{gv:g}')
        # spindle / feed / tool words
        if 'S' in w and not (50.0 in g):
            m.S = val('S')
        if 'F' in w and not (76.0 in g and m.kind == 'lathe'):
            m.F = val('F')
        if 'T' in w:
            T = int(val('T'))
            if m.kind == 'lathe':
                tt, oo = T // 100, T % 100
                if T < 100: tt, oo = T, T
                if oo and oo != tt: self.add('WARN', 'TOOL', f'T{T:04d}: wear/geometry offset {oo:02d} does not match tool {tt:02d}', self.where)
                m.tool = tt; self.event('tool', T=tt)
            else:
                m.pending_tool = T
        for mm in mc:
            if mm in (3, 4):
                m.spindle = 'CW' if mm == 3 else 'CCW'; self.event('spindle', S=m.S, css=m.modal['css'])
            elif mm == 5: m.spindle = None
            elif mm == 6:
                if m.pending_tool is None: self.add('ERROR', 'TOOL', 'M06 with no T word', self.where)
                else:
                    if m.modal['cycle']: self.add('WARN', 'G80', 'canned cycle still active at a tool change (add G80)', self.where)
                    m.tool = m.pending_tool; m.H = None; m.modal['lencomp'] = None; m.spindle = None
                    self.event('tool', T=m.tool)
            elif mm in (8, 7): m.coolant = True
            elif mm == 9: m.coolant = False
            elif mm in (30, 2):
                if m.modal['cycle']: self.add('WARN', 'G80', 'canned cycle still active at program end', self.where)
                return ('END',)
            elif mm == 99: return ('RETURN',)
            elif mm == 98:
                num = int(val('P')); return ('CALL', num, None, 'M98')
            elif mm in (0, 1): pass
            else: self.unsupported.add(f'M{mm}')
        # G04 dwell, G28 reference return
        if 4.0 in g: return None
        if 28.0 in g:
            if m.kind == 'mill':
                for L in 'XYZ':
                    if L in w: m.pos[L] = {'X': m.pos['X'], 'Y': m.pos['Y'], 'Z': 999.0}[L] if L == 'Z' else m.pos[L]
            else:
                m.pos = {'X': 400.0, 'Z': 300.0}
            self.event('home'); return None
        if m.kind == 'lathe' and 92.0 in g:  # Fanuc lathe (G-code system A): G92 single-pass threading cycle, modal
            m.modal['motion'] = 'G92'; self.g92 = dict(start=dict(m.pos), zend=m.pos['Z'], ev=None)
            if any(L in w for L in 'XUZW'): self.lathe_g92(w)
            return None
        if 10.0 in g or 92.0 in g: self.unsupported.add('G10/G92'); return None
        if 50.0 in g and m.kind == 'lathe' and val('S') is not None and not any(L in w for L in 'XZ'):
            return None
        # rotary axes (record only)
        for L in 'ABC':
            if L in w and m.kind == 'mill' and 65.0 not in g: m.rot[L] = val(L)
        # lathe cycles
        if m.kind == 'lathe':
            if 71.0 in g: return self.lathe_g71(w)
            if 70.0 in g: return self.lathe_g70(w, prog)
            if 74.0 in g: return self.lathe_g74(w)
            if 76.0 in g: return self.lathe_g76(w)
            if 72.0 in g or 73.0 in g or 75.0 in g: self.unsupported.add('G72/G73/G75 (lathe)'); return None
        # mill canned cycles
        cyc = [gv for gv in g if gv in (73.0, 81.0, 82.0, 83.0, 84.0, 85.0, 86.0, 89.0, 76.0)] if m.kind == 'mill' else []
        if cyc:
            m.modal['cycle'] = f'G{int(cyc[-1])}'; m.cyc = dict(init=m.pos['Z'])
            for L in 'ZRQP':
                if L in w: m.cyc[L] = val(L)
            if any(L in w for L in 'XY') or 'Z' in w: self.do_hole(w)
            return None
        if m.kind == 'mill' and m.modal['cycle'] and any(L in w for L in 'XY'):
            for L in 'ZRQP':
                if L in w: m.cyc[L] = val(L)
            self.do_hole(w); return None
        if m.kind == 'lathe' and m.modal['motion'] == 'G92' and any(L in w for L in 'XUZW'):
            self.lathe_g92(w); return None
        # plain motion
        axes = 'XYZ' if m.kind == 'mill' else 'XZUW'
        if any(L in w for L in axes):
            self.motion(w, g)
        return None

    # ---------------------------------------------------------- helpers
    def event(self, kind, **kw):
        e = Event(kind=kind, where=self.where, line=self.lineno, tool=self.m.tool, **kw); self.m.events.append(e); return e

    def target(self, w):
        m = self.m; t = dict(m.pos)
        if m.kind == 'mill':
            for L in 'XYZ':
                if L in w:
                    t[L] = w[L][0] if m.modal['dist'] == 'G90' else t[L] + w[L][0]
        else:
            if 'X' in w: t['X'] = w['X'][0]
            if 'Z' in w: t['Z'] = w['Z'][0]
            if 'U' in w: t['X'] = t['X'] + w['U'][0]
            if 'W' in w: t['Z'] = t['Z'] + w['W'][0]
        return t

    def rpm_at(self, pos=None):
        m = self.m
        if m.kind == 'lathe' and m.modal['css']:
            x = abs((pos or m.pos)['X'])
            n = m.S * 1000 / (math.pi * max(x, 1e-6)) if m.S else 0
            if m.css_clamp: n = min(n, m.css_clamp)
            return n
        return m.S

    def record(self, a, b, rapid, info=''):
        m = self.m
        mv = dict(a=a, b=b, rapid=rapid, tool=m.tool, F=m.F, S=m.S, css=m.modal['css'], comp=m.modal['comp'],
                  feedmode=m.modal['feedmode'], where=self.where, line=self.lineno, info=info, spindle=m.spindle,
                  coolant=m.coolant, H=m.H, lencomp=m.modal['lencomp'], D=m.D)
        m.moves.append(mv); return mv

    def motion(self, w, g):
        m = self.m; t = self.target(w); mode = m.modal['motion']
        if mode in ('G02', 'G03'):
            pts = self.arc_points(m.pos, t, w, mode)
            a = m.pos
            for p in pts: self.record(a, p, False, mode); a = p
        else:
            self.record(dict(m.pos), t, mode == 'G00')
        m.pos = t

    def arc_points(self, a, b, w, mode):
        m = self.m
        if m.kind == 'mill':
            ax = ('X', 'Y', 'I', 'J')
        else:
            ax = ('Z', 'X', 'K', 'I')
        p0 = (a[ax[0]], a[ax[1]] / (2 if m.kind == 'lathe' else 1)); p1 = (b[ax[0]], b[ax[1]] / (2 if m.kind == 'lathe' else 1))
        if 'R' in w:
            r = w['R'][0]; dx, dy = p1[0] - p0[0], p1[1] - p0[1]; d = math.hypot(dx, dy)
            h = math.sqrt(max(r * r - d * d / 4, 0)); mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            ccw = (mode == 'G03') ^ (r < 0)
            sgn = 1 if ccw else -1
            c = (mx - sgn * h * dy / d, my + sgn * h * dx / d)
        else:
            c = (p0[0] + (w[ax[2]][0] if ax[2] in w else 0), p0[1] + (w[ax[3]][0] if ax[3] in w else 0))
        a0 = math.atan2(p0[1] - c[1], p0[0] - c[0]); a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
        # G18 on a lathe: Fanuc defines G02/G03 as seen with +Z to the right and +X up (radius view),
        # the same sense as the mill's XY view, so no flip is needed.
        ccw = (mode == 'G03')
        if ccw and a1 <= a0: a1 += 2 * math.pi
        if not ccw and a1 >= a0: a1 -= 2 * math.pi
        n = max(4, int(abs(a1 - a0) / math.radians(5)))
        r = math.hypot(p0[0] - c[0], p0[1] - c[1]); pts = []
        for k in range(1, n + 1):
            ang = a0 + (a1 - a0) * k / n; u = c[0] + r * math.cos(ang); v = c[1] + r * math.sin(ang)
            q = dict(b); q[ax[0]] = u; q[ax[1]] = v * (2 if m.kind == 'lathe' else 1); pts.append(q)
        return pts

    # ---------------------------------------------------------- mill hole cycles
    def do_hole(self, w):
        m = self.m; c = m.cyc; cyc = m.modal['cycle']
        t = self.target({L: w[L] for L in 'XY' if L in w})
        if 'Z' not in c or 'R' not in c:
            self.add('ERROR', 'CYCLE', f'{cyc} needs Z and R', self.where); return
        z, r, init = c['Z'], c['R'], c['init']
        if m.modal['dist'] == 'G91': self.add('WARN', 'CYCLE', 'canned cycle in G91: Z and R read as incremental by most controls; use G90', self.where)
        a = dict(m.pos)
        top = max(init, a['Z'])
        p1 = dict(a); p1['X'], p1['Y'] = t['X'], t['Y']
        self.record(a, p1, True, cyc + ' position')
        pr = dict(p1); pr['Z'] = r; self.record(p1, pr, True, cyc + ' to R')
        pb = dict(pr); pb['Z'] = z
        q = c.get('Q')
        if cyc in ('G73', 'G83') and q:
            zc = r; prev = dict(pr)
            while zc - q > z + 1e-9:
                zc -= q; pn = dict(pr); pn['Z'] = zc; self.record(prev, pn, False, cyc + ' peck')
                if cyc == 'G83': self.record(pn, pr, True, cyc + ' retract'); prev = dict(pr)
                else: prev = pn
            self.record(prev, pb, False, cyc + ' peck')
        else:
            self.record(pr, pb, False, cyc + ' feed')
        back = dict(pb); back['Z'] = init if m.modal['retract'] == 'G98' else r
        self.record(pb, back, cyc not in ('G85', 'G89', 'G84'), cyc + ' retract')
        m.pos = back
        self.event('hole', X=t['X'], Y=t['Y'], Z=z, R=r, cycle=cyc, Q=q, P=c.get('P'), init=init,
                   retract=m.modal['retract'], S=m.S, F=m.F, D=m.D)

    # ---------------------------------------------------------- lathe cycles
    def contour(self, prog, p, q):
        """Collect the P..Q profile as absolute points (X diameter, Z) starting at the cycle start point."""
        if p not in prog.labels or q not in prog.labels:
            raise MacroError(f'profile blocks N{p} or N{q} not found')
        i0, i1 = prog.labels[p], prog.labels[q]
        pts = [dict(self.m.pos)]; cur = dict(self.m.pos); comp = None; motion = 'G00'; feed = None
        for (_, code, _) in prog.lines[i0:i1 + 1]:
            body = re.sub(r'^N\d+\s*', '', code)
            if not body: continue
            ws = split_words(body, self.vars)
            g = [v for (L, v, _) in ws if L == 'G']
            for gv in g:
                if gv in (0, 1, 2, 3): motion = f'G0{int(gv)}'
                if gv in (41, 42): comp = f'G{int(gv)}'
            d = {L: (v, dec) for (L, v, dec) in ws}
            if 'F' in d: feed = d['F'][0]
            nxt = dict(cur)
            if 'X' in d: nxt['X'] = d['X'][0]
            if 'Z' in d: nxt['Z'] = d['Z'][0]
            if 'U' in d: nxt['X'] += d['U'][0]
            if 'W' in d: nxt['Z'] += d['W'][0]
            if motion in ('G02', 'G03'):
                saved = self.m.pos; self.m.pos = cur
                for pt in self.arc_points(cur, nxt, d, motion): pts.append(pt)
                self.m.pos = saved
            else: pts.append(nxt)
            cur = nxt
        return pts, comp, feed

    def lathe_g71(self, w):
        m = self.m
        if 'P' not in w:  # first block: U depth, R retract
            self.g71 = dict(d=w['U'][0] if 'U' in w else None, e=w['R'][0] if 'R' in w else 0.5); return None
        prog = self.cur_prog()
        p, q = int(w['P'][0]), int(w['Q'][0])
        u = w['U'][0] if 'U' in w else 0.0; ww = w['W'][0] if 'W' in w else 0.0
        F = w['F'][0] if 'F' in w else m.F
        d = getattr(self, 'g71', {}).get('d'); e = getattr(self, 'g71', {}).get('e', 0.5)
        if d is None: self.add('ERROR', 'G71', 'G71 two-block format: first block G71 U(depth) R(retract) missing', self.where); return None
        pts, comp, ffin = self.contour(prog, p, q)
        start = dict(m.pos)
        ID = pts[1]['X'] > start['X'] if len(pts) > 1 else False  # ID when profile starts above the start X? decide by monotonic direction
        xs = [pt['X'] for pt in pts[1:]]
        increasing = all(xs[k] <= xs[k + 1] + 1e-9 for k in range(len(xs) - 1))
        decreasing = all(xs[k] >= xs[k + 1] - 1e-9 for k in range(len(xs) - 1))
        if not (increasing or decreasing):
            self.add('ERROR', 'G71', f'G71 Type I profile N{p} to N{q} is not monotonic in X (an undercut needs a separate operation)', self.where)
        ID = decreasing and not increasing
        zs = [pt['Z'] for pt in pts[1:]]
        if not all(zs[k] >= zs[k + 1] - 1e-9 for k in range(len(zs) - 1)):
            self.add('ERROR', 'G71', f'G71 profile N{p} to N{q} must move steadily toward the chuck (Z decreasing)', self.where)
        # offset profile by finishing allowance
        off = [dict(X=pt['X'] + u, Z=pt['Z'] + ww) for pt in pts[1:]]
        prof_r = lambda zq: self._x_at(off, zq)
        self.profiles[(p, q)] = dict(pts=pts, comp=comp, ffin=ffin, ID=ID, u=u, w=ww, start=start, where=self.where, prog=prog.number)
        self.event('g71', P=p, Q=q, ID=ID, d=d, U=u, W=ww, F=F, comp=comp, S=m.S, css=m.modal['css'])
        # roughing passes (diameter steps of 2d)
        xlim = min(o['X'] for o in off) if not ID else max(o['X'] for o in off)
        x = start['X']; step = 2 * d * (-1 if not ID else 1)
        zend_default = min(o['Z'] for o in off)
        pos = dict(start); n = 0
        while True:
            x += step
            if (not ID and x <= xlim + 1e-9) or (ID and x >= xlim - 1e-9): break
            zcut = self._z_at(off, x, ID)
            if zcut is None: zcut = zend_default
            a = dict(X=x, Z=start['Z']); self.record(pos, a, True, 'G71 step')
            b = dict(X=x, Z=zcut); mv = self.record(a, b, False, 'G71 rough'); mv['F'] = F
            r = dict(X=x + (2 * e if not ID else -2 * e), Z=zcut + e); self.record(b, r, False, 'G71 retract')
            back = dict(X=r['X'], Z=start['Z']); self.record(r, back, True, 'G71 return'); pos = back; n += 1
            if n > 500: break
        # semi-finish pass along offset profile
        prev = pos
        for o in off:
            mv = self.record(prev, o, False, 'G71 profile'); mv['F'] = F; prev = o
        self.record(prev, start, True, 'G71 return'); m.pos = dict(start)
        return ('JUMP', q)

    def _z_at(self, prof, x, ID):
        """Largest Z (closest to start) where the profile reaches diameter x."""
        for k in range(len(prof) - 1):
            a, b = prof[k], prof[k + 1]
            lo, hi = sorted((a['X'], b['X']))
            if (not ID and lo - 1e-9 <= x <= hi + 1e-9 and b['X'] > a['X'] - 1e-9) or (ID and lo - 1e-9 <= x <= hi + 1e-9):
                if abs(b['X'] - a['X']) < 1e-9: return a['Z']
                t = (x - a['X']) / (b['X'] - a['X']); return a['Z'] + t * (b['Z'] - a['Z'])
        return None
    def _x_at(self, prof, z): return None

    def lathe_g70(self, w, prog):
        m = self.m; p, q = int(w['P'][0]), int(w['Q'][0])
        prog = self.cur_prog()
        pts, comp, ffin = self.contour(prog, p, q)
        start = dict(m.pos)
        if comp is None and m.modal['comp'] == 'G40':
            self.add('WARN', 'TNR', f'G70 P{p} Q{q}: no tool nose radius compensation (G41/G42) on the finishing contour; tapers, arcs, and chamfers will be off by the nose radius', self.where)
        prev = start
        for pt in pts[1:]:
            mv = self.record(prev, pt, False, 'G70 finish'); mv['F'] = ffin or m.F; mv['comp'] = comp; prev = pt
        self.record(prev, start, True, 'G70 return'); m.pos = dict(start)
        self.event('g70', P=p, Q=q, pts=pts, comp=comp, S=m.S, css=m.modal['css'], F=ffin)
        return None

    def lathe_g74(self, w):
        m = self.m
        if 'Z' not in w and 'W' not in w:
            self.g74 = dict(e=w['R'][0] if 'R' in w else 0.5); return None
        t = self.target(w); q = (w['Q'][0] / 1000.0) if 'Q' in w else None
        F = w['F'][0] if 'F' in w else m.F
        start = dict(m.pos); z = start['Z']; prev = dict(start); e = getattr(self, 'g74', {}).get('e', 0.5)
        while q and z - q > t['Z'] + 1e-9:
            z -= q; p = dict(X=start['X'], Z=z); mv = self.record(prev, p, False, 'G74 peck'); mv['F'] = F
            r = dict(X=start['X'], Z=z + e); self.record(p, r, True, 'G74 relief'); prev = r
        end = dict(X=start['X'], Z=t['Z']); mv = self.record(prev, end, False, 'G74 peck'); mv['F'] = F
        self.record(end, start, True, 'G74 return'); m.pos = dict(start)
        self.event('g74', X=start['X'], Z=t['Z'], Q=q, F=F, S=m.S, css=m.modal['css'])
        return None

    def lathe_g76(self, w):
        m = self.m
        if 'X' not in w and 'U' not in w:
            pv = int(w['P'][0]) if 'P' in w else 0
            self.g76 = dict(m=pv // 10000, r=(pv // 100) % 100, a=pv % 100, qmin=(w['Q'][0] / 1000 if 'Q' in w else 0.1), R=(w['R'][0] if 'R' in w else 0.0))
            return None
        t = self.target(w); k = w['P'][0] / 1000.0; d1 = w['Q'][0] / 1000.0; F = w['F'][0]
        g = getattr(self, 'g76', dict(m=1, r=0, a=60, qmin=0.1, R=0))
        start = dict(m.pos); major = None
        # passes by constant area
        depths = []; n = 1
        while True:
            dn = d1 * math.sqrt(n)
            if n > 1 and dn - depths[-1] < g['qmin']: dn = depths[-1] + g['qmin']
            if dn >= k - g['R']: break
            depths.append(dn); n += 1
            if n > 200: break
        depths.append(k - g['R']); depths += [k] * max(g['m'], 1)
        xminor = t['X']; xstart_major = xminor + 2 * k
        for dpt in depths:
            x = xstart_major - 2 * dpt
            a = dict(X=x, Z=start['Z']); self.record(start, a, True, 'G76 infeed')
            b = dict(X=x, Z=t['Z']); mv = self.record(a, b, False, 'G76 thread'); mv['F'] = F; mv['thread'] = True
            self.record(b, dict(X=start['X'], Z=t['Z']), True, 'G76 out'); self.record(dict(X=start['X'], Z=t['Z']), start, True, 'G76 back')
        m.pos = dict(start)
        self.event('thread', minor=xminor, k=k, pitch=F, zend=t['Z'], zstart=start['Z'], passes=len(depths), S=m.S, css=m.modal['css'], angle=g['a'])
        return None

    def lathe_g92(self, w):
        """One G92 threading pass: rapid in to X, thread to Z, rapid out to the start X, rapid back to the start Z."""
        m = self.m; c = self.g92; start = c['start']; F = m.F
        t = dict(start)
        if 'X' in w: t['X'] = w['X'][0]
        if 'U' in w: t['X'] = start['X'] + w['U'][0]
        if 'Z' in w: c['zend'] = w['Z'][0]
        if 'W' in w: c['zend'] = start['Z'] + w['W'][0]
        x = t['X']; ze = c['zend']
        a = dict(X=x, Z=start['Z']); self.record(start, a, True, 'G92 infeed')
        b = dict(X=x, Z=ze); mv = self.record(a, b, False, 'G92 thread'); mv['thread'] = True
        self.record(b, dict(X=start['X'], Z=ze), True, 'G92 out'); self.record(dict(X=start['X'], Z=ze), start, True, 'G92 back')
        m.pos = dict(start)
        e = c['ev']
        if e is None:
            c['ev'] = self.event('thread', minor=x, k=None, pitch=F, zend=ze, zstart=start['Z'], passes=1, S=m.S,
                                 css=m.modal['css'], angle=0, cycle='G92', first=x)
        else:
            e['minor'] = min(e['minor'], x) if start['X'] > x else max(e['minor'], x); e['passes'] += 1; e['zend'] = ze

    def cur_prog(self):
        # the program currently executing is the one whose 'where' prefix matches
        num = int(self.where.split()[0][1:]) if self.where.startswith('O') else None
        return self.progs.get(num, self.main)
