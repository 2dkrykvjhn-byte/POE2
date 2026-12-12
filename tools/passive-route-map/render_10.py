"""Draw passive routes from a Build Planner .build file on the 1.0 tree.

PoB's 1.0 data ships as tree.lua (read as data by luadata.py, never executed),
and its node stringIds became display names. Build files still use the old
internal ids, so ids are mapped through the 0.5 tree.json by numeric node id.
Nodes new in 1.0 (no 0.5 match) are bridged with the shortest path, drawn
as unnumbered "filler".

  python3 luadata.py <PoB>/src/TreeData/1_0/tree.lua tree10.json
  TREE10=tree10.json TREE05=<PoB>/src/TreeData/0_5/tree.json python3 render_10.py
"""
import json, math, os
from collections import deque

T = json.load(open(os.environ.get('TREE10', 'tree10.json')))
O = json.load(open(os.environ['TREE05']))['nodes']
N = T['nodes']; G = T['groups']; C = T['constants']
R = C['orbitRadii']; ANG = C['orbitAnglesByOrbit']
S5 = {v.get('stringId'): k for k, v in O.items() if v.get('stringId')}
STARTS = {k: v['classesStart'] for k, v in N.items() if v.get('classesStart')}


def pos(k):
    v = N[k]; g = G[v['group'] - 1]
    r = R[v['orbit']]; a = ANG[v['orbit']][v['orbitIndex']]
    return g['x'] + r * math.sin(a), g['y'] - r * math.cos(a)


def make_adj(start):
    def ok(k):
        v = N.get(k)
        if v is None or 'group' not in v or v.get('ascendancyName') or v.get('isOnlyImage'):
            return False
        return not (v.get('classesStart') and k != start)
    adj = {}
    for k, v in N.items():
        if not ok(k):
            continue
        for c in v.get('connections', []):
            j = str(c['id'])
            if ok(j):
                adj.setdefault(k, set()).add(j); adj.setdefault(j, set()).add(k)
    return adj


def load(path, start, limit=None):
    """Return [(node, weapon_set, numbered)] in planner order, bridging gaps."""
    adj = make_adj(start)
    b = json.load(open(path))
    want = []
    for p in b['passives']:
        k = S5.get(p['id'])
        if k and k in N and not N[k].get('ascendancyName') and k in adj:
            want.append((k, p.get('weapon_set')))
    if limit:
        want = want[:limit]
    have = {start}; out = []
    for k, ws in want:
        if k in have:
            continue
        if not adj.get(k, set()) & have:
            prev = {h: None for h in have}; q = deque(have)
            while q:
                x = q.popleft()
                if x == k:
                    break
                for y in adj.get(x, ()):
                    if y not in prev:
                        prev[y] = x; q.append(y)
            path = []; x = prev.get(k)
            while x is not None and x not in have:
                path.append(x); x = prev[x]
            for f in reversed(path):
                have.add(f); out.append((f, ws, False))
        have.add(k); out.append((k, ws, True))
    return out, adj


def render(steps, adj, start, outfile, numbered=False, labels=(), pad=420, W=760, mark='S', start_label='Start', rs=1.0):
    keys = [k for k, _, _ in steps] + [start]
    xs, ys = zip(*(pos(k) for k in keys))
    x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    sc = W / (x1 - x0); H = (y1 - y0) * sc
    P = lambda k: ((pos(k)[0] - x0) * sc, (pos(k)[1] - y0) * sc)
    inbox = [k for k in adj if x0 <= pos(k)[0] <= x1 and y0 <= pos(k)[1] <= y1]
    o = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Passive tree route" style="width:100%;height:auto;display:block;background:#0d0b09;border-radius:10px;border:1px solid #3a2e22">']
    seen = set()
    for k in inbox:
        for j in adj[k]:
            if j in inbox and (j, k) not in seen:
                seen.add((k, j)); a, b = P(k), P(j)
                o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#2b241c" stroke-width="1.2"/>')
    for k in inbox:
        v = N[k]; x, y = P(k); r = 6 if v.get('isKeystone') else 4.5 if v.get('isNotable') else 2.2
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#3a3027"/>')
    COL = {None: '#e6c27a', 1: '#5b8fc7', 2: '#6fa86a'}
    alloc = {k: ws for k, ws, _ in steps}; alloc[start] = None
    for k in alloc:
        for j in adj.get(k, ()):
            if j in alloc and int(j) > int(k):
                c = COL[alloc[j]] if alloc[j] else COL[alloc[k]]
                a, b = P(k), P(j)
                o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')
    i = 0
    for k, ws, real in steps:
        v = N[k]; x, y = P(k); c = COL[ws]
        if real:
            i += 1
        big = v.get('isKeystone') or v.get('isNotable')
        r = (15 if v.get('isKeystone') else 13 if big else 11) * rs
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#0d0b09" stroke="{c}" stroke-width="2.5"{"" if real else " stroke-dasharray=\"3 3\""}/>')
        t = (str(i) if real else '') if numbered else ('A' if v['name'] == 'Attribute' else 'J' if 'Jewel' in v['name'] else '')
        if t:
            o.append(f'<text x="{x:.1f}" y="{y + 4.5 * rs:.1f}" text-anchor="middle" font-size="{12.5 * rs:.1f}" font-weight="800" fill="{c}" font-family="Segoe UI,sans-serif">{t}</text>')
    sx, sy = P(start)
    o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="14" fill="#c8a464" stroke="#0d0b09" stroke-width="3"/>')
    o.append(f'<text x="{sx:.1f}" y="{sy + 4:.1f}" text-anchor="middle" font-size="11" font-weight="800" fill="#0d0b09" font-family="Segoe UI,sans-serif">{mark}</text>')
    for name, dx, dy, anchor in labels:
        if name == 'START':
            k, text = start, start_label
        else:
            k = next(kk for kk, _, _ in steps if N[kk]['name'] == name); text = name
        x, y = P(k)
        c = COL[alloc.get(k)] if k in alloc else '#e6c27a'
        o.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}" font-size="24" font-weight="700" fill="{c}" stroke="#0d0b09" stroke-width="6" paint-order="stroke" font-family="Segoe UI,sans-serif">{text}</text>')
    o.append('</svg>')
    open(outfile, 'w').write('\n'.join(o))
    return sum(1 for s in steps if s[2]), sum(1 for s in steps if not s[2])
