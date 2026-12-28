"""新图共用的核对：成图上的站序、线线交叉、过河，和 reference/<图>/ 里的真实数据比。

真实走向优先用轨道几何（tracks.json），投影对不上的线退回车站直线相连。两段有共用车站时，真实交叉离该站 NEAR 米以内、
图上交叉在换乘符号里面的都不算：节点里面怎么拐怎么交叉都可以。查清楚的误报写进 design.py 的 KNOWN，连同原因。
"""
import itertools, math, os
from lib import checks
from lib.engine import Design, sequences
from lib.paths import MAPS, load, ref
NEAR = 450


def hit(a, b, c, d):
    r = (b[0] - a[0], b[1] - a[1]); s = (d[0] - c[0], d[1] - c[1]); D = r[0] * s[1] - r[1] * s[0]
    if abs(D) < 1e-9: return None
    t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / D; u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / D
    return (a[0] + t * r[0], a[1] + t * r[1]) if 0 <= t < 1 and 0 <= u < 1 else None      # 半开区间：正好交在折点上只算一次


def chain(ways):
    """轨道的一段段折线按次序首尾相接"""
    ch, first = [], None
    for g in ways:
        if not ch: ch = list(g); first = len(g); continue
        ends = lambda p: min(math.dist(p, g[0]), math.dist(p, g[-1]))
        if len(ch) == first and ends(ch[0]) < ends(ch[-1]): ch = ch[::-1]
        if math.dist(ch[-1], g[-1]) < math.dist(ch[-1], g[0]): g = g[::-1]
        if math.dist(ch[-1], g[0]) > 1500: continue               # 不相连的另一段（出入段线、反方向）不要
        ch += g
    return ch


def project(ch, stops):
    """站依次落到折线上（动态规划，两个方向都试）→ (均方根误差, 折线, 下标)"""
    best = None
    for c in (ch, ch[::-1]):
        n = len(c); cost = [0] * n; back = []
        for z in stops:
            m, mi, nc, nb = 1e18, 0, [0] * n, [0] * n
            for j in range(n):
                if cost[j] < m: m, mi = cost[j], j
                nc[j] = m + math.dist(c[j], z) ** 2; nb[j] = mi
            cost = nc; back.append(nb)
        j = min(range(n), key=cost.__getitem__); tot = cost[j]; idx = []
        for nb in back[::-1]: idx.append(j); j = nb[j]
        if best is None or tot < best[0]: best = (tot, c, idx[::-1])
    return math.sqrt(best[0] / len(stops)), best[1], best[2]


def real_edges(seq, pos, tracks):
    out = {}
    for l, s in seq.items():
        p = [pos[k] for k in s]; out[l] = [((a, b), [p[i], p[i + 1]]) for i, (a, b) in enumerate(zip(s, s[1:]))]
        ch = chain(tracks.get(l, []))
        if len(ch) < 2: continue
        ch = [q for a, b in zip(ch, ch[1:]) for n in [max(1, int(math.dist(a, b) // 120))] for q in ((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n))] + ch[-1:]
        if s[0] == s[-1]: ch = ch + ch[1:]                         # 环线绕两圈，接缝随便落在哪
        err, c, idx = project(ch, p)
        if err < 220: out[l] = [((a, b), [p[i]] + c[idx[i]:idx[i + 1] + 1] + [p[i + 1]]) for i, (a, b) in enumerate(zip(s, s[1:]))]
        else: print(f'  {l} 的轨道和车站对不上（差 {err:.0f} m），改用车站直线相连')
    return out


def map_edges(M):
    S = M['stations']; out = {}
    for L in M['lines']:
        cur, pts, res = None, [], []
        for it in L['path']:
            if isinstance(it, list): pts.append(tuple(it[:2])); continue
            k, q = (it, {}) if isinstance(it, str) else (it['s'], it); p = (S[k]['x'] + q.get('dx', 0), S[k]['y'] + q.get('dy', 0))
            if cur: res.append(((cur, k), pts + [p]))
            cur, pts = k, [p]
        out[L['id']] = res
    return out


def crossings(E, group, inside):
    out = set(); box = {}
    for l, v in E.items():
        for i, (_, p) in enumerate(v): box[l, i] = (min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p))
    for a, b in itertools.combinations(sorted(E), 2):
        for i, (ea, pa) in enumerate(E[a]):
            for j, (eb, pb) in enumerate(E[b]):
                A, B = box[a, i], box[b, j]
                if A[2] < B[0] or B[2] < A[0] or A[3] < B[1] or B[3] < A[1]: continue
                ga, gb = {group(k) for k in ea}, {group(k) for k in eb}
                if ga == gb: continue                              # 同一段并排走，来回交叉不算
                c = sum(1 for u, v in zip(pa, pa[1:]) for w, z in zip(pb, pb[1:]) for q in [hit(u, v, w, z)] if q and not any(inside(k, q) for k in ga & gb))
                if c % 2: out.add((a, b, frozenset(ea), frozenset(eb)))
    return out


def run(city):
    D = Design(city); net = load(ref(city, 'net.json')); M = load(os.path.join(MAPS, city.replace('_', '-') + '.json')); S = M['stations']; f = ref(city, 'tracks.json')
    seq = {l: [k for k in s if k[0] != '_'] for l, s in sequences(D, net).items()}; tracks = load(f) if os.path.exists(f) else {}; tracks = {l: tracks.get(D.SECTION.get(l, (l,))[0], []) for l in seq}; report = checks.Report(getattr(D.m, 'KNOWN', {}))
    main = {b: a for a, v in D.MERGE.items() for b in v}; group = lambda k: main.get(k, k); member = {}
    for k in S: member.setdefault(group(k), []).append(k)
    mine = map_edges(M); al = lambda l: D.ALIAS.get(l, l)
    for l, s in seq.items():
        got = [e for e, _ in mine[l]]; want = list(zip(s, s[1:]))
        if [set(e) for e in got] != [set(e) for e in want]: report('站序不同', l, [e for e in want if e not in got][:4])
    real = real_edges(seq, net['pos'], tracks)
    A = crossings(real, group, lambda k, q: any(math.dist(net['pos'][g], q) < NEAR for g in member[k])); B = crossings(mine, group, lambda k, q: any(math.dist((S[g]['x'], S[g]['y']), q) < max(S[g].get('r', 0), S[g].get('w', 0) / 2, 22) + 8 for g in member[k]))
    own = lambda c: al(c[0]) != al(c[1])                          # 主线和自己的支线不算
    txt = lambda c: f"{c[0]}[{'–'.join(sorted(c[2]))}] × {c[1]}[{'–'.join(sorted(c[3]))}]"
    for tag, s in (('图上多出交叉', B - A), ('图上缺少交叉', A - B)):
        for t in sorted(txt(c) for c in s if own(c)): report(tag, t)
    f = ref(city, 'rivers.json'); W = load(f) if os.path.exists(f) else {}; drawn = {}
    k0 = next(k for k in D.FIX if k in S and len(D.FIX[k]) == 2 and k not in D.NODE and S[k].get('kind') in ('hub',)) if any(S[k].get('kind') == 'hub' and k not in D.NODE for k in D.FIX if k in S) else None
    if D.RIVERS and k0 is None: print('  没有可用来对坐标的枢纽站，过河没有核对')
    elif D.RIVERS:
        dx, dy = S[k0]['x'] - D.FIX[k0][0], S[k0]['y'] - D.FIX[k0][1]
        for n, w, r, ln in D.RIVERS: drawn.setdefault(n, []).append([(x + dx, y + dy) for x, y in ln])
        for n, parts in drawn.items():
            if n not in W: print('  河道数据里没有', n, '，过河没有核对'); continue
            for l in real:
                for (e, pr), (_, pm) in zip(real[l], mine[l]):
                    c, m = (sum(1 for w in ways for u, v in zip(w, w[1:]) for a, b in zip(p, p[1:]) if hit(u, v, a, b)) for ways, p in ((W[n], pr), (parts, pm)))
                    if c % 2 != m % 2: report('过河不一致', l, '–'.join(e), n, '真实', c, '图上', m)
    report.done(f'核对完 {len(real)} 条线，真实交叉 {len(A)} 图上 {len(B)}')
