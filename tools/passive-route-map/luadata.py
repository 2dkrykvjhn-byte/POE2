"""Parse a Lua data-literal file ("return { ... }") into JSON without executing it."""
import sys, json, re

s = open(sys.argv[1], encoding='utf-8').read()
i = s.index('return') + 6
tok = re.compile(r'\s*(?:(--\[\[.*?\]\])|(--[^\n]*)|(\[\[.*?\]\])|("(?:\\.|[^"\\])*")|(\'(?:\\.|[^\'\\])*\')|(\d+\.?\d*(?:[eE][-+]?\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|(.))', re.S)
ESC = {'n': '\n', 't': '\t', '"': '"', "'": "'", '\\': '\\', 'r': '\r'}


def unq(x):
    return re.sub(r'\\(.)', lambda m: ESC.get(m.group(1), m.group(1)), x[1:-1])


toks = []
for m in tok.finditer(s, i):
    if m.group(1) or m.group(2):
        continue
    if m.group(3):
        toks.append(('s', m.group(3)[2:-2]))
    elif m.group(4) or m.group(5):
        toks.append(('s', unq(m.group(4) or m.group(5))))
    elif m.group(6):
        v = m.group(6)
        toks.append(('n', float(v) if any(c in v for c in '.eE') else int(v)))
    elif m.group(7):
        toks.append(('id', m.group(7)))
    elif m.group(8) and m.group(8).strip():
        toks.append(('p', m.group(8)))

p = 0


def val():
    global p
    t, v = toks[p]
    if t == 'p' and v == '{':
        return table()
    p += 1
    if t == 'id':
        return {'true': True, 'false': False, 'nil': None}[v]
    if t == 'p' and v == '-':
        return -val()
    return v


def table():
    global p
    p += 1
    arr, d = [], {}
    while toks[p] != ('p', '}'):
        t, v = toks[p]
        if t == 'p' and v == '[':
            p += 1
            k = val()
            p += 1  # ]
            assert toks[p] == ('p', '='), toks[p]
            p += 1
            d[k] = val()
        elif t == 'id' and toks[p + 1] == ('p', '='):
            p += 2
            d[v] = val()
        else:
            arr.append(val())
        if toks[p] in (('p', ','), ('p', ';')):
            p += 1
    p += 1
    for n, a in enumerate(arr, 1):
        d[n] = a
    if not d:
        return []
    if all(isinstance(k, int) for k in d) and sorted(d) == list(range(1, len(d) + 1)):
        return [d[k] for k in sorted(d)]
    return {str(k): v for k, v in d.items()}


json.dump(val(), open(sys.argv[2], 'w'))
