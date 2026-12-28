"""核对成图：线与线的交叉、过河次数是否和真实位置一致。"""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H, '..', '..', 'reference', 'lyon')
G = json.load(open(os.path.join(REF, 'osm_stops_xy.json'))); M = json.load(open(os.path.join(H, '..', 'lyon.json'))); S = M['stations']
pos = {}
for l, v in G.items():
    for n, x, y in v: pos.setdefault(n, []).append((x, y))
pos = {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in pos.items()}


def cr(a, b, c, d):
    f = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return f(a, b, c) * f(a, b, d) < 0 and f(c, d, a) * f(c, d, b) < 0


ed = {}
for l, v in G.items():
    if l == 'RX': continue
    for a, b in zip(v, v[1:]): ed.setdefault(frozenset((a[0], b[0])), []).append(l)
E = [tuple(e) for e in ed]; X = lambda k: (S[k]['x'], S[k]['y'])
real = {frozenset((a, b)) for i, a in enumerate(E) for b in E[i + 1:] if not set(a) & set(b) and cr(pos[a[0]], pos[a[1]], pos[b[0]], pos[b[1]])}
got = {frozenset((a, b)) for i, a in enumerate(E) for b in E[i + 1:] if not set(a) & set(b) and cr(X(a[0]), X(a[1]), X(b[0]), X(b[1]))}
for tag, s in (('多出', got - real), ('缺少', real - got)):
    for c in s: print(tag, ' × '.join('–'.join(e) + str(ed[frozenset(e)]) for e in c))
import lyon_design as D
rv = [[(p['lon'], p['lat']) for p in w['geometry']] for w in json.load(open(os.path.join(REF, 'osm_rivers.json')))['elements']]
P = lambda lon, lat: ((lon - 4.80) * math.cos(math.radians(45.75)) * 111320, (45.80 - lat) * 111320)
rv = [[P(*q) for q in w] for w in rv]; F = D.FIX
sx = S['Perrache']['x'] - F['Perrache'][0]; sy = S['Perrache']['y'] - F['Perrache'][1]
mine = [[(x + sx, y + sy) for x, y in ln] for ln in (D.RHONE, D.SAONE[:-1] + [(130, D.YG + 285)], D.CANAL)]
for a, b in E:
    r = sum(cr(pos[a], pos[b], p, q) for w in rv for p, q in zip(w, w[1:])); g = sum(cr(X(a), X(b), p, q) for w in mine for p, q in zip(w, w[1:]))
    if r % 2 != g % 2: print('过河不一致', a, '–', b, '真实', r, '图上', g)
print('核对完', len(E), '段，真实交叉', len(real), '图上', len(got))
