"""Draw passive routes from an in-game .build file (Maxroll / GGG Build Planner export)."""
import json, sys
from tree_lib import *
SID = {v.get('stringId'): k for k, v in N.items() if v.get('stringId')}

def load(path):
    b = json.load(open(path)); out = []
    for p in b['passives']:
        k = SID.get(p['id'])
        if k and not N[k].get('ascendancyName'):
            out.append((k, p.get('weapon_set')))
    return out

def render(steps, outfile, numbered=False, labels=(), pad=450, W=760):
    keys = [k for k, _ in steps] + [START]
    xs, ys = zip(*(pos(k) for k in keys))
    x0, x1, y0, y1 = min(xs)-pad, max(xs)+pad, min(ys)-pad, max(ys)+pad
    sc = W/(x1-x0); H = (y1-y0)*sc
    P = lambda k: ((pos(k)[0]-x0)*sc, (pos(k)[1]-y0)*sc)
    inbox = [k for k in ADJ if x0 <= pos(k)[0] <= x1 and y0 <= pos(k)[1] <= y1]
    o = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Passive tree route" style="width:100%;height:auto;display:block;background:#0d0b09;border-radius:10px;border:1px solid #3a2e22">']
    seen = set()
    for k in inbox:
        for j in ADJ[k]:
            if j in inbox and (j, k) not in seen:
                seen.add((k, j)); a, b = P(k), P(j)
                o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#2b241c" stroke-width="1.2"/>')
    for k in inbox:
        v = N[k]; x, y = P(k); r = 6 if v.get('isKeystone') else 4.5 if v.get('isNotable') else 2.2
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#3a3027"/>')
    COL = {None: '#e6c27a', 1: '#5b8fc7', 2: '#6fa86a'}
    alloc = {k: ws for k, ws in steps}; alloc[START] = None
    # edges between allocated nodes
    for k in alloc:
        for j in ADJ.get(k, ()):
            if j in alloc and int(j) > int(k):
                c = COL[alloc[j]] if alloc[j] else COL[alloc[k]]
                a, b = P(k), P(j)
                o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')
    for i, (k, ws) in enumerate(steps, 1):
        v = N[k]; x, y = P(k); c = COL[ws]
        big = v.get('isKeystone') or v.get('isNotable')
        r = 15 if v.get('isKeystone') else 13 if big else 11
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#0d0b09" stroke="{c}" stroke-width="2.5"/>')
        t = str(i) if numbered else ('A' if v['name'] == 'Attribute' else 'J' if v['name'] == 'Jewel Socket' else '')
        if t:
            o.append(f'<text x="{x:.1f}" y="{y+4.5:.1f}" text-anchor="middle" font-size="12.5" font-weight="800" fill="{c}" font-family="Segoe UI,sans-serif">{t}</text>')
    sx, sy = P(START)
    o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="14" fill="#c8a464" stroke="#0d0b09" stroke-width="3"/>')
    o.append(f'<text x="{sx:.1f}" y="{sy+4:.1f}" text-anchor="middle" font-size="11" font-weight="800" fill="#0d0b09" font-family="Segoe UI,sans-serif">D</text>')
    for name, dx, dy, anchor in labels:
        k = byname(name)[0] if name != 'START' else START
        x, y = P(k); text = 'Druid start' if name == 'START' else name
        c = COL[alloc.get(k)] if k in alloc else '#e6c27a'
        o.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{anchor}" font-size="24" font-weight="700" fill="{c}" stroke="#0d0b09" stroke-width="6" paint-order="stroke" font-family="Segoe UI,sans-serif">{text}</text>')
    o.append('</svg>')
    open(outfile, 'w').write('\n'.join(o))

if __name__ == '__main__':
    import glob
    plants = load(glob.glob(sys.argv[1] if len(sys.argv)>1 else '*Plants*.build')[0])
    render(plants, 'plants_act1.svg', numbered=True, labels=[
        ('START', -6, 40, 'end'), ('Relentless Vindicator', 0, -24, 'middle'),
        ('Bolstering Presence', 0, 38, 'middle'), ('Wasting Casts', 22, 8, 'start')], pad=420)
    totem = load(glob.glob('*Totem_Respec*.build')[0])
    render(totem, 'totem_respec.svg', labels=[
        ('START', 18, 34, 'start'), ('Ancestral Bond', 0, -26, 'middle'), ('Wasting Casts', 0, -24, 'middle'),
        ('Endless Blizzard', 0, -24, 'middle'), ('Ancestral Reach', 0, 34, 'middle'), ('Stormcharged', 0, -24, 'middle'),
        ('Sigil of Ice', 0, 36, 'middle')], pad=500)
    print(len(plants), len(totem))
