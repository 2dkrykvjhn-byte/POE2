from tree_lib import *
from collections import deque
# deterministic adjacency
ADJS = {k: sorted(v, key=int) for k, v in ADJ.items()}
def bfs2(sources, target):
    prev = {s: None for s in sources}; q = deque(sources)
    while q:
        x = q.popleft()
        if x == target: break
        for y in ADJS.get(x, ()):
            if y not in prev: prev[y] = x; q.append(y)
    p=[]; x=target
    while x is not None: p.append(x); x=prev[x]
    return p[::-1]
WS = bfs2([START], '49363')
WC = bfs2(WS, '61444')            # branch off the Wildsurge route
AB = bfs2(WS, '45202')
shared = WS[:WS.index(WC[0])+1]
phase1 = shared + WC[1:]          # what you take first
phase2 = [k for k in WS if k not in shared]
phase3 = AB[1:]
refund = WC[1:]
print('phase1', len(phase1)-1, 'refund', len(refund), 'phase2', len(phase2), 'phase3', len(phase3))

route = set(phase1) | set(phase2) | set(phase3)
xs, ys = zip(*(pos(k) for k in route))
pad = 450
x0, x1, y0, y1 = min(xs)-pad, max(xs)+pad, min(ys)-pad, max(ys)+pad
W = 760; sc = W / (x1 - x0); H = (y1 - y0) * sc
def P(k):
    x, y = pos(k); return (x - x0) * sc, (y - y0) * sc

inbox = [k for k in ADJS if x0 <= pos(k)[0] <= x1 and y0 <= pos(k)[1] <= y1]
out = []
out.append(f'<svg viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Passive tree route from the Druid start to Wasting Casts, Wildsurge Incantation and Ancestral Bond" style="width:100%;height:auto;display:block;background:#0d0b09;border-radius:10px;border:1px solid #3a2e22">')
seen=set()
for k in inbox:
    for j in ADJS[k]:
        if j in inbox and (j,k) not in seen:
            seen.add((k,j)); a=P(k); b=P(j)
            out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#2b241c" stroke-width="1.2"/>')
for k in inbox:
    v=N[k]; x,y=P(k)
    r = 6 if v.get('isKeystone') else 4.5 if v.get('isNotable') else 2.2
    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#3a3027"/>')
def path_lines(seq, color, dash=''):
    for a,b in zip(seq, seq[1:]):
        p,q=P(a),P(b)
        out.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{color}" stroke-width="4" stroke-linecap="round" {dash}/>')
COL1, COL2, COL3, REF = '#e6c27a', '#6fa86a', '#5b8fc7', '#b5483a'
path_lines(WC, REF, 'stroke-dasharray="2 6" opacity="0.9"')
path_lines(shared, COL1)
path_lines([shared[-1]] + phase2, COL2)
path_lines(AB, COL3)
step = 0
def node_marks(seq, color, numbered=True):
    global step
    for k in seq:
        if k == START: continue
        v=N[k]; x,y=P(k)
        big = v.get('isKeystone') or v.get('isNotable')
        r = 14 if v.get('isKeystone') else 11 if big else 9
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#0d0b09" stroke="{color}" stroke-width="2.5"/>')
        label = 'J' if v['name']=='Jewel Socket' else 'A' if v['name']=='Attribute' else ''
        if label:
            out.append(f'<text x="{x:.1f}" y="{y+3.5:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="{color}" font-family="Segoe UI,sans-serif">{label}</text>')
node_marks([k for k in phase1 if k not in refund], COL1)
node_marks(refund, REF)
node_marks(phase2, COL2)
node_marks(phase3, COL3)
# start marker
sx,sy=P(START)
out.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="14" fill="#c8a464" stroke="#0d0b09" stroke-width="3"/>')
out.append(f'<text x="{sx:.1f}" y="{sy+4:.1f}" text-anchor="middle" font-size="11" font-weight="800" fill="#0d0b09" font-family="Segoe UI,sans-serif">START</text>'.replace('START','D'))
def label(k, text, dx, dy, color, anchor='start'):
    x,y=P(k)
    out.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{anchor}" font-size="26" font-weight="700" fill="{color}" stroke="#0d0b09" stroke-width="6" paint-order="stroke" font-family="Segoe UI,sans-serif">{text}</text>')
label(START, 'Druid start', -22, 8, '#e6c27a', 'end')
label('61444', '1. Wasting Casts', -18, -14, '#b5483a', 'end')
label('49363', '2. Wildsurge', 20, 8, '#6fa86a')
label('45202', '3. Ancestral Bond', 0, -22, '#5b8fc7', 'start')
out.append('</svg>')
open('route.svg','w').write('\n'.join(out))
import json
json.dump({'phase1':len(phase1)-1,'refund':len(refund),'phase2':len(phase2),'phase3':len(phase3),
  'p1names':[N[k]['name'] for k in phase1[1:]], 'p2names':[N[k]['name'] for k in phase2],'p3names':[N[k]['name'] for k in phase3]}, open('counts.json','w'), indent=1)
print(open('counts.json').read())
