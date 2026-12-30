"""Schema-driven reader/writer for Skyrim SE/VR NIF files (20.2.0.7, user 12, stream 100).

Everything about block layout comes from the official nif.xml, so nothing here is written from
memory. `python tools/nif.py roundtrip <files>` proves it by rewriting real meshes byte for byte.
"""
import os, re, struct, sys, xml.etree.ElementTree as ET

XML = os.environ.get('TM_NIFXML', os.path.join(os.path.dirname(__file__), '..', 'build', 'ref', 'nif.xml'))
VER, USER, BSVER = 0x14020007, 12, 100

BASIC = {'bool': 'B', 'byte': 'B', 'char': 'B', 'sbyte': 'b', 'normbyte': 'B', 'short': 'h', 'ushort': 'H',
         'int': 'i', 'uint': 'I', 'ulittle32': 'I', 'int64': 'q', 'uint64': 'Q', 'float': 'f', 'hfloat': 'H',
         'Ref': 'i', 'Ptr': 'i', 'FileVersion': 'I', 'BlockTypeIndex': 'H', 'StringOffset': 'I',
         'NiFixedString': 'I', 'BSFixedString': 'I'}


def _ver(s):
    a = ([int(x) for x in s.split('.')] + [0, 0, 0])[:4]
    return (a[0] << 24) | (a[1] << 16) | (a[2] << 8) | a[3]


class Schema:
    def __init__(s, path=XML):
        root = ET.parse(path).getroot()
        s.tok = {}
        for t in root.findall('token'):
            for c in t:
                s.tok[c.get('token')] = c.get('string')
        s.enum, s.const, s.struct, s.fields = {}, {}, {}, {}
        for tag in ('enum', 'bitflags', 'bitfield'):
            for e in root.findall(tag):
                s.enum[e.get('name')] = e.get('storage')
                for o in e.findall('option'):
                    v = o.get('value') or o.get('bit')
                    v = int(v, 0) if v else 0
                    s.const[o.get('name')] = (1 << v) if tag == 'bitflags' and o.get('bit') else v
        for e in list(root.findall('struct')) + list(root.findall('niobject')):
            s.struct[e.get('name')] = e
        s.cache = {}

    def expand(s, x):
        for _ in range(6):
            y = re.sub(r'#[A-Z0-9_]+#', lambda m: s.tok.get(m[0], m[0]), x)
            if y == x:
                break
            x = y
        return x

    def compile(s, x):
        x = s.expand(x)
        out, i = [], 0
        ops = ['&&', '||', '<=', '>=', '==', '!=', '<<', '>>', '<', '>', '&', '|', '+', '-', '*', '/', '(', ')', '!']
        while i < len(x):
            if x[i].isspace():
                i += 1; continue
            m = re.match(r'\d+\.\d+\.\d+\.\d+', x[i:])
            if m: out.append(str(_ver(m[0]))); i += m.end(); continue
            m = re.match(r'0x[0-9a-fA-F]+|\d+\.\d+(e[+-]\d+)?|\d+', x[i:])
            if m: out.append(m[0]); i += m.end(); continue
            m = re.match(r'#ARG#(\\[A-Za-z][\w ]*)?', x[i:])
            if m:
                out.append('A' if not m[1] else f'P(A,{m[1][1:].strip()!r})'); i += m.end(); continue
            for o in ops:
                if x.startswith(o, i):
                    out.append({'&&': ' and ', '||': ' or ', '!': ' not ', '/': '//'}.get(o, o)); i += len(o); break
            else:
                m = re.match(r"[A-Za-z_][\w \\\.:\?']*", x[i:])
                if not m: raise ValueError(f'expr {x!r} at {i}')
                n = m[0].strip()
                out.append({'true': '1', 'false': '0', 'INFINITY': 'float("inf")'}.get(n.lower() if n in ('true', 'false') else n, f'G({n!r})')); i += m.end()
        return compile(''.join(out).strip(), x, 'eval')

    def get(s, name):
        """Flat list of fields that exist in our one file version, inherited first."""
        if name in s.fields: return s.fields[name]
        e = s.struct[name]
        r = list(s.get(e.get('inherit'))) if e.get('inherit') else []
        env = {'G': lambda n: {'Version': VER, 'User Version': USER, r'BS Header\BS Version': BSVER}[n]}
        for f in e.findall('field'):
            a = f.attrib
            if a.get('since') and not a['since'].startswith('V') and VER < _ver(a['since']): continue
            if a.get('until') and not a['until'].startswith('V') and VER > _ver(a['until']): continue
            if a.get('vercond') and not eval(s.compile(a['vercond']), env): continue
            d = a.get('default'); vd = None
            for c in f.findall('default'):
                vs = c.get('versions') or ''
                if '#SSE#' in vs or '#SKY_AND_LATER#' in vs or '#BETHESDA#' in vs: vd = c.get('value')
            r.append(dict(name=a['name'], type=a['type'], template=a.get('template'),
                          length=s.compile(a['length']) if a.get('length') else None, length_s=a.get('length'),
                          width=s.compile(a['width']) if a.get('width') else None, width_s=a.get('width'),
                          arg=s.compile(a['arg']) if a.get('arg') else None,
                          cond=s.compile(a['cond']) if a.get('cond') else None, default=vd or d,
                          only=a.get('onlyT'), exclude=a.get('excludeT')))
        s.fields[name] = r
        return r

    def isa(s, t, base):
        while t:
            if t == base: return True
            t = s.struct[t].get('inherit')
        return False


SCH = None
def schema():
    global SCH
    SCH = SCH or Schema()
    return SCH


def _path(d, n):
    for p in n.split('\\'): d = d[p]
    return d


def _env(d, arg, sch):
    def G(n):
        if n in d: return d[n]
        if '\\' in n: return _path(d, n)
        if n == 'Version': return VER
        if n == 'User Version': return USER
        if n in sch.const: return sch.const[n]
        return 0  # a field whose own condition was false
    return {'G': G, 'A': arg, 'P': _path}


class Reader:
    def __init__(s, buf): s.b, s.o, s.sch = buf, 0, schema()
    def u(s, f):
        v = struct.unpack_from('<' + f, s.b, s.o); s.o += struct.calcsize('<' + f); return v[0]
    def val(s, t, tmpl, arg):
        if t == '#T#': t = tmpl
        if t in BASIC: return s.u(BASIC[t])
        if t in s.sch.enum: return s.val(s.sch.enum[t], None, None)
        if t == 'SizedString':
            n = s.u('I'); v = s.b[s.o:s.o + n]; s.o += n; return v.decode('latin1')
        if t == 'ExportString':
            n = s.u('B'); v = s.b[s.o:s.o + n]; s.o += n; return v.decode('latin1')
        if t == 'HeaderString':
            e = s.b.index(b'\n', s.o); v = s.b[s.o:e]; s.o = e + 1; return v.decode('latin1')
        return s.obj(t, arg, tmpl)
    def obj(s, t, arg=None, tmpl=None, base=None):
        d = {}
        for f in s.sch.get(t):
            if f['only'] and not s.sch.isa(base, f['only']): continue
            if f['exclude'] and s.sch.isa(base, f['exclude']): continue
            env = _env(d, arg, s.sch)
            if f['cond'] and not eval(f['cond'], env): continue
            a = eval(f['arg'], env) if f['arg'] else arg
            tm = tmpl if f['type'] == '#T#' or f['template'] == '#T#' else f['template']
            if f['length'] is None: d[f['name']] = s.val(f['type'], tm, a); continue
            n = eval(f['length'], env)
            if f['width'] is None: d[f['name']] = [s.val(f['type'], tm, a) for _ in range(n)]
            else:
                w = eval(f['width'], env)
                d[f['name']] = [[s.val(f['type'], tm, a) for _ in range(w[i] if isinstance(w, list) else w)] for i in range(n)]
        return d


class Writer:
    def __init__(s): s.p, s.sch = [], schema()
    def val(s, t, tmpl, arg, v):
        if t == '#T#': t = tmpl
        if t in BASIC: s.p.append(struct.pack('<' + BASIC[t], v)); return
        if t in s.sch.enum: s.val(s.sch.enum[t], None, None, v); return
        if t == 'SizedString': b = v.encode('latin1'); s.p.append(struct.pack('<I', len(b)) + b); return
        if t == 'ExportString': b = v.encode('latin1'); s.p.append(struct.pack('<B', len(b)) + b); return
        if t == 'HeaderString': s.p.append(v.encode('latin1') + b'\n'); return
        s.obj(t, v, arg, tmpl)
    def default(s, f, t, tmpl):
        if t == '#T#': t = tmpl
        if t in s.sch.enum:
            d = f['default']
            if not d: return 0
            d = s.sch.expand(d)
            if d in s.sch.const: return s.sch.const[d]
            try: return int(d, 0)
            except ValueError: return 0
        if t in ('Ref', 'Ptr'): return -1
        if t in ('NiFixedString', 'BSFixedString'): return 0xFFFFFFFF
        if t in ('float',):
            d = s.sch.expand(f['default'] or '0'); return float(d.replace('INFINITY', 'inf'))
        if t in BASIC:
            d = s.sch.expand(f['default'] or '0')
            if d.lower() in ('true', 'false'): return int(d.lower() == 'true')
            try: return int(d, 0)
            except ValueError: return s.sch.const.get(d, 0) if '.' not in d else _ver(d)
        if t in ('SizedString', 'ExportString'): return ''
        return {}
    def obj(s, t, v, arg=None, tmpl=None, base=None):
        fs = s.sch.get(t); d = {}
        known = {f['name'] for f in fs}
        bad = set(k for k in v if k not in known and not k.startswith('_'))
        if bad: raise KeyError(f'{t} has no field {bad}')
        for f in fs:
            if f['only'] and not s.sch.isa(base, f['only']): continue
            if f['exclude'] and s.sch.isa(base, f['exclude']): continue
            env = _env(d, arg, s.sch)
            if f['cond'] and not eval(f['cond'], env): continue
            a = eval(f['arg'], env) if f['arg'] else arg
            tm = tmpl if f['type'] == '#T#' or f['template'] == '#T#' else f['template']
            n = f['name']
            if n in v: x = v[n]
            elif f['length'] is not None:
                cnt = eval(f['length'], env)
                if f['width'] is not None: x = [[s.default(f, f['type'], tm)] * eval(f['width'], env) for _ in range(cnt)]
                else: x = [s.default(f, f['type'], tm)] * cnt
            else:
                x = None
                for g in fs:  # a count: take it from the array it counts
                    if g['length_s'] == n and g['name'] in v: x = len(v[g['name']])
                    if g['width_s'] == n and v.get(g['name']): x = len(v[g['name']][0])
                if x is None: x = s.default(f, f['type'], tm)
            d[n] = x
            if f['length'] is None: s.val(f['type'], tm, a, x); continue
            cnt = eval(f['length'], env)
            if len(x) != cnt: raise ValueError(f'{t}.{n}: {len(x)} items, header says {cnt}')
            for r in x:
                if f['width'] is None: s.val(f['type'], tm, a, r)
                else:
                    for c in r: s.val(f['type'], tm, a, c)
        return d


class Nif:
    """blocks: list of (type, dict). Strings are kept as indices in raw form."""
    def __init__(s): s.blocks, s.strings, s.roots, s.info = [], [], [0], {}
    def string(s, t):
        if t is None: return 0xFFFFFFFF
        if t not in s.strings: s.strings.append(t)
        return s.strings.index(t)
    def add(s, _type, **kw):
        s.blocks.append((_type, {k.replace('_', ' ') if k.replace('_', ' ') in {f['name'] for f in schema().get(_type)} else k: v for k, v in kw.items()}))
        return len(s.blocks) - 1

    @classmethod
    def read(cls, data):
        r = Reader(data); n = cls()
        h = r.obj('Header')
        if h['Version'] != VER or h['BS Header']['BS Version'] != BSVER: raise ValueError('not an SE nif')
        n.header, n.strings = h, h['Strings']
        for i, ti in enumerate(h['Block Type Index']):
            t = h['Block Types'][ti & 0x7fff]; st = r.o
            n.blocks.append((t, r.obj(t, base=t)))
            if r.o - st != h['Block Size'][i]: raise ValueError(f'block {i} {t}: read {r.o - st}, size says {h["Block Size"][i]}')
        f = r.obj('Footer'); n.roots = f['Roots']
        if r.o != len(data): raise ValueError(f'{len(data) - r.o} bytes left')
        return n

    def write(s, keep_header=False):
        body, sizes = [], []
        for t, d in s.blocks:
            w = Writer(); w.obj(t, d, base=t); b = b''.join(w.p); body.append(b); sizes.append(len(b))
        types = []
        for t, _ in s.blocks:
            if t not in types: types.append(t)
        if keep_header: h = s.header
        else:
            h = {'Header String': 'Gamebryo File Format, Version 20.2.0.7', 'Version': VER, 'Endian Type': 1, 'User Version': USER,
                 'Num Blocks': len(s.blocks), 'BS Header': {'BS Version': BSVER, 'Author': '\0', 'Process Script': '\0', 'Export Script': '\0'},
                 'Num Block Types': len(types), 'Block Types': types, 'Block Type Index': [types.index(t) for t, _ in s.blocks],
                 'Block Size': sizes, 'Num Strings': len(s.strings), 'Max String Length': max([len(x) for x in s.strings] or [0]),
                 'Strings': s.strings, 'Num Groups': 0, 'Groups': []}
        w = Writer(); w.obj('Header', h)
        f = Writer(); f.obj('Footer', {'Num Roots': len(s.roots), 'Roots': s.roots})
        return b''.join(w.p) + b''.join(body) + b''.join(f.p)


if __name__ == '__main__':
    ok = bad = skip = 0
    for p in sys.argv[2:]:
        data = open(p, 'rb').read()
        try: n = Nif.read(data)
        except ValueError as e:
            if 'not an SE' in str(e): skip += 1; continue
            print('READ ', p, e); bad += 1; continue
        except Exception as e: print('READ ', p, type(e).__name__, e); bad += 1; continue
        try: same = n.write(True) == data
        except Exception as e: print('WRITE', p, type(e).__name__, e); bad += 1; continue
        ok += same; bad += not same
        if not same: print('DIFF ', p)
    print(f'{ok} identical, {bad} failed, {skip} other game versions')
    sys.exit(bool(bad))
