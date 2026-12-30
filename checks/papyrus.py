"""Turns the mod's own Papyrus source into Python, so the real rules can be run without the game.
Only the parts of the language these scripts use. Everything is lower-cased, because Papyrus doesn't care."""
import os, re
TOK = re.compile(r'''(?P<ws>[ \t]+)|(?P<str>"(?:\\.|[^"\\])*")|(?P<num>0x[0-9a-fA-F]+|\d+\.\d+|\d+)|(?P<id>[A-Za-z_]\w*)|(?P<op>\|\||&&|==|!=|<=|>=|\+=|-=|\*=|/=|%=|[-+*/%=<>!().,\[\]])''')
SIMPLE = {'int', 'float', 'bool', 'string'}

def clean(src):
    src = re.sub(r';/.*?/;', '', src, flags=re.S); out = []; doc = False
    for ln in src.split('\n'):
        s = ''; q = False
        for ch in ln:
            if doc:
                if ch == '}': doc = False
                continue
            if ch == '"': q = not q
            if ch == ';' and not q: break
            if ch == '{' and not q: doc = True; continue
            s += ch
        out.append(s)
    return re.sub(r'\\[ \t]*\n', ' \n', '\n'.join(out)).split('\n')

class Script:
    def __init__(s, path):
        s.lines = clean(open(path).read()); s.i = 0; s.props = {}; s.vars = {}; s.funcs = {}; s.out = []; h = s.lines[0].split(); s.name = h[1]; s.key = h[1].lower(); s.ext = h[3].lower() if len(h) > 3 else ''
        s.parse_top()
    def toks(s, ln):
        p = 0; r = []
        while p < len(ln):
            m = TOK.match(ln, p)
            if not m: raise SyntaxError(f'{s.name}: {ln!r} at {p}')
            p = m.end()
            if m.lastgroup != 'ws': r.append((m.lastgroup, m.group()))
        return r
    def parse_top(s):
        n = len(s.lines); i = 1
        while i < n:
            ln = s.lines[i].strip(); low = ln.lower(); i += 1
            if not ln: continue
            m = re.match(r'(\w+)(\[\])?\s+property\s+(\w+)\s*(?:=\s*(\S+))?\s*(.*)', ln, re.I)
            if m: s.props[m.group(3).lower()] = (m.group(1).lower() + (m.group(2) or ''), m.group(4), m.group(5).lower()); continue
            m = re.match(r'(?:(\w+)(\[\])?\s+)?(function|event)\s+(\w+)\s*\((.*?)\)\s*(.*)$', ln, re.I)
            if m:
                body = []; end = 'end' + m.group(3).lower()
                while s.lines[i].strip().lower() != end: body.append((i + 1, s.lines[i].strip())); i += 1
                i += 1; pars = []
                for p in filter(None, (x.strip() for x in m.group(5).split(','))):
                    q = re.match(r'(\w+)(\[\])?\s+(\w+)\s*(?:=\s*(.+))?$', p); pars.append((q.group(1).lower() + (q.group(2) or ''), q.group(3).lower(), q.group(4)))
                s.funcs[m.group(4).lower()] = ((m.group(1) or '').lower() + (m.group(2) or ''), pars, body); continue
            m = re.match(r'(\w+)(\[\])?\s+(\w+)\s*(?:=\s*(.+))?$', ln)
            if m: s.vars[m.group(3).lower()] = (m.group(1).lower() + (m.group(2) or ''), m.group(4)); continue
            raise SyntaxError(f'{s.name}:{i}: {ln}')

def default(t): return {'int': '0', 'float': '0.0', 'bool': 'False', 'string': '""'}.get(t, 'None')
def conv(t, e):
    if t == 'float': return f'float({e})'
    if t == 'bool': return f'bool({e})'
    if t == 'int': return f'_int({e})'
    return e
UTIL = {'utility', 'game', 'debug', 'math', 'imagespacemodifier', 'netimmerse', 'higgsvr', 'planck', 'othread', 'skse', 'stringutil', 'wornobject', 'po3_sksefunctions', 'nioverride'}

class Gen:
    def __init__(g, sc, all_): g.s = sc; g.all = all_
    def expr(g, tk):
        g.t = tk; g.p = 0; e = g.or_(); assert g.p == len(tk), (g.s.name, tk, g.p); return e
    def peek(g): return g.t[g.p][1].lower() if g.p < len(g.t) else None
    def eat(g, v=None):
        k = g.t[g.p]; g.p += 1
        if v is not None: assert k[1].lower() == v, (g.s.name, g.t, g.p, v)
        return k
    def bin(g, sub, ops):
        a = sub()
        while g.peek() in ops: o = g.eat()[1]; b = sub(); a = ops[o](a, b)
        return a
    def or_(g): return g.bin(g.and_, {'||': lambda a, b: f'({a} or {b})'})
    def and_(g): return g.bin(g.cmp, {'&&': lambda a, b: f'({a} and {b})'})
    def cmp(g): return g.bin(g.add, {o: (lambda o: lambda a, b: f'({a} {o} {b})')(o) for o in ('==', '!=', '<', '>', '<=', '>=')})
    def add(g): return g.bin(g.mul, {'+': lambda a, b: f'_cat({a}, {b})' if '"' in a + b else f'({a} + {b})', '-': lambda a, b: f'({a} - {b})'})
    def mul(g): return g.bin(g.un, {'*': lambda a, b: f'({a} * {b})', '/': lambda a, b: f'_div({a}, {b})', '%': lambda a, b: f'({a} % {b})'})
    def un(g):
        if g.peek() == '!': g.eat(); return f'(not {g.un()})'
        if g.peek() == '-': g.eat(); return f'(-{g.un()})'
        a = g.post()
        while g.peek() == 'as':
            g.eat(); t = g.eat()[1].lower(); a = f'_int({a})' if t == 'int' else conv(t, a) if t in SIMPLE else f'_as({a}, "{t}")'
        return a
    def args(g):
        g.eat('('); r = []
        while g.peek() != ')':
            r.append(g.or_())
            if g.peek() == ',': g.eat()
        g.eat(')'); return ', '.join(r)
    def post(g):
        k, v = g.eat(); low = v.lower()
        if k == 'num' or k == 'str': a = v
        elif v == '(': a = g.or_(); g.eat(')'); a = f'({a})'
        elif low in ('true', 'false', 'none'): a = low.capitalize()
        elif low == 'self': a = 'self'
        elif low == 'new': t = g.eat()[1].lower(); g.eat('['); n = g.or_(); g.eat(']'); a = f'_Arr([{default(t)}] * {n})'
        elif g.peek() == '(': a = f'self.m_{low}({g.args()})'
        elif low in g.loc: a = 'v_' + low
        elif low in g.s.vars: a = 'self.v_' + low
        elif low in g.s.props: a = 'self.p_' + low
        elif low in UTIL: a = 'W.' + low
        elif low in g.all: a = f'_Static({low!r})'
        else: raise NameError(f'{g.s.name}: {v}')
        while g.peek() in ('.', '['):
            if g.eat()[1] == '[': i = g.or_(); g.eat(']'); a = f'{a}[{i}]'
            else:
                n = g.eat()[1].lower()
                a = f'{a}.m_{n}({g.args()})' if g.peek() == '(' else f'len({a})' if n == 'length' else f'{a}.p_{n}'
        return a
    def lhs(g, tk):  # assignment target, and its declared type when known
        a = g.expr(tk)
        if len(tk) == 1: n = tk[0][1].lower(); t = g.loc.get(n) or (g.s.vars.get(n) or g.s.props.get(n))[0]; return a, t
        if tk[-1][1] == ']' and tk[1][1] == '[': n = tk[0][1].lower(); t = (g.loc.get(n) or (g.s.vars.get(n) or g.s.props.get(n))[0]).rstrip('[]'); return a, t
        n = tk[-1][1].lower(); ts = {o.props[n][0] for o in g.all.values() if n in o.props}; return a, ts.pop() if len(ts) == 1 else ''
    def func(g, name):
        ret, pars, body = g.s.funcs[name]; g.loc = {p[1]: p[0] for p in pars}
        for _, ln in body:  # Papyrus hoists nothing, but Python locals need to exist
            m = re.match(r'(\w+)(\[\])?\s+(\w+)\s*(=.*)?$', ln)
            if m and m.group(1).lower() not in ('return', 'if', 'while', 'elseif'): g.loc[m.group(3).lower()] = m.group(1).lower() + (m.group(2) or '')
        o = [f'    def m_{name}(self{"".join(f", v_{n}" + ("=" + (d if d.lower() not in ("true", "false", "none") else d.capitalize()) if d else "") for t, n, d in pars)}):']; ind = 2; w = lambda x: o.append('    ' * ind + x)
        for t, n, d in pars:
            if t in ('float',): w(f'v_{n} = float(v_{n})')
        w('_enter(self)')
        for no, ln in body:
            if not ln: continue
            tk = g.s.toks(ln); k = tk[0][1].lower()
            if k == 'if': w(f'if {g.expr(tk[1:])}:'); ind += 1; w(f'_hit({g.s.name!r}, {no})')
            elif k == 'elseif': ind -= 1; w(f'elif {g.expr(tk[1:])}:'); ind += 1; w(f'_hit({g.s.name!r}, {no})')
            elif k == 'else': ind -= 1; w('else:'); ind += 1; w(f'_hit({g.s.name!r}, {no})')
            elif k == 'while': w(f'while {g.expr(tk[1:])}:'); ind += 1; w('_spin()')
            elif k in ('endif', 'endwhile'): ind -= 1
            elif k == 'return': w('return ' + (conv(ret, g.expr(tk[1:])) if len(tk) > 1 else ''))
            else:
                eq = next((i for i, x in enumerate(tk) if x[1] in ('=', '+=', '-=', '*=', '/=', '%=')), None)
                m = re.match(r'(\w+)(\[\])?\s+(\w+)\s*(=|$)', ln)
                if m: t = m.group(1).lower() + (m.group(2) or ''); w(f'v_{m.group(3).lower()} = ' + (conv(t, g.expr(tk[eq + 1:])) if eq is not None else default(t)))
                elif eq is not None:
                    a, t = g.lhs(tk[:eq]); e = g.expr(tk[eq + 1:]); op = tk[eq][1]
                    w(f'{a} = ' + (conv(t, e) if op == '=' else conv(t, f'_div({a}, {e})' if op == '/=' else f'({a} {op[0]} ({e}))')))
                else: w(g.expr(tk))
        w('return ' + (default(ret) if ret else 'None')); return o
    def cls(g):
        s = g.s; o = [f'class {s.name}({g.all[s.ext].name if s.ext in g.all else "_Script"}):', f'    key = {s.key!r}; ext = {s.ext!r}', '    def reset(self):', '        super().reset()' if s.ext in g.all else '        pass']
        for n, (t, d, fl) in s.props.items(): o.append(f'        self.p_{n} = ' + (conv(t, d.capitalize() if d.lower() in ("true", "false", "none") else d) if d else default(t)))
        for n, (t, d) in s.vars.items(): o.append(f'        self.v_{n} = ' + (conv(t, d.capitalize() if d.lower() in ("true", "false", "none") else d) if d else default(t)))
        for f in s.funcs: o += g.func(f)
        return o

def load(folder):
    ss = {}
    for f in sorted(os.listdir(folder)):
        if f.endswith('.psc'): s = Script(f'{folder}/{f}'); ss[s.key] = s
    src = []
    for s in ss.values():
        if s.ext in ss: s.props = {**ss[s.ext].props, **s.props}  # built on another of ours
    for s in sorted(ss.values(), key=lambda s: s.ext in ss): src += Gen(s, ss).cls() + ['']
    return ss, '\n'.join(src)

if __name__ == '__main__':
    import sys
    ss, src = load(sys.argv[1]); compile(src, 'x', 'exec'); print(len(ss), 'scripts', src.count('\n'), 'lines'); open(sys.argv[2], 'w').write(src) if len(sys.argv) > 2 else None
