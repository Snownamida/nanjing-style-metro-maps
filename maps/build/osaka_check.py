"""核对草图：线与线的交叉、每段过哪条河，是否和真实位置一致。"""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H, '..', '..', 'reference', 'osaka'); sys.path.insert(0, H)
import osaka_design as D
from osaka_names import NAMES
G = json.load(open(REF + '/osm_stops_xy.json')); S = json.load(open(H + '/../osaka.json'))['stations']; pos = {}
for l, v in G.items():
    for n, x, y in v: pos.setdefault(NAMES[n][0], []).append((x, y))
pos = {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in pos.items()}


def cr(a, b, c, d):
    f = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return f(a, b, c) * f(a, b, d) < 0 and f(c, d, a) * f(c, d, b) < 0


ed = {}
for l, v in G.items():
    for a, b in zip(v, v[1:]): ed.setdefault(frozenset((NAMES[a[0]][0], NAMES[b[0]][0])), []).append(l)
E = [tuple(e) for e in ed]; X = lambda k: (S[k]['x'], S[k]['y'])
real = {frozenset((a, b)) for i, a in enumerate(E) for b in E[i + 1:] if not set(a) & set(b) and cr(pos[a[0]], pos[a[1]], pos[b[0]], pos[b[1]])}
got = {frozenset((a, b)) for i, a in enumerate(E) for b in E[i + 1:] if not set(a) & set(b) and cr(X(a[0]), X(a[1]), X(b[0]), X(b[1]))}
for tag, s in (('多出', got - real), ('缺少', real - got)):
    for c in s: print(tag, ' × '.join('–'.join(e) + str(ed[frozenset(e)]) for e in c))
P = lambda lon, lat: ((lon - 135.40) * math.cos(math.radians(34.68)) * 111320, (34.85 - lat) * 111320)
rv = {}
for w in json.load(open(REF + '/osm_rivers.json'))['elements']: rv.setdefault(w['tags']['name'], []).append([P(p['lon'], p['lat']) for p in w['geometry']])
sx = S['本町']['x'] + D.F / 2; sy = S['本町']['y']
GROUP = {'淀川': ['淀川'], '大和川': ['大和川'], '大川': ['大川', '堂島川', '安治川'], '寝屋川': ['寝屋川'], '木津川': ['木津川'], '道顿堀川': ['道頓堀川'], '东横堀川': ['東横堀川']}
for nm, ln in D.CHECK.items():
    mine = [(x + sx, y + sy) for x, y in ln]
    for a, b in E:
        r = sum(cr(pos[a], pos[b], p, q) for n in GROUP[nm] for w in rv.get(n, []) for p, q in zip(w, w[1:])); g = sum(cr(X(a), X(b), p, q) for p, q in zip(mine, mine[1:]))
        if (r % 2) != (g % 2): print('过河不一致', nm, a, '–', b, ed[frozenset((a, b))], '真实', r, '图上', g)
print('核对完', len(E), '段，真实交叉', len(real), '图上', len(got))
