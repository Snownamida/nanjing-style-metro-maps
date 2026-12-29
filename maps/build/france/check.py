"""核对。共用的 netcheck 不适用：同一条轨道上几种颜色并行、停的站不同。这里拿 SNCF 时刻表（reference/france/services.json）反过来查图：

  1. 停站：每种颜色画了哪些站，时刻表里这种颜色的车就得停哪些站；停得够多的站不许漏
  2. 走得通：每一种走法，相邻两个停站之间，顺着同一种颜色的线走得到，不用换颜色
  3. 不白画：每一小段线都有车经过
  4. 方位：图上相邻两站的方向和真实方向相差太大的列出来
  5. 交叉：没有共用车站的两段在换乘符号外相交的，全部列出来，逐条对过真实线路的登记在 KNOWN
  6. 海岸：车站都在陆地上
  7. 国境：两头分属两国的一段恰好过境奇数次，同在一国的过境偶数次
"""
import heapq, itertools, math, os
from collections import Counter, defaultdict
from lib import checks
from lib.engine import Design
from lib.netcheck import hit, map_edges
from lib.paths import MAPS, load, ref

D = Design('france'); net = load(ref('france', 'net.json')); V = load(ref('france', 'services.json')); M = load(os.path.join(MAPS, 'france.json')); S = M['stations']; L = net['lines']; P = net['pos']
say = checks.Report(getattr(D.m, 'KNOWN', {}))
WEEKS = V['days'] / 7; MIN = 2 * WEEKS; MIN_DI = 7 * WEEKS      # 收站：平均每周一往返；直通线：平均每天一趟
name = lambda g: D.NAME[g + 's']

# 每种颜色的图：相邻关系，折点并进去
G = defaultdict(lambda: defaultdict(dict))
length = lambda a, b: math.dist(D.FIX[a], D.FIX[b]) if a in D.FIX and b in D.FIX else 100
for l, s in L.items():
    for a, b in zip(s, s[1:]): G[l[:2]][a][b] = G[l[:2]][b][a] = length(a, b)
JOIN = {'_mf': ('洛林TGV', '斯特拉斯堡'), '_cg': ('戴高乐机场', '马恩拉瓦莱'), '_ce': ('戴高乐机场', '马恩拉瓦莱'), '_t2': ('_t3',), '_t3': ('_t2',), '_b0': ('_b1',), '_b1': ('_b0',), '_l0': ('_b2', '_ly'), '_a2': ('_a1',), '_a1': ('_a2',), '_gx': ('里昂圣埃克絮佩里', '_g1'), '_v1': ('里昂圣埃克絮佩里', '瓦朗斯TGV'), '上皮卡第': (), '_cs': ('里尔欧洲', '加来-弗雷坦'), '_fb': ('洛林TGV', '斯特拉斯堡'), '_mz': ('洛林TGV', '斯特拉斯堡'),
        '_n3': ('_n1',), '_n1': ('_n2', '_n3', '阿拉斯')}        # 线头搭在另一条同色线中间的地方
for g in G:
    for a, v in JOIN.items():
        for b in v:
            if a in G[g] and b in G[g] and b not in G[g][a]: G[g][a][b] = G[g][b][a] = length(a, b)


def walk(g, a, b):
    """同色线上 a 到 b 最短的走法"""
    q, best = [(0, a, [a])], {}
    while q:
        c, k, path = heapq.heappop(q)
        if k == b: return path
        if k in best: continue
        best[k] = c
        for n, w in G[g][k].items():
            if n not in best: heapq.heappush(q, (c + w, n, path + [n]))


calls, used, lost = defaultdict(Counter), Counter(), Counter()
for g, s, n in V['runs']:
    for k in dict.fromkeys(s): calls[g][k] += n
    for a, b in zip(s, s[1:]):
        if a == b: continue
        w = walk(g, a, b) if a in G[g] and b in G[g] else None
        if not w: lost[(g, *sorted((a, b)))] += n; continue
        for x, y in zip(w, w[1:]): used[(g, *sorted((x, y)))] += n
total = Counter()
for g in calls: total.update(calls[g])
for k in net['pos']:
    if total[k] < MIN - 1: say('停得太少却画了', k, total[k])
for g in G:
    drawn = {k: 1 for k in G[g] if k[0] != '_'}; lim = MIN_DI if g == 'DI' else MIN * 2
    for k in drawn:
        if calls[g][k] < (MIN_DI if g == 'DI' else MIN - 1): say('画了但很少停', name(g), k, calls[g][k])
    for k, n in calls[g].items():
        if k not in drawn and n >= lim: say('常停却没画', name(g), k, n)
for (g, a, b), n in lost.most_common():
    if n >= (MIN_DI if g == 'DI' else MIN * 2): say('同色走不通', name(g), a, '–', b, n)
for g in G:
    for a in G[g]:
        for b in G[g][a]:
            via = [j for j, v in JOIN.items() if a in v and b in v and used[(g, *sorted((a, j)))] and used[(g, *sorted((j, b)))]]      # 走法算到了搭在中间的线头上，也算走过
            if a < b and not used[(g, *sorted((a, b)))] and not via and b not in JOIN.get(a, ()) and a not in JOIN.get(b, ()): say('没有车经过', name(g), a, '–', b)

ang = lambda p, q: math.atan2(q[1] - p[1], q[0] - p[0])
seen = {}
for l, s in L.items():
    s = [k for k in s if k[0] != '_']
    for a, b in zip(s, s[1:]):
        if (b, a) in seen or (a, b) in seen: continue
        seen[(a, b)] = 1; u = ang(P[a], P[b]); v = ang((S[a]['x'], S[a]['y']), (S[b]['x'], S[b]['y'])); x = abs((u - v + math.pi) % (2 * math.pi) - math.pi)
        if math.degrees(x) > 62 and math.dist(P[a], P[b]) > 9000: say('方向差得多', a, '→', b, f'{math.degrees(x):.0f}°')


def symbol(k, p):
    s = S[k]; x, y = p[0] - s['x'], p[1] - s['y']
    if s.get('kind') == 'hub': return math.hypot(x, y) < s['r'] + 3
    if s.get('kind') != 'interchange': return math.hypot(x, y) < 12
    t = math.radians(s.get('angle', 0)); w = max(s.get('w', 42.5) / 2 - 11.25, 0); u, v = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t); return math.hypot(max(abs(u) - w, 0), v) < 14


mine = map_edges(M); found = {}
for a, b in itertools.combinations(mine, 2):
    if a[:2] == b[:2]: continue
    for (ea, pa), (eb, pb) in itertools.product(mine[a], mine[b]):
        for p, q in zip(pa, pa[1:]):
            for c, e in zip(pb, pb[1:]):
                h = hit(p, q, c, e)
                if h and not any(symbol(k, h) for k in dict.fromkeys([*ea, *eb]) if k in S): found[f"{name(a[:2])} {'–'.join(ea)} × {name(b[:2])} {'–'.join(eb)}"] = h
for t, h in found.items(): say('图上交叉', t)

k0 = '阿拉斯'; dx, dy = S[k0]['x'] - D.FIX[k0][0], S[k0]['y'] - D.FIX[k0][1]; land = [(x + dx, y + dy) for x, y in list(D.FRANCE)]
inside = lambda p, r: sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(r, r[1:] + r[:1])) % 2 == 1
for k in S:
    if not inside((S[k]['x'], S[k]['y']), land): say('车站画在海里', k)
bord = [[(x + dx, y + dy) for x, y in ps] for ps in D.BORDERS[:2]]
for l in mine:
    for e, p in mine[l]:
        if any(k not in S for k in e): continue
        n = sum(bool(hit(a, b, c, q)) for a, b in zip(p, p[1:]) for ps in bord for c, q in zip(ps, ps[1:]))
        if n % 2 != (e[0] in D.FOREIGN) ^ (e[1] in D.FOREIGN) or n > 2: say('过境不对', l, '–'.join(e), n)
say.done(f'核对完 {len(L)} 段线、{len(S)} 站、{len(V["runs"])} 种走法')
