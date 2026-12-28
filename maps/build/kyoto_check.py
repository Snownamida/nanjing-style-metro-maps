"""核对京都图：站序、线与线的交叉、每段过哪条河，是否和真实位置一致。"""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H, '..', '..', 'reference', 'kyoto'); sys.path.insert(0, H)
import kyoto_design as D
G = json.load(open(REF + '/osm_stops_xy.json')); S = json.load(open(H + '/../kyoto.json'))['stations']; pos = {}; ed = {}


# 图上合成一个符号的站，键名和数据里的站名不同
SAME = {('天神川', '太秦天神川'), ('四条烏丸', '烏丸'), ('大宮', '四条大宮'), ('嵯峨嵐山', 'トロッコ嵯峨')}


def bare(t):
    for w in ('ケーブル', '近鉄', '京阪', 'JR', 'KT', '嵐電', '阪急', 'K'): t = t.replace(w, '')
    return t[:2]


for l, s in D.SEQ.items():
    g = G[l]; same = lambda q: sum(bare(a) == bare(b[0]) for a, b in zip(q, g))
    if len(s) != len(g): print('站数不同', l, len(s), len(g))
    if same(s) < same(s[::-1]): g = g[::-1]
    d = [(a, b[0]) for a, b in zip(s, g) if bare(a) != bare(b[0]) and (a, b[0]) not in SAME]
    if d: print('写法不同，请看是否同一站', l, d)
    for a, b in zip(s, g):
        if b[1] is None: print('没有坐标，不参与核对', l, a)
        else: pos.setdefault(a, []).append(b[1:3])
    for a, b in zip(s, s[1:]): ed.setdefault(frozenset((a, b)), []).append(l)
pos = {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in pos.items()}


def cr(a, b, c, d):
    f = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return f(a, b, c) * f(a, b, d) < 0 and f(c, d, a) * f(c, d, b) < 0


E = [tuple(e) for e in ed if all(k in pos for k in e)]; X = lambda k: (S[k]['x'], S[k]['y'])
real = {frozenset((a, b)) for i, a in enumerate(E) for b in E[i + 1:] if not set(a) & set(b) and cr(pos[a[0]], pos[a[1]], pos[b[0]], pos[b[1]])}
got = {frozenset((a, b)) for i, a in enumerate(E) for b in E[i + 1:] if not set(a) & set(b) and cr(X(a[0]), X(a[1]), X(b[0]), X(b[1]))}
for tag, s in (('多出', got - real), ('缺少', real - got)):
    for c in s: print(tag, ' × '.join('–'.join(e) + str(ed[frozenset(e)]) for e in c))
P = lambda lon, lat: ((lon - 135.60) * math.cos(math.radians(35)) * 111320, (35.14 - lat) * 111320)
rv = {}
for w in json.load(open(REF + '/osm_rivers.json'))['elements']: rv.setdefault(w['tags']['name'], []).append([P(p['lon'], p['lat']) for p in w['geometry']])
ox, oy = X('烏丸御池')
for nm, ln in (('桂川', D.KATSURA), ('鴨川', D.KAMO), ('高野川', D.TAKANO), ('宇治川', D.UJI), ('瀬田川', D.SETA)):
    mine = [(x + ox, y + oy) for x, y in ln]
    for a, b in E:
        r = sum(cr(pos[a], pos[b], p, q) for w in rv.get(nm, []) for p, q in zip(w, w[1:])); g = sum(cr(X(a), X(b), p, q) for p, q in zip(mine, mine[1:]))
        if (r % 2) != (g % 2): print('过河不一致', nm, a, '–', b, ed[frozenset((a, b))], '真实', r, '图上', g)
print('核对完', len(E), '段，真实交叉', len(real), '图上', len(got))
