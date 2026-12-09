import json, math
from collections import deque
T = json.load(open(__import__('os').environ.get('POE2_TREE_JSON', 'tree.json')))
N = T['nodes']; G = T['groups']; C = T['constants']
R = C['orbitRadii']; ANG = C['orbitAnglesByOrbit']
START = '61525'

def pos(k):
    v = N[k]; g = G[v['group'] - 1]
    r = R[v['orbit']]; a = ANG[v['orbit']][v['orbitIndex']]
    return g['x'] + r * math.sin(a), g['y'] - r * math.cos(a)

def usable(k):
    v = N.get(k)
    if v is None or 'group' not in v: return False
    if v.get('ascendancyName'): return False
    if v.get('classesStart') and k != START: return False
    if v.get('isOnlyImage'): return False
    return True

ADJ = {}
for k, v in N.items():
    if not usable(k): continue
    for c in v.get('connections', []):
        j = str(c['id'])
        if usable(j):
            ADJ.setdefault(k, set()).add(j); ADJ.setdefault(j, set()).add(k)

def bfs(sources, target):
    prev = {s: None for s in sources}; q = deque(sources)
    while q:
        x = q.popleft()
        if x == target: break
        for y in ADJ.get(x, ()):
            if y not in prev: prev[y] = x; q.append(y)
    path = []; x = target
    while x is not None: path.append(x); x = prev[x]
    return path[::-1]

def byname(n):
    return [k for k, v in N.items() if v.get('name') == n and usable(k)]
