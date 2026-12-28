"""核对成图：站序、线与线的交叉、过河，是否和 OpenStreetMap 上的位置一致。
会报四处，都不是画错：首都机场线在两座航站楼之间是单向环，路径写法和站序不同；19 号线新发地–新宫 × 大兴机场线是站点直连造成的假交叉；
温榆河两处：河道数据到运河商务区为止，图上接着画的是北运河。"""
import json, math, os
import beijing_design as D
H = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(H, '..', '..', 'reference', 'beijing')
N = json.load(open(os.path.join(REF, 'stations.json'))); M = json.load(open(os.path.join(H, '..', 'beijing.json')))
S = M['stations']; pos = N['pos']; L = N['lines']


def pairs(v):
    return {frozenset(x) for x in zip(v, v[1:])}


for ln in M['lines']:
    drawn = [q if isinstance(q, str) else q.get('s') for q in ln['path'] if not isinstance(q, list)]
    want = L[ln['id']]
    diff = frozenset(want) ^ frozenset(drawn)
    if diff: print('站不一致', ln['id'], diff)
    d2 = pairs(want) ^ pairs(drawn)
    if d2: print('站序不同', ln['id'], [tuple(x) for x in d2][:6])


def side(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def cross(a, b, c, d):
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0


owner = {}
for l, v in L.items():
    for a, b in zip(v, v[1:]): owner.setdefault(frozenset((a, b)), []).append(l)
E = [tuple(e) for e in owner if all(k in pos for k in e)]


def real_xy(k): return pos[k]
def map_xy(k): return (S[k]['x'], S[k]['y'])


def crossings(g):
    out = []
    for i, a in enumerate(E):
        for b in E[i + 1:]:
            if not (frozenset(a) & frozenset(b)) and cross(g(a[0]), g(a[1]), g(b[0]), g(b[1])): out.append(frozenset((a, b)))
    return frozenset(out)


real, got = crossings(real_xy), crossings(map_xy)
for tag, s in (('多出', got - real), ('缺少', real - got)):
    for c in s: print(tag, ' × '.join('–'.join(e) + str(owner[frozenset(e)]) for e in c))
R = json.load(open(os.path.join(REF, 'osm_rivers.json')))
sx = map_xy('西直门')[0] - D.FIX['西直门'][0]; sy = map_xy('西直门')[1] - D.FIX['西直门'][1]
for n, _, ln in D.RIVERS:
    ln = [(x + sx, y + sy) for x, y in ln]
    for a, b in E:
        r = sum(cross(pos[a], pos[b], p, q) for w in R[n] for p, q in zip(w, w[1:]))
        g = sum(cross(map_xy(a), map_xy(b), p, q) for p, q in zip(ln, ln[1:]))
        if r % 2 != g % 2: print('过河不一致', n, a, '–', b, '真实', r, '图上', g)
print('核对完', len(E), '段，真实交叉', len(real), '图上', len(got))
