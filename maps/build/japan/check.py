"""核对。共用的 netcheck 不适用：直通线和站站停的线走同一条轨道，站序却跳着停，每一小段都会报成交叉。这里改查：

  1. 站序：图上每条线依次经过的站和 net.json 一样；直通线的站是所经正式线的子集、次序一致
  2. 交叉：正式线路之间在站外没有真实交叉（轨道几何算出来的），图上也不许有。换乘符号里面怎么交叉都可以
  3. 不停的站：直通线经过而不停的站，胶囊和站点不能碰到它
  4. 海岸：每一站都在陆地上；每一段过海的次数和真实的一样（只有青函、新关门两处）；轨道哪一侧靠海、琵琶湖在哪一侧
"""
import itertools, math, os
from lib import checks
from lib.engine import Design, sequences
from lib.netcheck import hit, map_edges
from lib.paths import MAPS, load, ref

D = Design('japan'); net = load(ref('japan', 'net.json')); T = load(ref('japan', 'tracks.json')); C = load(ref('japan', 'coast.json')); M = load(os.path.join(MAPS, 'japan.json')); S = M['stations']; L = net['lines']
say = checks.Report(getattr(D.m, 'KNOWN', {})); mine = map_edges(M); seq = {l: [k for k in s if k[0] != '_'] for l, s in sequences(D, net).items()}
inside = lambda p, r: sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(r, r[1:] + r[:1])) % 2 == 1
cross = lambda p, q: [h for a, b in zip(p, p[1:]) for c, e in zip(q, q[1:]) for h in [hit(a, b, c, e)] if h]
gap = lambda p, a, b: math.dist(p, (a[0] + (t := max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / (math.dist(a, b) ** 2 or 1)))) * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))

FULL = {'HKt': L['TH'] + L['HK'][1:], 'YGt': L['TH'][:9] + L['YG'][1:], 'AKt': L['TH'][:18] + L['AK'][1:], 'JEt': L['TH'][:2] + L['JE'], 'HRt': L['TH'][:3] + L['JE'][1:4] + L['HR'][1:], 'KSt': L['SY'] + L['KS'][1:]}
for l, s in seq.items():
    got = [mine[l][0][0][0]] + [e[1] for e, _ in mine[l]]
    if got != L[l]: say('站序不同', l, got)
    if l in FULL and [k for k in FULL[l] if k in s] != s: say('直通线的次序和正式线不同', l)

real = {l: [p for g in T[l] for p in g] for l in ('TK', 'SY', 'KS', 'NK', 'TH', 'HK', 'JE', 'HR', 'YG', 'AK')}
for a, b in itertools.combinations(real, 2):
    share = [net['pos'][k] for k in L[a] if k in L[b]]
    for h in cross(real[a], real[b]):
        if not any(math.dist(h, p) < 12000 for p in share): say('真实有站外交叉', a, b, [round(v) for v in h])


def symbol(k, p, pad=0):
    """点在不在站点符号里（含描边）"""
    s = S[k]; x, y = p[0] - s['x'], p[1] - s['y']
    if s.get('kind') == 'hub': return math.hypot(x, y) < s['r'] + 1.2 + pad
    if s.get('kind') != 'interchange': return math.hypot(x, y) < 5 + pad
    t = math.radians(s.get('angle', 0)); w = max(s.get('w', 42.5) / 2 - 11.25, 0); u, v = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t); return math.hypot(max(abs(u) - w, 0), v) < 12.4 + pad


for a, b in itertools.combinations(mine, 2):
    for (ea, pa), (eb, pb) in itertools.product(mine[a], mine[b]):
        for h in cross(pa, pb):
            if not any(symbol(k, h) for k in set(ea) | set(eb)): say('图上有站外交叉', a, '–'.join(ea), b, '–'.join(eb))
for l in mine:
    for e, p in mine[l]:
        for k in S:
            if k not in seq[l] and min(gap((S[k]['x'], S[k]['y']), a, b) for a, b in zip(p, p[1:])) < 90:
                n = max(1, int(sum(math.dist(a, b) for a, b in zip(p, p[1:])) // 2)); pts = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for a, b in zip(p, p[1:]) for i in range(n + 1)]
                if any(symbol(k, q, 7.7) for q in pts): say('站点符号压到不停的线', k, l)

k0 = '丰桥'; dx, dy = S[k0]['x'] - D.FIX[k0][0], S[k0]['y'] - D.FIX[k0][1]; land = [[(x + dx, y + dy) for x, y in ps] for ps, _ in D.ISLANDS]; lands = [i['ring'] for i in C['islands']]
for k in S:
    if not any(inside((S[k]['x'], S[k]['y']), r) for r in land): say('车站画在海里', k)
sea = lambda p, rs: sum(len(cross(p, r + r[:1])) for r in rs)
for l in real:
    m = {'KS': 'KSt', 'HK': 'HKt', 'JE': 'JEt', 'HR': 'HRt', 'YG': 'YGt', 'AK': 'AKt'}.get(l, l); G = {frozenset(e): p for e, p in mine[m]}
    for a, b, g in zip(L[l], L[l][1:], T[l]):
        # 真实轨道贴着岸走，粗化过的海岸线会蹭到几次，只看两头是不是在同一座岛上
        isl = lambda p, rs: next((i for i, r in enumerate(rs) if inside(p, r)), None); r = isl(net['pos'][a], lands) != isl(net['pos'][b], lands); q = G[frozenset((a, b))]; n = sea(q, land)
        if n != (2 if r else 0): say('过海不一致', l, a, b, '真实', '跨岛' if r else '同岛', '图上穿岸线', n)


def nearest(p, rings, inland):
    """离岸最近的方向，八方位"""
    q = min((c for r in rings for a, b in zip(r, r[1:] + r[:1]) for c in [near(p, a, b)]), key=lambda c: math.dist(p, c)); return round(math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) / 45) % 8, math.dist(p, q)


def near(p, a, b): t = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / (math.dist(a, b) ** 2 or 1))); return a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])


N8 = '东 东南 南 西南 西 西北 北 东北'.split()
for k in S:
    (r, dr), (m, dm) = nearest(net['pos'][k], lands, 1), nearest((S[k]['x'], S[k]['y']), land, 1); t = abs(r - m); t = min(t, 8 - t)
    if dr < 25000 and t > 2: say('最近的海岸方向不对', k, '真实', N8[r], '图上', N8[m])
lake = [(x + dx, y + dy) for x, y in D.LAKES[0][0]]; c = (sum(p[0] for p in lake) / len(lake), sum(p[1] for p in lake) / len(lake))
for l, sign in (('RT', 1), ('RS', -1)):
    e = max(mine[l], key=lambda z: sum(math.dist(a, b) for a, b in zip(z[1], z[1][1:])))[1]
    if cross(e, lake + lake[:1]): say('穿过琵琶湖', l)
    if (c[0] - sum(p[0] for p in e) / len(e)) * sign < 0: say('琵琶湖在错的一侧', l)
say.done(f'核对完 {len(mine)} 条线、{len(S)} 站')
